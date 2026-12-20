# -*- coding: utf-8 -*-
from odoo import models
from odoo.tools import float_round


class ProductProduct(models.Model):
    _inherit = "product.product"

    def _set_price_from_bom(self, boms_to_recompute=False):
        """"Prijs berekenen uit stuklijst" on a works item.

        The standard looks the bill of materials up with ``_bom_find``, which
        drops services, and the works items Tectora sells are services: the
        button did nothing on them. Their bill of materials is looked up
        here, the variant's own before the template's, as Odoo orders them.
        """
        self.ensure_one()
        if self.type != "service":
            return super()._set_price_from_bom(boms_to_recompute=boms_to_recompute)
        boms = self.env["mrp.bom"].search(
            [
                ("company_id", "in", [False, self.env.company.id]),
                "|", ("product_id", "=", self.id),
                "&", ("product_id", "=", False),
                ("product_tmpl_id", "=", self.product_tmpl_id.id),
            ],
            order="sequence, id",
        )
        bom = boms.filtered("product_id")[:1] or boms[:1]
        if bom:
            self.standard_price = self._compute_bom_price(
                bom, boms_to_recompute=boms_to_recompute,
            )

    def _get_bom_components_price(self, bom, boms_to_recompute=False, byproduct_bom=False):
        """"Prijs berekenen uit stuklijst" with components with hercalculatie.

        Their lines are in the Reken-UoM (m, m² or m³), their cost is per
        piece. The standard computation turns one unit into the other on
        their ratio alone (1 m = 1000 pieces); such a line costs the pieces
        it needs: 1 m of a 3 m profile is a third of a piece, the safety
        margin included, not rounded up.

        The standard result is kept and the difference of those lines is
        added to it, through the same steps the standard takes after its
        sum (by-products' cost share, per quantity of the bill of materials,
        in the product's unit).
        """
        price = super()._get_bom_components_price(
            bom, boms_to_recompute=boms_to_recompute, byproduct_bom=byproduct_bom,
        )
        self.ensure_one()
        if not bom:
            return price
        difference = 0.0
        for line in bom.bom_line_ids:
            if line._skip_bom_line(self):
                continue
            product = line.product_id
            template = product.product_tmpl_id
            if (
                not template.tectora_recalc
                or template.tectora_recalc_size <= 0.0
                or line.uom_id != template._tectora_recalc_uom_record()
            ):
                continue
            if line.child_bom_id and boms_to_recompute and line.child_bom_id in boms_to_recompute:
                cost = product._compute_bom_price(
                    line.child_bom_id, boms_to_recompute=boms_to_recompute,
                )
            else:
                cost = product.standard_price
            standard = product.uom_id._compute_price(cost, line.uom_id) * line.product_qty
            difference += template._tectora_recalc_pieces(line.product_qty) * cost - standard
        if not difference:
            return price
        if byproduct_bom:
            lines = bom.byproduct_ids.filtered(lambda b: b.product_id == self and b.cost_share != 0)
            quantity = sum(
                line.uom_id._compute_quantity(line.product_qty, self.uom_id, round=False)
                for line in lines
            )
            share = sum(lines.mapped("cost_share"))
            if share and quantity:
                price += difference * share / 100 / quantity
            return price
        share = sum(bom.byproduct_ids.mapped("cost_share"))
        if share:
            difference *= float_round(1 - share / 100, precision_rounding=0.0001)
        return price + bom.uom_id._compute_price(difference / bom.product_qty, self.uom_id)
