# -*- coding: utf-8 -*-
"""A material line ordered through another route than the one it had on the
board kept its old route: a line on a dropship order still read "levering
aan magazijn", and the dropship order listed its own products as material
to fetch at the warehouse. The lines take the route of their order, and the
pickup notes of the open dropship orders are written again."""
from odoo import SUPERUSER_ID, api

AUTO_HEADER = "Af te halen aan het magazijn voor"


def migrate(cr, version):
    if not version:
        return
    cr.execute(
        """
        UPDATE tectora_roof_material m
           SET logistics_route_id = po.tectora_logistics_route_id
          FROM purchase_order_line pol
          JOIN purchase_order po ON po.id = pol.order_id
         WHERE m.purchase_line_id = pol.id
           AND po.state != 'cancel'
           AND po.tectora_logistics_route_id IS NOT NULL
           AND m.logistics_route_id IS DISTINCT FROM po.tectora_logistics_route_id
        """
    )
    env = api.Environment(cr, SUPERUSER_ID, {})
    env.invalidate_all()
    Wizard = env["tectora.purchase.from.material"]
    orders = env["purchase.order"].search([
        ("tectora_warehouse_pickup", "=", True),
        ("tectora_roof_project_id", "!=", False),
        ("state", "in", ("draft", "sent", "to approve", "purchase")),
    ])
    for order in orders:
        old = order.tectora_warehouse_pickup_note or ""
        if not old.startswith(AUTO_HEADER):
            # Written by hand: left as it is.
            continue
        # What the office typed under the list is kept.
        remark = old.split("\n\n", 1)[1] if "\n\n" in old else False
        note = Wizard.new({"warehouse_pickup_note": remark})._pickup_note(
            order.tectora_roof_project_id
        )
        order.write({
            "tectora_warehouse_pickup": bool(note),
            "tectora_warehouse_pickup_note": note,
        })
