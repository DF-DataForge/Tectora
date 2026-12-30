# -*- coding: utf-8 -*-
"""The general notes come in blocks. The standard text of the settings
becomes a central block marked Standaard; the text a roof project has
becomes one block of its own, so nothing on a quotation changes."""
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {"tectora_sync": True})
    cr.execute("SELECT value FROM ir_config_parameter WHERE key = 'tectora_roof.quote_notes'")
    row = cr.fetchone()
    standard = (row[0] or "").strip() if row else ""
    Template = env["tectora.quote.note"]
    if standard and not Template.with_context(active_test=False).search([], limit=1):
        Template.create({"name": "Algemene nota's", "body": standard, "is_default": True})
    cr.execute(
        "SELECT id, quote_notes FROM tectora_roof_project "
        "WHERE COALESCE(TRIM(quote_notes), '') != ''"
    )
    # The expected revenue of a lead follows its quotations from now on.
    leads = env["crm.lead"].with_context(active_test=False).search([("order_ids", "!=", False)])
    env.add_to_compute(leads._fields["expected_revenue"], leads)
    Note = env["tectora.roof.project.note"]
    have = set(Note.search([]).project_id.ids)
    Note.create([
        {"project_id": project_id, "body": text.strip()}
        for project_id, text in cr.fetchall() if project_id not in have
    ])
