# -*- coding: utf-8 -*-
"""The spouwplaat (Solid John, multiplex) is counted over the roof edge: per
side its length x (the edge's width + its upstand). The sides are kept on the
surface from now on; read them off the existing drawings, so the spouwplaat
lines already there are counted the same way."""
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {})
    env["tectora.roof.project"].with_context(
        active_test=False, tectora_sync=True
    ).search([])._tectora_refresh_side_measures()
