# -*- coding: utf-8 -*-
from odoo import api, fields, models, tools
from odoo.exceptions import UserError

from .roof_material import SUPPLY_FLOWS

# From the least to the most advanced: a product on several material lines
# shows the step that is still behind.
PRODUCT_STATES = ["to_order", "rfq", "ordered", "received", "stock"]


# Where a product stands on its way to the site.
LOGISTICS_STATES = [
    ("to_decide", "Te bestellen of uit magazijn"),
    ("rfq", "Prijsaanvraag"),
    ("ordered", "Besteld — wacht op leverancier"),
    ("to_forward", "In magazijn — nog naar de werf"),
    ("to_prepare", "Uit magazijn — nog klaar te zetten"),
    ("prepared", "Levering naar de werf klaargezet"),
    ("delivered", "Geleverd op de werf"),
]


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
    supply_flow = fields.Selection(
        SUPPLY_FLOWS, string="Aanlevering", readonly=True,
        help="Hoe het product op de werf komt: rechtstreeks van de "
        "leverancier, via het magazijn (ontvangen en doorleveren) of uit de "
        "voorraad van het magazijn.",
    )
    logistics_state = fields.Selection(
        LOGISTICS_STATES, string="Stap",
        compute="_compute_logistics", search="_search_logistics_state",
        help="Waar het product staat op weg naar de werf.",
    )
    received_qty = fields.Float(
        string="Ontvangen", digits="Product Unit", compute="_compute_logistics",
        help="Ontvangen van de leverancier: in het magazijn, of op de werf "
        "bij een rechtstreekse levering.",
    )
    site_qty = fields.Float(
        string="Op levering naar werf", digits="Product Unit", compute="_compute_logistics",
        help="Staat op een uitgaande levering van het magazijn naar de werf.",
    )
    site_done_qty = fields.Float(
        string="Geleverd op werf", digits="Product Unit", compute="_compute_logistics",
        help="Door het magazijn geleverd, of rechtstreeks door de leverancier.",
    )
    site_picking_ids = fields.Many2many(
        "stock.picking", string="Leveringen naar de werf", compute="_compute_logistics"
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
                       (ARRAY[%(flows)s])[
                           MIN(CASE COALESCE(m.supply_flow, 'undecided') %(flow_ranks)s ELSE 1 END)
                       ] AS supply_flow,
                       COUNT(*) AS line_count
                  FROM tectora_roof_material m
                  JOIN product_product p ON p.id = m.product_id
                  JOIN product_template t ON t.id = p.product_tmpl_id
                 WHERE t.type = 'consu' AND m.quantity > 0
                 GROUP BY m.project_id, m.product_id
            )
        """ % {
            "table": self._table, "states": states, "ranks": ranks,
            "flows": ", ".join("'%s'" % flow for flow, _label in SUPPLY_FLOWS),
            "flow_ranks": " ".join(
                "WHEN '%s' THEN %s" % (flow, rank)
                for rank, (flow, _label) in enumerate(SUPPLY_FLOWS, 1)
            ),
        })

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

    def _tectora_site_moves(self):
        """The moves of this product on the outgoing deliveries from the
        warehouse to the site of the roof project."""
        self.ensure_one()
        pickings = self.roof_project_id.material_picking_ids.filtered(
            lambda picking: picking.state != "cancel" and picking.picking_type_code == "outgoing"
        )
        return pickings.move_ids.filtered(
            lambda move: move.product_id == self.product_id and move.state != "cancel"
        )

    @api.depends("roof_project_id", "product_id")
    def _compute_logistics(self):
        for row in self:
            unit = row.product_id.uom_id
            lines = row._tectora_material_lines()
            needed = sum(line._quantity_in_product_uom() for line in lines)
            purchase_lines = (
                lines.purchase_line_id | lines.order_list_product_ids.purchase_line_id
            ).filtered(lambda line: line.state != "cancel")
            received = sum(
                line.uom_id._compute_quantity(line.qty_received, unit) for line in purchase_lines
            )
            moves = row._tectora_site_moves()
            on_delivery = sum(
                move.uom_id._compute_quantity(move.product_uom_qty, unit) for move in moves
            )
            delivered = sum(
                move.uom_id._compute_quantity(move.quantity, unit)
                for move in moves if move.state == "done"
            )
            flow = row.supply_flow
            if flow == "site":
                # The vendor's delivery on the site is the receipt.
                delivered += received
                state = {"rfq": "rfq", "ordered": "ordered", "received": "delivered"}.get(
                    row.purchase_state, "to_decide"
                )
            elif unit.compare(needed, 0.0) > 0 and unit.compare(delivered, needed) >= 0:
                state = "delivered"
            elif unit.compare(on_delivery, 0.0) > 0 and unit.compare(on_delivery, needed) >= 0:
                state = "prepared"
            elif flow == "warehouse":
                if unit.compare(received, on_delivery) > 0:
                    state = "to_forward"
                elif row.purchase_state == "rfq":
                    state = "rfq"
                else:
                    state = "prepared" if unit.compare(on_delivery, 0.0) > 0 else "ordered"
            elif flow == "stock":
                state = "prepared" if unit.compare(on_delivery, 0.0) > 0 else "to_prepare"
            else:
                state = "to_decide"
            row.received_qty = received
            row.site_qty = on_delivery
            row.site_done_qty = delivered
            row.site_picking_ids = moves.picking_id
            row.logistics_state = state

    def _search_logistics_state(self, operator, value):
        if operator not in ("=", "!=", "in", "not in"):
            raise UserError(self.env._("Deze zoekbewerking wordt niet ondersteund."))
        values = value if isinstance(value, (list, tuple, set)) else [value]
        rows = self.search([]).filtered(lambda row: row.logistics_state in values)
        return [("id", "not in" if operator in ("!=", "not in") else "in", rows.ids)]

    @api.model
    def action_add_products(self):
        """"Product toevoegen" above the list: a few products with their
        quantity, onto the material list of the project the list is of (to
        choose when it shows all projects)."""
        roof_id = self.env.context.get("default_roof_project_id") or self[:1].roof_project_id.id
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Producten toevoegen aan de bestellijst"),
            "res_model": "tectora.order.product.add",
            "views": [(False, "form")],
            "target": "new",
            "context": {
                "default_roof_project_id": roof_id,
                "tectora_fixed_project": bool(self.env.context.get("default_roof_project_id")),
            },
        }

    def action_deliver_from_warehouse(self):
        """The selected products come straight from the warehouse stock: an
        outgoing delivery to the site, per roof project."""
        lines = self.env["tectora.roof.material"]
        for row in self:
            lines |= row._tectora_material_lines()
        return lines.action_deliver_from_warehouse()

    def action_open_site_pickings(self):
        self.ensure_one()
        return self.site_picking_ids._tectora_site_action()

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
