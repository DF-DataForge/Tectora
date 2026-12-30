# -*- coding: utf-8 -*-
{
    "name": "Data Forge Dakmeting",
    "summary": "Teken en meet platte daken, wijs producten toe en maak offertes vanuit de meting",
    "description": """
Tectora Dakmeting
=================
Flat-roof measurement for roofing contractors, fully integrated in Odoo:

* Draw roof sections on an interactive canvas, on top of a satellite photo
  fetched from Google Maps or Mapbox.
* Sections are measured in real-world units (m, m²) using the geographic
  scale of the satellite image.
* Convert sections into roof objects (chimneys, skylights) with height and
  volume.
* Assign products to sections per coverage type (surface, edges, corners,
  drainage); quantities default to the measured area/perimeter.
* Generate a native sale.order (quotation) from the measurement in one click.
  Invoicing, Belgian VAT (21/12/6/0%), payments and reporting are handled by
  the standard Sales/Invoicing apps — install l10n_be for the Belgian chart
  of accounts and use a fiscal position for the 6% renovation rate.
* One roof project stands against one order, in both directions: an order
  created directly gets its roof project, a quotation can be made from either
  side, and customer, opportunity, salesperson, deadline and pricelist/project
  type are kept equal.
* Confirming the order creates the plannable project (Odoo Project), the
  basis of the post-calculation: revenue, material and purchase costs,
  invoices and timesheets are logged on it. Opening a project shows its
  dashboard -- revenue and costs, deliveries, tasks, team planning and the roof
  measurement itself -- with every card opening the records behind it and the
  order and the roof project one click away.
* Every product carries two time norms, hours of execution and hours of
  demolition per sold unit (filled from the werkuren of the Stuklijst export
  by tectora_boms); the quotation shows both per line and totals them, with
  the working days, and confirming the order puts them as allocated time on
  the project's tasks "Afbraakwerken" and "Uitvoeringswerken", which follow
  later quantity changes and on which the hours are logged.
* The quotation mirrors the roof project: its chapter lines (Algemene werken,
  Veiligheid, Afbraak, Opbouw, ...) are the project-level lines of the roof
  project and the measurement lines come from the drawing, so m² and m
  quantities on the order follow the roof's area and perimeter.
* Ploegen are configured on the employee (Employees -> Work -> Ploeg, and
  Employees -> Configuration -> Ploegen); the Employees app opens grouped per
  team.
* A roof project can consist of several roofs (Daken), each with its own
  plan: the drawing tab shows one roof at a time and "Plan openen" swaps in
  another. On the quotation, after a template is chosen, "Daken toevoegen"
  asks how many roofs and a description of each; every roof gets a
  subsection under the afbouw- and opbouwwerken with the template's works,
  whose quantities follow that roof's plan. The template's type
  (renovatie / nieuwbouw) sets the pricelist and so the project type.
    """,
    "version": "20.0.3.115.0",
    "category": "Sales",
    "license": "Other proprietary",
    "author": "Data Forge",
    "website": "https://www.data-forge.be",
    "depends": ["sale_management", "crm", "sale_crm", "project", "sale_project", "hr"],
    "external_dependencies": {"python": ["requests", "PIL"]},
    "data": [
        "security/ir.access.csv",
        "data/ir_sequence_data.xml",
        "data/roof_usage_data.xml",
        "data/utm_source_data.xml",
        "data/project_task_type_data.xml",
        "data/partner_title_data.xml",
        "views/roof_project_views.xml",
        "views/roof_object_views.xml",
        "views/roof_material_views.xml",
        "views/roof_team_views.xml",
        "views/hr_employee_views.xml",
        "views/roof_planning_views.xml",
        "views/sale_order_views.xml",
        "views/add_roofs_views.xml",
        "views/project_project_views.xml",
        "views/res_config_settings_views.xml",
        "views/product_category_views.xml",
        "views/product_template_views.xml",
        "views/crm_lead_views.xml",
        "views/res_partner_views.xml",
        "views/sale_portal_templates.xml",
        "report/roof_project_report.xml",
        "report/sale_order_report.xml",
        "report/roof_project_info_report.xml",
        "report/terms_report.xml",
        "views/menus.xml",
        "views/skylux_views.xml",
        "views/quote_note_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "tectora_roof/static/src/roof_form/chatter_bottom.js",
            "tectora_roof/static/src/sale_order_line/add_line_below_selection.xml",
            "tectora_roof/static/src/sale_order_line/add_line_below_selection.js",
            "tectora_roof/static/src/sale_order_line/catalog_insert_position.js",
            "tectora_roof/static/src/sale_order_line/enter_adds_line.js",
            "tectora_roof/static/src/roof_canvas/roof_canvas.scss",
            "tectora_roof/static/src/roof_canvas/roof_canvas.xml",
            "tectora_roof/static/src/roof_canvas/roof_canvas.js",
            "tectora_roof/static/src/roof_canvas/product_picker_dialog.xml",
            "tectora_roof/static/src/roof_canvas/product_picker_dialog.js",
            "tectora_roof/static/src/roof_canvas/roof_view3d.xml",
            "tectora_roof/static/src/roof_canvas/roof_view3d.js",
            "tectora_roof/static/src/roof_canvas/edge_length_dialog.xml",
            "tectora_roof/static/src/roof_canvas/edge_length_dialog.js",
            "tectora_roof/static/src/quote_builder/quote_builder.scss",
            "tectora_roof/static/src/quote_builder/quote_builder.xml",
            "tectora_roof/static/src/quote_builder/quote_builder.js",
            "tectora_roof/static/src/roof_checklist/roof_checklist.xml",
            "tectora_roof/static/src/roof_checklist/roof_checklist.js",
            "tectora_roof/static/src/project_dashboard/project_dashboard.scss",
            "tectora_roof/static/src/project_overview/project_overview.scss",
            "tectora_roof/static/src/project_overview/project_overview.xml",
            "tectora_roof/static/src/project_overview/project_overview.js",
        ],
    },
    "application": True,
    "installable": True,
}
