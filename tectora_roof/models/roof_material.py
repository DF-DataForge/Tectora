# -*- coding: utf-8 -*-
from markupsafe import Markup

from odoo import api, fields, models
from odoo.tools import float_compare


class TectoraRoofMaterial(models.Model):
    _name = "tectora.roof.material"
    _description = "Roof Project Material Requirement"
    _order = "project_id, sequence, id"

    project_id = fields.Many2one(
        "tectora.roof.project",
        string="Dakproject",
        required=True,
        ondelete="cascade",
        index=True,
    )
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(related="project_id.company_id", store=True)
    currency_id = fields.Many2one(related="project_id.currency_id")
    product_id = fields.Many2one(
        "product.product", string="Materiaal", required=True, index=True
    )
    product_uom_id = fields.Many2one(
        "uom.uom", string="Eenheid",
        compute="_compute_product_uom_id", store=True, readonly=False, precompute=True,
    )
    quantity = fields.Float(
        string="Benodigde hoeveelheid", digits="Product Unit of Measure"
    )
    source_product_id = fields.Many2one(
        "product.product",
        string="Uit verkoopproduct",
        help="The sold product this material requirement was exploded from.",
    )
    bom_name = fields.Char(
        string="Stuklijst",
        help="Name of the bill of materials the requirement comes from; empty "
        "when the sold product has no bill of materials and is itself the "
        "material.",
    )
    sale_order_id = fields.Many2one(
        "sale.order", string="Verkooporder", index=True, ondelete="cascade"
    )
    sale_order_line_id = fields.Many2one(
        "sale.order.line", string="Orderlijn", ondelete="cascade"
    )
    unit_cost = fields.Float(
        string="Kostprijs/eenheid", compute="_compute_costs", digits="Product Price"
    )
    cost_subtotal = fields.Monetary(
        string="Kost",
        compute="_compute_costs",
        store=True,
        currency_field="currency_id",
    )
    notes = fields.Char(string="Notities")
    product_categ_id = fields.Many2one(
        related="product_id.categ_id", string="Productcategorie", store=True, index=True
    )
    # A line somebody added by hand, on top of what the bills of materials
    # of the order give: it stays when the list is built again from the
    # order. The lines built from the order are written with False.
    is_extra = fields.Boolean(
        string="Extra",
        default=True,
        help="Met de hand toegevoegd, bovenop de stuklijsten van de "
        "verkochte producten. Een extra lijn blijft staan wanneer de "
        "materiaallijst opnieuw wordt opgebouwd uit de order.",
    )

    origin_html = fields.Html(
        string="Herkomst",
        compute="_compute_origin_html",
        sanitize=False,
        help="Uit welke orderlijnen en stuklijsten dit materiaal komt.",
    )

    def _compute_origin_html(self):
        for line in self:
            line.origin_html = line._origin_html()

    def _origin_html(self):
        """The pop-up of the material list: per order line and bill of
        materials what it adds to this material line."""
        self.ensure_one()
        _ = self.env._
        if self.is_extra or not self.sale_order_id:
            return Markup("<p>%s</p>") % _(
                "Met de hand toegevoegd aan de materiaallijst: dit materiaal komt "
                "niet uit de stuklijsten van een verkooporder."
            )
        Uom = self.env["uom.uom"]
        unit = self.product_uom_id or self.product_id.uom_id
        rows, total = [], 0.0
        for origin in self.sale_order_id._tectora_material_origins(self.product_id):
            uom = Uom.browse(origin.get("product_uom_id")) or self.product_id.uom_id
            quantity = origin["quantity"]
            if uom != unit:
                if not uom._has_common_reference(unit):
                    # Another kind of unit: on a material line of its own.
                    continue
                quantity = uom._compute_quantity(quantity, unit, round=False)
            total += quantity
            sale_line = self.env["sale.order.line"].browse(origin["sale_order_line_id"])
            rows.append(Markup(
                "<tr><td>%s</td><td class='text-end text-nowrap'>%s %s</td><td>%s</td>"
                "<td class='text-end text-nowrap'>%s %s</td></tr>"
            ) % (
                (sale_line.name or sale_line.product_id.display_name or "").split("\n")[0],
                round(sale_line.product_uom_qty, 2),
                sale_line.product_uom_id.name or "",
                origin.get("bom_name") or _("geen stuklijst: het verkochte product zelf"),
                round(quantity, 2),
                unit.name or "",
            ))
        if not rows:
            return Markup("<p>%s</p>") % _(
                "Verkooporder %s heeft dit product nu niet meer nodig: de order of "
                "de stuklijst is gewijzigd sinds de materiaallijst is opgebouwd.",
                self.sale_order_id.name,
            )
        html = Markup(
            "<p>%s</p><table class='table table-sm'><thead><tr>"
            "<th>%s</th><th class='text-end'>%s</th><th>%s</th><th class='text-end'>%s</th>"
            "</tr></thead><tbody>%s</tbody><tfoot><tr>"
            "<th colspan='3'>%s</th><th class='text-end text-nowrap'>%s %s</th>"
            "</tr></tfoot></table>"
        ) % (
            _("Verkooporder %s", self.sale_order_id.name),
            _("Orderlijn"), _("Verkocht"), _("Stuklijst"), _("Nodig"),
            Markup("").join(rows),
            _("Totaal"), round(total, 2), unit.name or "",
        )
        if float_compare(total, self.quantity, precision_digits=2) != 0:
            html += Markup("<p class='text-muted'>%s</p>") % _(
                "Op de materiaallijst staat %(quantity)s %(unit)s: de hoeveelheid is "
                "afgerond op hele stuks, met de hand aangepast, of de order is "
                "gewijzigd sinds de lijst is opgebouwd.",
                quantity=round(self.quantity, 2), unit=unit.name or "",
            )
        return html

    def action_open_origin(self):
        """The pop-up behind the small icon of the material list."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Herkomst · %s", self.product_id.display_name),
            "res_model": self._name,
            "res_id": self.id,
            "views": [(self.env.ref("tectora_roof.view_tectora_roof_material_origin").id, "form")],
            "target": "new",
        }

    @api.depends("product_id")
    def _compute_display_name(self):
        """The material, not "tectora.roof.material,24", in the breadcrumb
        and in links."""
        for line in self:
            line.display_name = line.product_id.display_name or self.env._("Nieuw materiaal")

    @api.depends("product_id")
    def _compute_product_uom_id(self):
        """The product's own unit, for a line added by hand; a line built
        from the order comes with its unit and keeps it."""
        for line in self:
            if line.product_id and (
                not line.product_uom_id or line._origin.product_id != line.product_id
            ):
                line.product_uom_id = line.product_id.uom_id

    @api.depends("quantity", "product_id.standard_price")
    def _compute_costs(self):
        for line in self:
            line.unit_cost = line.product_id.standard_price
            line.cost_subtotal = line.quantity * line.product_id.standard_price
