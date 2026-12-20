# -*- coding: utf-8 -*-
from odoo import api, fields, models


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
