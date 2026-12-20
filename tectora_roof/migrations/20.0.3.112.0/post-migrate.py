# -*- coding: utf-8 -*-
"""The material list tells the lines added by hand (Extra) from those built
from the order. The new column comes in with its default, True, on every
existing line: the lines of an order are built from it, so not extra."""


def migrate(cr, version):
    if not version:
        return
    cr.execute(
        "UPDATE tectora_roof_material SET is_extra = (sale_order_id IS NULL)"
    )
