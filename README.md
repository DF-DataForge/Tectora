# Tectora

Odoo 20 addons for Tectora, flat-roof measurement and quoting for roofing
contractors.

## Modules

| Module | Description |
|---|---|
| [`tectora_roof`](tectora_roof/) | Tectora Dakmeting — draw and measure flat roofs on a satellite photo, assign products per coverage type and generate a quotation from the measurement. One roof project stands against one sale order (synchronised both ways); confirming the order creates the plannable project with its dashboard (revenue and costs, deliveries, tasks, team planning). |
| [`tectora_roof_stock`](tectora_roof_stock/) | Bridge to Inventory: the material list of a roof project becomes an outgoing transfer, only for what is not on one yet. Installs itself with Inventory. |
| [`tectora_roof_planning`](tectora_roof_planning/) | The project planner, in the Project app (Project → Planning) and without Odoo's Planning app: the work blocks on a gantt per ploeg, per medewerker and per project, planned directly on a project; scissors, free moments of the teams, planning a project with one click from its dashboard, planned hours, double bookings and the weather forecast on every block. The employee portal reads the same blocks. Needs the gantt view (`web_gantt`, Enterprise); installed by hand. |
| [`tectora_teams`](tectora_teams/) | The app Ploegen: a ploeg is made of contacts (not employees) with a ploegbaas, and has the vehicles of the Fleet app assigned to it; the vehicle form, list and search show the ploeg, a work block shows the vehicles of its ploeg. Who is also an employee still takes part in the planner and the portal, through the work contact. Installed by hand; installs Fleet. |
| [`tectora_project_tasks`](tectora_project_tasks/) | Task follow-up per project phase: phases become milestones, task templates (with subtasks and options) become tasks on every new project, and the project dashboard gets a "Taken" block with the phase timeline and a task page to tick them off. Ships with an empty template. Installs itself with `tectora_roof`. |
| [`tectora_project_order_list`](tectora_project_order_list/) | Order list (bestellijst) per project: standard parts (configured per company, none shipped) to tick off, with supplier, order and delivery dates, and a request for quotation in one click ("Stock eerst" orders only the shortage); a "Bestellijst" block on the project dashboard and an order list page. Installs itself with `tectora_project_tasks` and Purchase. |
| [`tectora_contact_type`](tectora_contact_type/) | Contacttype op de contacten (particulieren, energiehuizen, bouwonderneming, architect, syndicus, niet particulieren, steden en gemeentes), op het formulier, in de lijst, om op te zoeken en te groeperen. Installed by hand: a field on `res.partner` must never be served without its column. |
| [`tectora_quote_builder`](tectora_quote_builder/) | Headers and footers of the quotation (Quote Builder) on every new quotation, also those made in code, printed in the document layout (the PDF's own band left out) and with the customer's name on the cover. Installs itself with `tectora_roof`. |
| [`tectora_quotation_import`](tectora_quotation_import/) | Offerte-import uit het oude systeem (Simpla-export): elke offerte wordt een verkooporder met verkoopkans, in de staat en fase van haar status (lopende offerte of gewonnen, instelbaar per status), opnieuw te draaien op elke nieuwe export zonder dubbels; daarna de projecten, gekoppeld aan hun orders en ingepland op de dakwerkersploegen. |
| [`tectora_lead_connector`](tectora_lead_connector/) | Leadconnectoren: quote requests from lead platforms (AannemerOffertes.be) arrive through a signed webhook and become CRM leads (contact, address, salutation, planning and competitors in the notes, configured source/team/salesperson), without duplicates when a request is received again; every request is logged and can be reprocessed. |
| [`tectora_portal`](tectora_portal/) | Medewerkersportaal: employees log in as portal users, see their sites (overview, materials, roof plan, execution reports) and register hours with a start/stop timer that books timesheets for the planned crew. |
| [`tectora_report_layout`](tectora_report_layout/) | The Tectora document layouts: the roof-edge header, the Tectora letterhead (briefpapier) in its two colour schemes and the letterhead with the roof edge, as choices in Settings → Configure Document Layout, applied to every printed document. |
| [`tectora_products`](tectora_products/) | Supplier catalogue, price book and quotation templates. |
| [`tectora_boms`](tectora_boms/) | Bills of materials of the works items, for the material list: the imported export plus a demo set with one complete bill of materials per works item, keyed on product codes ([`docs/demo_stuklijsten.md`](docs/demo_stuklijsten.md)). |
| [`tectora_sale_bom`](tectora_sale_bom/) | Bill of materials made to measure per order line: adapt the components of a works item on the quotation (per sold unit or fixed per line, with cost, margin and computed price); the material list uses them instead of the product's, and they can be saved as the product's default bill of materials. Installs itself with `tectora_roof` and `tectora_boms`. |
| [`tectora_purchase`](tectora_purchase/) | Orders the material list at the configured vendors: two logistic routes (dropship to the site, delivery to the warehouse) and one-click purchase orders from the material need overview. Installs itself with Purchase, Inventory and Dropshipping. |
| [`tectora_purchase_portal`](tectora_purchase_portal/) | The three logistic lists of a site (pick-up at the own warehouse, receipts at the warehouse, dropship on site) on the employee portal, with their PDF. Installs itself with both. |

The application originates from the standalone BROOF app
(React + Express + PostgreSQL), which was rewritten as a native Odoo module
then migrated to Odoo 19 and to Odoo 20 (this `20.0` branch; see
[`UPGRADE_NOTES.md`](UPGRADE_NOTES.md); the Odoo 19 modules stay on `main`). Customers, products, quotations, invoicing and
Belgian VAT are handled by the standard Odoo Sales/Invoicing apps.

## Installation

1. Clone this repository and add it to your Odoo `addons_path` (or copy
   `tectora_roof/` into an existing addons directory).
2. Update the app list and install **Tectora Dakmeting**
   (`sale_management` and `crm` are installed as dependencies).
3. For Belgian VAT, install the Belgian localization (`l10n_be`).
4. Optional: in *Settings → Tectora Dakmeting*, set a Google Maps API key or
   a Mapbox access token to enable satellite backgrounds.

Requires **Odoo 20.0** (Python 3.12+). See [`tectora_roof/README.md`](tectora_roof/README.md)
for the full workflow and data-model notes.
