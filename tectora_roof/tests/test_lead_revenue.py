# -*- coding: utf-8 -*-
"""The expected revenue of a lead is the average of its quotations."""
from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestLeadRevenue(TransactionCase):

    def test_average_of_the_quotations(self):
        env = self.env(context=dict(self.env.context, tracking_disable=True))
        partner = env["res.partner"].create({"name": "Klant"})
        product = env["product.product"].create({
            "name": "Dakwerken", "type": "service", "list_price": 100, "taxes_id": False,
        })
        lead = env["crm.lead"].create({
            "name": "Plat dak", "partner_id": partner.id, "expected_revenue": 500,
        })
        self.assertEqual(lead.expected_revenue, 500, "typed in, without a quotation")

        def quotation(price):
            return env["sale.order"].with_context(tectora_no_roof_project=True).create({
                "partner_id": partner.id, "opportunity_id": lead.id,
                "order_line": [Command.create({
                    "product_id": product.id, "product_uom_qty": 1, "price_unit": price,
                })],
            })

        first = quotation(1000)
        self.assertEqual(lead.expected_revenue, 1000)
        second = quotation(2000)
        self.assertEqual(lead.expected_revenue, 1500)
        second.order_line.price_unit = 3000
        self.assertEqual(lead.expected_revenue, 2000)
        # A cancelled quotation no longer counts.
        first.action_cancel()
        self.assertEqual(lead.expected_revenue, 3000)
