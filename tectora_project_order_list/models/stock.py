# -*- coding: utf-8 -*-
"""Deliveries from the warehouse to the site.

Material reaches a site in three ways: the vendor ships it there (dropship),
it is taken from the warehouse stock, or the vendor ships it to the warehouse
and the warehouse forwards it. The last two leave the warehouse on the
project's outgoing delivery, which this file finds or creates."""
from odoo import api, fields, models
from odoo.exceptions import UserError


class StockMove(models.Model):
    _inherit = "stock.move"

    tectora_purchase_line_id = fields.Many2one(
        "purchase.order.line",
        string="Doorlevering van inkooplijn",
        index="btree_not_null",
        ondelete="set null",
        help="De inkooplijn waarvan het ontvangen materiaal met deze beweging "
        "van het magazijn naar de werf gaat.",
    )


class StockPicking(models.Model):
    _inherit = "stock.picking"

    @api.model
    def _tectora_site_picking(self, project=None, roof=None, company=None, warehouse=None):
        """The open outgoing delivery of the order list to the site of a
        project (``project.project``) or roof project, or a new one: from the
        company's warehouse (or ``warehouse``) to the site. What is taken
        from stock and what is forwarded after a receipt share it, as long as
        it has not left."""
        if not roof and project:
            roof = project.roof_project_id
        if not project and roof:
            project = roof.project_id
        company = (
            company or (project and project.company_id) or (roof and roof.company_id)
            or self.env.company
        )
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search(
                [("company_id", "=", company.id)], limit=1
            )
        picking_type = warehouse.out_type_id
        if not picking_type:
            raise UserError(self.env._(
                "Er is geen magazijn met een leveringsbewerking voor %s.", company.name
            ))
        name = (project and project.name) or (roof and (roof.code or roof.name)) or ""
        origin = self.env._("%s · Bestellijst", name)
        domain = [
            ("picking_type_id", "=", picking_type.id),
            ("origin", "=", origin),
            ("state", "not in", ("done", "cancel")),
        ]
        if roof:
            domain.append(("tectora_roof_project_id", "in", (roof.id, False)))
        picking = self.search(domain, limit=1, order="id desc")
        if picking:
            return picking
        order = roof.sale_order_id if roof else False
        partner = (
            (order.partner_shipping_id if order else False)
            or (project and project.partner_id)
            or (roof and roof.partner_id)
        )
        destination = (
            picking_type.default_location_dest_id
            or (partner and partner.property_stock_customer)
            or self.env.ref("stock.stock_location_customers")
        )
        values = {
            "picking_type_id": picking_type.id,
            "partner_id": partner.id if partner else False,
            "origin": origin,
            "location_id": picking_type.default_location_src_id.id,
            "location_dest_id": destination.id,
            "company_id": company.id,
        }
        if roof and roof.planned_date_begin:
            values["scheduled_date"] = roof.planned_date_begin
        # On the roof project, so its material transfers (tectora_roof_stock)
        # do not ship these again.
        if roof:
            values["tectora_roof_project_id"] = roof.id
        return self.create(values)

    def _tectora_site_action(self):
        """Open these deliveries: the form of one, the list of several."""
        action = {"type": "ir.actions.act_window", "res_model": "stock.picking",
                  "target": "current"}
        if len(self) == 1:
            return dict(action, res_id=self.id, views=[(False, "form")])
        return dict(
            action, name=self.env._("Leveringen naar de werf"),
            views=[(False, "list"), (False, "form")], domain=[("id", "in", self.ids)],
        )
