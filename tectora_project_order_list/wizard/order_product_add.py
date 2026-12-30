# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError


class TectoraOrderProductAdd(models.TransientModel):
    """"Product toevoegen" on the order list per product: a few products
    with their quantity, added to the project's material list as extra lines
    (they stay when the list is built again from the order). From there they
    are ordered, or delivered from the warehouse, like any other product."""

    _name = "tectora.order.product.add"
    _description = "Bestellijst: producten toevoegen"

    roof_project_id = fields.Many2one(
        "tectora.roof.project", string="Dakproject", required=True,
        help="Het project waarvan de bestellijst de producten krijgt.",
    )
    line_ids = fields.One2many("tectora.order.product.add.line", "wizard_id", string="Producten")

    def action_add(self):
        self.ensure_one()
        lines = self.line_ids.filtered("product_id")
        if not lines:
            raise UserError(self.env._("Kies minstens één product om toe te voegen."))
        for line in lines:
            if line.quantity <= 0:
                raise UserError(self.env._(
                    "Geef een hoeveelheid groter dan nul voor '%s'.", line.product_id.display_name
                ))
        # Whoever works with the order list may add to it, also without the
        # sales rights the material list itself asks.
        self.env["tectora.roof.material"].sudo().create([{
            "project_id": self.roof_project_id.id,
            "product_id": line.product_id.id,
            "quantity": line.quantity,
            "notes": line.note or self.env._("Toegevoegd op de bestellijst"),
            "is_extra": True,
        } for line in lines])
        self.roof_project_id.message_post(body=self.env._(
            "Toegevoegd aan de bestellijst: %s.",
            ", ".join(
                "%s (%s %s)" % (
                    line.product_id.display_name, round(line.quantity, 2),
                    line.uom_id.name or "",
                ) for line in lines
            ),
        ))
        # Back on the list, with the new products on it.
        return {"type": "ir.actions.client", "tag": "soft_reload"}


class TectoraOrderProductAddLine(models.TransientModel):
    _name = "tectora.order.product.add.line"
    _description = "Bestellijst: toe te voegen product"

    wizard_id = fields.Many2one("tectora.order.product.add", required=True, ondelete="cascade")
    product_id = fields.Many2one(
        "product.product", string="Product", required=True,
        domain=[("type", "=", "consu")],
    )
    quantity = fields.Float(string="Hoeveelheid", digits="Product Unit", default=1.0)
    uom_id = fields.Many2one(related="product_id.uom_id", string="Eenheid")
    vendor_id = fields.Many2one(
        "res.partner", string="Leverancier", compute="_compute_product_info",
        help="De eerste leverancier van het product (tab Inkoop).",
    )
    free_qty = fields.Float(
        string="Vrij op voorraad", digits="Product Unit", compute="_compute_product_info"
    )
    note = fields.Char(string="Notitie")

    @api.depends("product_id")
    def _compute_product_info(self):
        for line in self:
            product = line.product_id
            line.vendor_id = product.sudo().seller_ids[:1].partner_id
            line.free_qty = product.free_qty if product.is_storable else 0.0
