# -*- coding: utf-8 -*-
"""20.0.1.0.0 kept the articles in models of its own; from 20.0.2.0.0 they are
articles of the Knowledge app, under the same external ids.

The old records were loaded noupdate: their external ids would make the new
articles be skipped, and the portal card "Kennisplatform" would stay behind
with a link to a page that is gone. Both are removed here; the old models and
their tables go with the upgrade itself.
"""

OLD_MODELS = (
    "tectora.knowledge.article",
    "tectora.knowledge.category",
    "tectora.knowledge.audience",
)


def migrate(cr, version):
    if not version:
        return
    cr.execute(
        "SELECT res_id FROM ir_model_data"
        " WHERE module = 'tectora_knowledge' AND name = 'portal_entry_knowledge'"
        " AND model = 'portal.entry'"
    )
    entry_ids = [row[0] for row in cr.fetchall()]
    if entry_ids:
        cr.execute("DELETE FROM portal_entry WHERE id IN %s", [tuple(entry_ids)])
        cr.execute(
            "DELETE FROM ir_model_data"
            " WHERE module = 'tectora_knowledge' AND name = 'portal_entry_knowledge'"
        )
    cr.execute(
        "DELETE FROM ir_model_data WHERE module = 'tectora_knowledge' AND model IN %s",
        [OLD_MODELS],
    )
