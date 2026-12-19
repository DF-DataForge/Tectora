# -*- coding: utf-8 -*-
{
    "name": "Tectora Kennisplatform",
    "summary": "Handleidingen, werkwijzen en instructievideo's van het "
    "Tectora-platform, als artikels in de app Kennis",
    "description": """
Tectora Kennisplatform
======================
The knowledge base of the Tectora platform, as articles in Odoo's own
Knowledge app (Enterprise).

* One workspace article **Tectora Kennisplatform**, a child article per
  subject (go-live, werkwijze, verkoop, dakmeting, project en planning,
  materiaal en inkoop, werf en portaal, beheer) and the how-to articles under
  those: who it is for, the screen recording, the text with screenshots and
  the video script.
* Ships the screenshots and screen recordings made on Odoo 20. The articles
  are written in Markdown (`content/`) and built into the data file with
  `tools/build_data.py`; they load once (noupdate) and are then maintained in
  the Knowledge app.

Adds no model, view or menu of its own. Installed by hand.
    """,
    "version": "20.0.1.0.0",
    "category": "Productivity",
    "license": "Other proprietary",
    "author": "Data Forge",
    "website": "https://www.data-forge.be",
    "depends": ["knowledge"],
    "data": [
        "data/knowledge_article_data.xml",
    ],
    "installable": True,
}
