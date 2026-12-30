# -*- coding: utf-8 -*-
from odoo import fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    tectora_roof_project_id = fields.Many2one(
        "tectora.roof.project",
        string="Dakproject",
        index="btree_not_null",
        ondelete="set null",
        copy=False,
        help="Het dakproject waarvan deze levering de materiaallijst (of een "
        "deel ervan) naar de werf brengt.",
    )

    def _create_backorder(self, *args, **kwargs):
        """What could not leave yet stays a delivery of the roof project."""
        backorders = super()._create_backorder(*args, **kwargs)
        for backorder in backorders:
            roof = backorder.backorder_id.tectora_roof_project_id
            if roof and not backorder.tectora_roof_project_id:
                backorder.tectora_roof_project_id = roof
        return backorders
