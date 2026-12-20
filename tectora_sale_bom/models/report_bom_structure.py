# -*- coding: utf-8 -*-
from odoo import models


class ReportBomStructure(models.AbstractModel):
    _inherit = "report.mrp.report_bom_structure"

    def _get_component_data(
        self, parent_bom, parent_product, warehouse, bom_line, line_quantity,
        level, index, product_info, ignore_stock=False,
    ):
        """The cost of a component with hercalculatie.

        Its line is in the Reken-UoM (m, m² or m³) while the product, and so
        its cost, is per piece. The standard report turns one unit into the
        other on their ratio alone (1 m = 1000 pieces); the cost is that of
        the pieces the line needs: 1 m of a 3 m profile is a third of a
        piece. Not rounded up: the material list does that, per order line.
        """
        component = super()._get_component_data(
            parent_bom, parent_product, warehouse, bom_line, line_quantity,
            level, index, product_info, ignore_stock=ignore_stock,
        )
        product = bom_line.product_id
        template = product.product_tmpl_id
        if (
            template.tectora_recalc
            and template.tectora_recalc_size > 0.0
            and bom_line.uom_id == template._tectora_recalc_uom_record()
        ):
            company = parent_bom.company_id or self.env.company
            pieces = template._tectora_recalc_pieces(line_quantity)
            component["bom_cost"] = company.currency_id.round(
                pieces * product.with_company(company).standard_price
            )
        return component
