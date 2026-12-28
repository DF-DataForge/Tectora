# -*- coding: utf-8 -*-
from odoo import api, fields, models, tools

# From the least to the most advanced: a product on several material lines
# shows the step that is still behind.
PRODUCT_STATES = ["to_order", "rfq", "ordered", "received", "stock"]


class TectoraOrderProductOverview(models.Model):
    """The order list per product: every product of a project's material
    list once, under its vendor, with the total quantity and where its order
    stands. A view on the material lines; ordering happens on those."""

    _name = "tectora.order.product.overview"
    _description = "Bestellijst: product per project"
    _auto = False
    _order = "vendor_id, product_id"
    _rec_name = "product_id"

    roof_project_id = fields.Many2one("tectora.roof.project", string="Dakproject", readonly=True)
    company_id = fields.Many2one("res.company", string="Bedrijf", readonly=True)
    product_id = fields.Many2one("product.product", string="Product", readonly=True)
    vendor_id = fields.Many2one(
        "res.partner", string="Leverancier", readonly=True,
        help="De leverancier van de eerste materiaallijn van het product die er een heeft.",
    )
    purchase_state = fields.Selection(
        selection=lambda self: self.env["tectora.roof.material"]._fields[
            "purchase_state"
        ]._description_selection(self.env),
        string="Status", readonly=True,
        help="Bij meerdere materiaallijnen de stap die het verst achter staat.",
    )
    line_count = fields.Integer(string="Materiaallijnen", readonly=True)
    material_line_ids = fields.Many2many(
        "tectora.roof.material", string="Lijnen", compute="_compute_material_lines"
    )
    quantity = fields.Float(
        string="Nodig", digits="Product Unit", compute="_compute_material_lines",
        help="De som van de materiaallijnen, in de eenheid van het product.",
    )
    product_uom_id = fields.Many2one(related="product_id.uom_id", string="Eenheid")
    free_qty = fields.Float(related="product_id.free_qty", string="Vrij op voorraad")
    purchase_order_ids = fields.Many2many(
        "purchase.order", string="Inkooporders", compute="_compute_material_lines"
    )

    purchase_order_links = fields.Json(
        string="Inkooporders (links)", compute="_compute_material_lines",
        help="De inkooporders als [{id, name}], voor de links in de lijst.",
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        ranks = " ".join(
            "WHEN '%s' THEN %s" % (state, rank) for rank, state in enumerate(PRODUCT_STATES, 1)
        )
        states = ", ".join("'%s'" % state for state in PRODUCT_STATES)
        self.env.cr.execute("""
            CREATE VIEW %(table)s AS (
                SELECT MIN(m.id) AS id,
                       m.project_id AS roof_project_id,
                       MIN(m.company_id) AS company_id,
                       m.product_id AS product_id,
                       (ARRAY_AGG(m.vendor_id ORDER BY m.id)
                            FILTER (WHERE m.vendor_id IS NOT NULL))[1] AS vendor_id,
                       (ARRAY[%(states)s])[
                           MIN(CASE COALESCE(m.purchase_state, 'to_order') %(ranks)s ELSE 1 END)
                       ] AS purchase_state,
                       COUNT(*) AS line_count
                  FROM tectora_roof_material m
                  JOIN product_product p ON p.id = m.product_id
                  JOIN product_template t ON t.id = p.product_tmpl_id
                 WHERE t.type = 'consu' AND m.quantity > 0
                 GROUP BY m.project_id, m.product_id
            )
        """ % {"table": self._table, "states": states, "ranks": ranks})

    def _tectora_material_lines(self):
        """The material lines behind this row."""
        self.ensure_one()
        return self.env["tectora.roof.material"].search([
            ("project_id", "=", self.roof_project_id.id),
            ("product_id", "=", self.product_id.id),
            ("quantity", ">", 0),
        ])

    @api.depends("roof_project_id", "product_id")
    def _compute_material_lines(self):
        for row in self:
            lines = row._tectora_material_lines()
            row.material_line_ids = lines
            row.quantity = sum(line._quantity_in_product_uom() for line in lines)
            row.purchase_order_ids = lines.purchase_order_id
            row.purchase_order_links = [
                {"id": order.id, "name": order.name} for order in lines.purchase_order_id
            ]

    def action_create_purchase_orders(self):
        """Order the selected products: the wizard of the material list, on
        their lines that are still to order."""
        lines = self.env["tectora.roof.material"]
        for row in self:
            lines |= row._tectora_material_lines()
        return lines.action_create_purchase_orders()

    def action_order_at_other_vendor(self):
        """Order the selected products at another vendor than their own
        ("Acties" of the list): the same wizard, where the vendor to order
        everything at has to be chosen. The products then stand under it."""
        action = self.action_create_purchase_orders()
        action["name"] = self.env._("Bij andere leverancier bestellen")
        action["context"] = dict(action["context"], tectora_other_vendor=True)
        return action

    def action_open_product(self):
        """A click on a row: the product (its Purchase tab holds the vendors)."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "product.product",
            "res_id": self.product_id.id,
            "views": [(False, "form")],
            "target": "current",
        }

    def action_open_material_lines(self):
        """The material lines of the product, to change the vendor, the
        route or the quantity."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.product_id.display_name,
            "res_model": "tectora.roof.material",
            "views": [(False, "list"), (False, "form")],
            "domain": [("id", "in", self._tectora_material_lines().ids)],
            "context": {
                "default_project_id": self.roof_project_id.id,
                "default_product_id": self.product_id.id,
            },
        }
