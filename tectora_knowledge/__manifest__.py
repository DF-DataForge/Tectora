# -*- coding: utf-8 -*-
{
    "name": "Tectora Kennisplatform",
    "summary": "Handleidingen, werkwijzen en instructievideo's van het "
    "Tectora-platform, in Odoo en op het medewerkersportaal",
    "description": """
Tectora Kennisplatform
======================
The knowledge base of the Tectora platform, inside Odoo.

* **Kennisplatform** (own app): articles per category (go-live, werkwijze,
  verkoop, dakmeting, project en planning, materiaal en inkoop, werf en
  portaal, beheer), with the audience they are written for, screenshots, the
  instruction video and its script, and "Gelezen" per user to follow the
  onboarding.
* **Portal**: the articles marked "Op het medewerkersportaal" are readable by
  the roofers under *Kennisplatform* (`/my/kennis`).
* Ships the articles, screenshots and screen recordings made on Odoo 20. The
  articles are written in Markdown (`content/`) and built into the data file
  with `tools/build_data.py`; they load once (noupdate) and are then
  maintained in Odoo.

Installed by hand; it adds models of its own only.
    """,
    "version": "20.0.1.0.0",
    "category": "Productivity",
    "license": "Other proprietary",
    "author": "Data Forge",
    "website": "https://www.data-forge.be",
    "depends": ["web", "portal"],
    "data": [
        "security/ir.access.csv",
        "views/knowledge_article_views.xml",
        "views/menus.xml",
        "views/portal_templates.xml",
        "data/knowledge_category_data.xml",
        "data/knowledge_article_data.xml",
        "data/portal_entry_data.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "tectora_knowledge/static/src/knowledge.scss",
        ],
        "web.assets_frontend": [
            "tectora_knowledge/static/src/knowledge_portal.scss",
        ],
    },
    "application": True,
    "installable": True,
}
