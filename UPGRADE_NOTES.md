# Odoo 19 → Odoo 20 upgrade notes

The `20.0` branch holds the Tectora addons ported to **Odoo 20.0**
(community `odoo/odoo` branch `20.0`, Python 3.12+), at the repository root
so an Odoo 20 server can use the branch as an addons path; the Odoo 19
modules stay on `main`. Every module version moved from `19.0.x.y.z`
to `20.0.x.y.z`, which is what makes Odoo 20 accept them as installable.

What changed, grouped by the Odoo 20 change that forced it.

## Access rights: `ir.access` replaces `ir.model.access` and `ir.rule`

Odoo 20 merges model access and record rules into one model, `ir.access`.
Every `security/ir.model.access.csv` became `security/ir.access.csv` with the
new columns `id,name,model_id,group_id/id,operation,domain`: the model by its
technical name, and the four `perm_*` flags as one `operation` string (`r`,
`crud`, …). The same record ids are kept. Every row has a group; a row
without a group would now be a *restriction* for everybody instead of a grant.

## Renamed and removed fields

| Where | Odoo 19 | Odoo 20 |
|---|---|---|
| `mrp.bom`, `mrp.bom.line` | `product_uom_id` | `uom_id` |
| `product.supplierinfo`, `purchase.order.line` | `product_uom_id` | `uom_id` |
| `stock.move` | `product_uom` | `uom_id` (and `name` is gone) |
| `uom.uom` | `rounding` | removed: every unit rounds on the "Product Unit" precision, through `uom.round()` / `compare()` / `is_zero()` |
| `res.partner` | `company_type` | removed: "is a company" follows from the VAT number |
| `ir.actions.report` | `report_file` | removed |

## Changed APIs

* `ir.config_parameter`: `get_param` / `set_param` are replaced by the typed
  `get_str`, `get_bool`, `get_int`, `get_float` (and `set_*`).
* `res.partner._display_address(without_company=…)` is now `without_name=…`.
* `product._select_seller()` returns the seller's data as a dict; the vendor
  pricelist line is under `"supplierinfo"`.
* `content_disposition` moved from `odoo.http` to `odoo.http.stream`.
* **Binary fields** read as a `BinaryValue` (raw bytes via `.content` or
  `.open()`, base64 via `.to_base64()`) instead of base64 bytes. Writing
  `bytes` raises: write a base64 `str`, a `BinaryValue` or
  `odoo.tools.binary.BinaryBytes(raw)`. `image_data_uri()` takes raw bytes
  too. Hence `tectora.roof.project._get_drawing_b64()` became
  `_get_drawing_png()` (raw PNG), the satellite image is stored as
  `BinaryBytes`, and the import wizards read their upload with `.open()`.
* `project._get_profitability_items()` is gone (Odoo 20 dropped the
  profitability panel for a single `real_cost`). The project dashboard now
  computes its four totals itself (`_tectora_profitability_totals`):
  invoiced and to-invoice from the order lines, billed from the costs on the
  project's analytic account, to-bill from the confirmed purchase lines charged
  to it, less what posted vendor bills cover, which is how Odoo 19 counted it.

## Views and templates

* **Sale order lines**: the list groups its fields in `<column>` elements, so
  hooks target `column[@name='price_unit']` / `column[@name='product_and_description']`.
* **Project kanban**: the card templates (and their menu) live in their own view,
  `project.view_project_card`; the "Dashboard" menu entry inherits that one.
* **QWeb `t-call`**: a `t-set` in the body of a `t-call` no longer reaches the
  called template. Parameters are attributes of the call
  (`<t t-call="…" white="True" title.translate="…"/>`). Twelve calls moved to
  that form.
* **`t-esc`** no longer exists on the server; `t-out` replaces it.
* **Portal home**: cards are `portal.entry` records now. "Mijn werven" is
  `data/portal_entry_data.xml`, counted through
  `_prepare_portal_counter_values` and shown to every employee through
  `portal.entry._filter_visible_portal_cards`.
* **Document layout**: layouts are built from shared parts
  (`web.company_address_list`, `web.external_layout_body`,
  `web.external_layout_footer_content`), and the table design is a company
  setting of its own (`report_tables_id`). The Tectora layout keeps its
  roof-edge header and colours on top of those parts; install and the
  `20.0.1.0.0` migration put companies on the default design on "Striped".
* **Icons**: Font Awesome is gone. Odoo 20 ships Material Symbols and
  `odoo_ui_icons` as `<i class="oi" data-icon="home"/>`, with
  `icon="home"` on buttons and `oi-fw` / `oi-spin` as modifiers. All
  113 icons were mapped, as were the dynamic ones (canvas toolbar and logistics
  routes).

## Client side: Owl 3

Odoo 20 runs **Owl 3**, without `useState`, `useRef` or static props:

* `static props = {…}` → `props = useProps({…})` with `t.*` types;
* `useState(…)` → `proxy(…)`;
* `useRef("x")` + `t-ref="x"` → `signal.ref()` + `t-ref="this.x"`, read as
  `this.x()`;
* templates render against `{this: component}`, so every component member
  in a template is written `this.…` (locals from `t-foreach` / `t-set` stay
  bare).

This applies to the roof canvas, its product picker and length dialogs, and
the product checklist.

## Verified

On a fresh Odoo 20.0 community database (all modules except
`tectora_roof_planning`):

* all modules install; **44 tests pass** (the existing suites, plus
  `tectora_purchase/tests/test_end_to_end.py` covering the whole flow and every
  document, and a portal check of the roof plan);
* the full flow: roof project → quotation → confirmation → material list,
  project and tasks → material delivery → purchase orders → invoice, and
  every report rendered (the quotation in its five styles and as a standard
  Odoo document, both roof sheets, the four logistics lists, purchase order,
  invoice, layout preview);
* in a browser, with no client errors: every Tectora action in every view type,
  the roof canvas (draw, select, product picker, side-length dialog, apply),
  the sale order's custom bill of materials dialog, and the employee portal
  (home, sites, every tab of a site).

## Not verified

* **`tectora_roof_planning`** (needs the Enterprise gantt view, `web_gantt`)
  is, from 20.0.2.0.0, the planner of the Project app and no longer a bridge
  to the Planning app: it does not depend on `planning` and makes no shifts
  (`planning.slot`) any more. It could not be run here (no Enterprise), so it
  does not install itself: install it by hand, after the other modules. Its
  gantt views, the `web_gantt` renderer it extends
  (`static/src/team_gantt/`) and its migration from the bridge
  (`migrations/20.0.2.0.0`) are the parts that remain untested. Upgrading a
  database with the bridge: upgrade `tectora_roof` and `tectora_roof_planning`
  together; the migration removes what the bridge put in the Planning app
  (its views on the shifts, its "Per ploeg" menu and default planner) and
  **deletes the shifts the work blocks made** -- the work blocks stay. The
  Planning app itself can be uninstalled afterwards if nothing else uses it.
* **PDF output** through wkhtmltopdf: the reports were rendered as HTML only.
* **Upgrading an existing Odoo 19 database** (through Odoo's upgrade
  service). The module migrations are in place, but no real database was
  migrated.

## Deploying a change: upgrade the modules

New code alone is not enough. A change that adds fields (or models, views,
data) needs the module **upgraded** in the database. Otherwise Odoo serves
code that expects columns the database does not have yet. A new stored field
on a model read on every request (`res.partner`, `res.users`) then stops every
page with `UndefinedColumn: column ... does not exist`. This happened on
staging on 2026-10-07: the code of DF-DataForge/Tectora#55 and #56 was
deployed and Odoo restarted, but the modules were not upgraded.

Rules for every change:

1. **Bump the version** in `__manifest__.py` of every module whose fields,
   models, views or data change. Cloudpepper's auto-upgrade decides from that
   version which installed modules to upgrade.
2. **Name the modules to upgrade** in the pull request description (section
   "Deploy"), with their new version.
3. **After the deploy, check the log** before anyone uses the instance. An
   upgrade shows lines such as `loading tectora_roof/views/...` and
   `module tectora_roof: Running upgrade`. A plain restart only shows
   `Registry loaded in 1.2s`. Without upgrade lines, upgrade by hand
   (Cloudpepper *Addons* → *Update*, or on the server):

   ```bash
   cd /var/odoo/<instance>
   sudo -u odoo venv/bin/python3 src/odoo-bin -c odoo.conf -d <database> \
       -u <module>[,<module>...] --stop-after-init
   ```

   Then restart Odoo from the Cloudpepper dashboard.

Releases and the modules they need upgraded:

| Pull request | Modules to upgrade (new version) |
|---|---|
| DF-DataForge/Tectora#55 | `tectora_roof` (20.0.3.21.0) |
| DF-DataForge/Tectora#56 | `tectora_roof` (20.0.3.22.0), `tectora_portal` (20.0.1.2.0) |
| DF-DataForge/Tectora#58 | none: reverts #55 and #56 back to `tectora_roof` 20.0.3.20.0, `tectora_portal` 20.0.1.1.0 |
| #55 and #56 back, without Contacttype | `tectora_roof` (20.0.3.23.0), `tectora_portal` (20.0.1.2.0) |
| m as Reken-UoM for hercalculatie | `tectora_roof` (20.0.3.24.0) |
| Hercalculatie per m shows L × B × H | `tectora_roof` (20.0.3.25.0) |
| Conversion shown on bill of materials lines | `tectora_sale_bom` (20.0.1.1.0) |
| Taakopvolging per fase and Bestellijst (new modules) | install `tectora_project_tasks` (20.0.1.0.0) and `tectora_project_order_list` (20.0.1.0.0): new modules are not installed by an upgrade, install them from Apps (or `-i tectora_project_tasks,tectora_project_order_list`) |
| Kop- en voetteksten offerte in de documentlay-out (new module) | install `tectora_quote_builder` (20.0.1.0.0); it also installs `sale_pdf_quote_builder` if missing |
| Enter on an order line adds a line under it | `tectora_roof` (20.0.3.44.0) |
| Aanspreektitel op het contact en de voorpagina; kop en voet van de lay-out op de kop- en voetteksten | `tectora_roof` (20.0.3.45.0), `tectora_quote_builder` (20.0.1.1.0) |
| Kop- en voetteksten op ware grootte, werfadres op de voorpagina | `tectora_quote_builder` (20.0.1.2.0) |
| Taaksjablonen en bestellijst importeren uit Excel | `tectora_project_tasks` (20.0.1.1.0), `tectora_project_order_list` (20.0.1.1.0) |
| Kop- en voetteksten: eigen kop per pagina, pagina's verkleinen | `tectora_quote_builder` (20.0.1.3.0) |
| Afmetingen hercalculatie in mm; hercalculatie aanzetten vanuit een component | `tectora_roof` (20.0.3.46.0) |
| Hercalculatie: veiligheidsmarge; stuklijstlijnen in de Reken-UoM | `tectora_roof` (20.0.3.47.0), `tectora_sale_bom` (20.0.1.3.0) |
| Planning per ploeg: grotere planningsblokken | `tectora_roof_planning` (20.0.1.11.0) |
| Planning: filter en groepering op afdeling | `tectora_roof` (20.0.3.49.0) |
| Planning per ploeg: kleur per projecttype, status zichtbaar, korter label | `tectora_roof` (20.0.3.50.0), `tectora_roof_planning` (20.0.1.12.0) |
| Planning per ploeg: kleur weer per project | `tectora_roof` (20.0.3.51.0), `tectora_roof_planning` (20.0.1.13.0) |
| Bestellijst: producten van de leverancier kiezen en bestellen | `tectora_project_order_list` (20.0.1.2.0) |
| Planning per ploeg: projecttype terug op het label | `tectora_roof` (20.0.3.52.0) |
| Contacttype op Contacten (new module) | install `tectora_contact_type` (20.0.1.0.0) by hand from Apps (or `-i tectora_contact_type`): it is not installed by a deploy or an upgrade, so serving the code can never take the instance down on a missing `res_partner` column |
| Planning-app: diensten gekleurd per dakproject | `tectora_roof_planning` (20.0.1.14.0) |
| Geschatte uitvoeringstijd niet meer op de offerte-PDF | `tectora_roof` (20.0.3.53.0) |
| Kop- en voetteksten offerte: eigen band langs de dakrand weggeknipt | `tectora_quote_builder` (20.0.1.4.0), `tectora_report_layout` (20.0.1.5.0) |
| Briefpapier: voetband van de lay-out weer zichtbaar in de PDF | `tectora_report_layout` (20.0.1.6.0) |
| Kop- en voetteksten offerte: weer recht afgeknipt (geen witte strook, geen afgesneden tekst); briefpapier zonder paginanummer | `tectora_quote_builder` (20.0.1.5.0), `tectora_report_layout` (20.0.1.7.0) |
| Offertelijnen: uren afbraak en opbouw samen in één kolom | `tectora_roof` (20.0.3.54.0) |
| Offerte-PDF sneller: lay-outkader hergebruikt, voorpagina in één doorgang | `tectora_quote_builder` (20.0.1.6.0) |
| Offerte-PDF: prijs excl. en incl. btw, ook per sectie | `tectora_roof` (20.0.3.55.0) |
| Planning per ploeg: blokken echt 3× hoger in Odoo 20 | `tectora_roof_planning` (20.0.1.15.0) |
| Projectoverzicht als startpagina van de Project-app | `tectora_roof` (20.0.3.56.0), `tectora_project_tasks` (20.0.1.2.0), `tectora_project_order_list` (20.0.1.3.0) |
| Weersvoorspelling (Open-Meteo) op de werkblokken en in de ploegplanner, dagelijks en met "Weer vernieuwen" | `tectora_roof_planning` (20.0.1.16.0) |
| Fix "Weer vernieuwen" op het formulier van een werkblok | `tectora_roof_planning` (20.0.1.17.0) |
| Planning per ploeg: rijen blijven hoog bij laden en slepen | `tectora_roof_planning` (20.0.1.18.0) |
| Stuklijst op maat: stuks, extra marge per lijn, kostprijs per stuk | `tectora_roof` (20.0.3.57.0), `tectora_sale_bom` (20.0.1.4.0) |
| Stuklijst op maat: geen validatiefout meer via het open-knopje van een component | `tectora_sale_bom` (20.0.1.5.0) |
| Planning per ploeg: week-weergave en scrollen werken weer (geen stijl-observer meer) | `tectora_roof_planning` (20.0.1.19.0) |
| Materiaallijst: één lijn per product (opgeteld over de orderlijnen, stuks afgerond op het totaal) | `tectora_roof` (20.0.3.58.0) |
| Bestellijst: productkeuze uit de materiaallijst, "Ander product toevoegen", reeds besteld apart, leveren vanuit stock | `tectora_project_order_list` (20.0.1.6.0) |
| Aankooporder vanuit een project: leveranciersreferentie = referentie van de werf | `tectora_roof` (20.0.3.59.0), `tectora_project_order_list` (20.0.1.7.0), `tectora_purchase` (20.0.1.4.0) |
| Eén aankooporder per leverancier per project (bestellijst en materiaallijst) | `tectora_project_order_list` (20.0.1.8.0), `tectora_purchase` (20.0.1.5.0) |
| Materiaallijst volgt de bestellijst (status per product); geen dubbele bestelling vanuit de materiaallijst | `tectora_project_order_list` (20.0.1.9.0), `tectora_purchase` (20.0.1.6.0) |
| Planning per resource: medewerkers gegroepeerd per ploeg | `tectora_roof_planning` (20.0.1.20.0) |
| Planning per ploeg: blokken knippen met de schaar | `tectora_roof` (20.0.3.60.0), `tectora_roof_planning` (20.0.1.21.0) |
| Menu: Dakmeting enkel werfgegevens; werforganisatie in Project › Werf | `tectora_roof` (20.0.3.61.0), `tectora_portal` (20.0.1.3.0), `tectora_project_tasks` (20.0.1.3.0), `tectora_project_order_list` (20.0.1.11.0), `tectora_purchase` (20.0.1.7.0) |
| Werfadres als contact = afleveradres van de offerte/order | `tectora_roof` (20.0.3.62.0) |
| Tekening: offerte-opbouw per hoofdstuk naast de tekening, met kleur per offertelijn op de vlakken, zijden en dakobjecten | `tectora_roof` (20.0.3.63.0) |
| Tekening: Dakopbouw (dampscherm, isolatie, dakbedekking) per dakvlak en EPDM-doeken berekenen; categorieën Dampscherm, Isolatie/PIR·Minerale wol·Coverboard, Dakbedekking/EPDM·Bitumen & Resitrix | `tectora_roof` (20.0.3.64.0), `tectora_products` (20.0.2.6.0) |
| Grondstoffen per materiaaltype (Dakbanen, Dampschermen, Isolatie, Lijmen, Tapes, Dakranden, Zinkwerk, Afvoerleidingen, Bevestiging, …) i.p.v. gespiegelde offertehoofdstukken; lege gespiegelde hoofdstukken opgeruimd | `tectora_products` (20.0.2.7.0) |
| Fix Internal Server Error: standaard dakopbouw als systeemparameter i.p.v. kolommen op het bedrijf; herindeling van producten laat een upgrade niet meer mislukken | `tectora_roof` (20.0.3.65.0), `tectora_products` (20.0.2.7.1) |
| Fix upgrade: veld EPDM-doek "Dakvlak" stond per vergissing ook in de lijst Daksecties | `tectora_roof` (20.0.3.66.0) |
| Fix Dakopbouw: systeemparameters lezen met get_str (Odoo 20) | `tectora_roof` (20.0.3.67.0) |
| Fix Dakopbouw: keuze dampscherm (parseInt in template) | `tectora_roof` (20.0.3.68.0) |
| Naad splitst het dakvlak niet meer: één sectie, de naden delen ze in EPDM-doeken (label op de tekening, berekening per doek); "Samenvoegen tot één sectie" voor vroeger gesplitste vlakken | `tectora_roof` (20.0.3.69.0) |
| Naad tekenen: klik zijde → andere zijde maakt de naad af (klikken snappen op de omtrek) | `tectora_roof` (20.0.3.70.0) |
| EPDM-doeken: berekening per doek zichtbaar (vlak + per zijde opstand, dakrand, marge of naadoverlap, afronding, snijverlies) | `tectora_roof` (20.0.3.71.0) |
| Tekening: Randafwerking per zijde (dakrand met binnen-/buitenhoeken, of aansluiting); categorieën 02. Dakranden/Dakrandprofielen·Kralen·Hoeken & eindstukken en 04/Aansluitingen | `tectora_roof` (20.0.3.72.0), `tectora_products` (20.0.2.8.0) |
| Offerte in vaste segmenten (algemene werken, veiligheid, per dak afbouw- en opbouwwerken, andere hoofdstukken, algemene nota's) op de offerte, in de nieuwe tab Offerte van het dakproject en naast de tekening; tabs Algemene werken/Veiligheid/Afbraak/Opbouw/Overige vervangen | `tectora_roof` (20.0.3.73.0) |
| Randafwerking: breedte dakrand en opstand op de gekozen zijden zetten | `tectora_roof` (20.0.3.74.0) |
| Tekening: geen kleuren per offertelijn meer; enkel de geselecteerde zijde/vlak en de offertelijnen eraan gemarkeerd | `tectora_roof` (20.0.3.75.0) |
| Tekening: tab Afbouw bij oppervlak en zijde (afbraakwerken aanvinken); leeg vakje "vlak" in de EPDM-berekening hersteld | `tectora_roof` (20.0.3.76.0) |
| Fix planning per ploeg: klik op de schaar knipt het blok (ging het blok openen) | `tectora_roof_planning` (20.0.1.22.0) |
| "Splits per dag" verwijderd (knippen met de schaar blijft) | `tectora_roof` (20.0.3.77.0), `tectora_roof_planning` (20.0.1.23.0) |
| Tekening: naad kan aansluiten op een andere naad (T-aansluiting), deelt enkel het doek aan haar kant | `tectora_roof` (20.0.3.78.0) |
| Tekening: naden en dakobjecten bewegen mee met hun dakvlak (verplaatsen, hoek slepen, zijdelengte) | `tectora_roof` (20.0.3.79.0) |
| Tekening: breedte dakrand en opstand van de zijden in cm (zijpaneel en Randafwerking) | `tectora_roof` (20.0.3.80.0) |
| Producten: categorieboom links naast kanban en lijst | `tectora_products` (20.0.2.9.0) |
| EPDM-doeken: vaste regel — langs een rand opstand + breedte + 10 cm, langs een naad 15 cm overlap (instelbaar) | `tectora_roof` (20.0.3.81.0) |
| Fix naad op naad: aansluiting een fractie naast de naad gaf geen apart doek | `tectora_roof` (20.0.3.82.0) |
| Dampscherm: binnenoppervlakte − dakobjecten + (opstanden + omtrek objecten) × (isolatiedikte + 5 cm) | `tectora_roof` (20.0.3.83.0) |
| Isolatie: binnenoppervlakte − dakobjecten | `tectora_roof` (20.0.3.84.0) |
| Tekening: 3D-weergave van het dak (draagvloer, dampscherm, isolatie, EPDM, dakrand met opstand, kimfixatie, objecten, naden) | `tectora_roof` (20.0.3.85.0) |
| 3D-weergave: EPDM-doeken als aparte banen met hun berekende afmeting | `tectora_roof` (20.0.3.86.0) |
| 3D-weergave: dakobjecten op hun ware hoogte (koepel met opstand en koepel), met label; knop Ware verhoudingen | `tectora_roof` (20.0.3.87.0) |
| 3D-weergave: lagen apart tonen of verbergen (EPDM, isolatie, dampscherm, kimfixatie, dakrand, draagvloer, objecten) | `tectora_roof` (20.0.3.88.0) |
| 3D-weergave: isolatie in zilver (PIR met alu-folie), plaatnaden 1200×600 zichtbaar zonder EPDM | `tectora_roof` (20.0.3.89.0) |
| Calculators dakobjecten: schoorsteen (bekleding, m² uit omtrek × hoogte) en Skylux-koepel (catalogus met kenmerken/dynamische varianten, prijstabel Skylux-prijzen); kimfixatie in de Dakopbouw (alle randen + rond schoorstenen en koepels) | `tectora_roof` (20.0.3.90.0) |
| Planning vanuit het projectdashboard: volledige ploegenplanner; knop Beschikbare momenten (vrije werkdagen per ploeg, nodig aantal dagen, inplannen als concept) | `tectora_roof_planning` (20.0.1.24.0) |
| Fix offerte per dak: producten van de tekening per dak in Afbouwwerken/Opbouwwerken thv <DAK> | `tectora_roof` (20.0.3.91.0) |
| Zet offerte vast: de dakmeting overschrijft de lijnen van de offerte niet meer (knop op offerte en dakproject) | `tectora_roof` (20.0.3.92.0) |
| Planner: klik op vrije cel plant het project (vanuit het project) meteen in; ploegen met "Altijd weergeven op planner" staan altijd op de planner | `tectora_roof` (20.0.3.93.0), `tectora_roof_planning` (20.0.1.25.0) |
| Werkblok: van–tot-kalender; een gekozen dag loopt 8:00–17:00 (ook bij inplannen vanuit beschikbare momenten) | `tectora_roof` (20.0.3.94.0), `tectora_roof_planning` (20.0.1.26.0) |
| Uren loggen per ploeg: door ploegleider en/of individueel, via start – stop en/of rechtstreeks ingeven (combineerbaar); per medewerker de zichtbare portaalsegmenten | `tectora_roof` (20.0.3.95.0), `tectora_portal` (20.0.1.4.0) |
| Projectplanning in de Project-app (Project → Planning: per ploeg, per medewerker, per project), zonder de Planning-app; werkblok rechtstreeks op een project; geplande uren, dubbel ingepland; Ploegen onder Project → Configuratie | `tectora_roof` (20.0.3.96.0), `tectora_roof_planning` (20.0.2.0.0) |
| Portaal op de planner: geregistreerde uren en uitvoeringsverslagen per werkblok | `tectora_portal` (20.0.1.5.0) |
| Fix Beschikbare momenten: "Inplannen" plant de gekozen periode in (gaf een serverfout) | `tectora_roof_planning` (20.0.2.0.1) |
| Productkiezer: extra vrije producten (met eigen hoeveelheid) op elk rekentabblad (Dakopbouw, Randafwerking, Afbouw, Schoorsteen, Koepel); naam van sectie of dakobject vrij in te typen in het zijpaneel | `tectora_roof` (20.0.3.97.0) |
| Tekening: dakdoorvoer als dakobject (cirkel of rechthoek), ook in de 3D-weergave en op de afdruk | `tectora_roof` (20.0.3.98.0) |
| Dakmeting: Skylux-prijzen onder het menu Instellingen (naast Algemene instellingen) | `tectora_roof` (20.0.3.99.0) |
| Tekening → offerte: zijde opdelen in stukken; meerdere aansluitingen per zijde (dorpel, onderkapping, gevelbekleding, deksteen); dakbedekking inclusief opstanden; tabblad Terrasvloer (tegeldragers per m², tegels, snijafval) met eigen hoofdstuk "Aanleg terrasvloer"; hoeveelheid × factor of vast aantal; voorwaardelijke posten (worst case, hoeveelheid 0); tapbuis als dakobject met eigen tabblad; pdf-plan als achtergrond met schaal | `tectora_roof` (20.0.3.100.0) |
| Fix productkiezer: tabbladen Terrasvloer/Tapbuis en Extra producten gaven een fout bij het tonen van hoeveelheden | `tectora_roof` (20.0.3.101.0) |
| Tekenen: hoek van de zijde die getekend wordt (klikt vast op 45° en 90°, Alt: vrij); lengte van de zijde intypen en Enter tekent ze | `tectora_roof` (20.0.3.102.0) |
| Tekening: Ctrl+Z maakt de laatste wijziging ongedaan (Ctrl+Y opnieuw), ook de laatste hoek van een polygoon in opbouw; knoppen in de werkbalk | `tectora_roof` (20.0.3.103.0) |
| Tekening en productkiezer: getalvelden aanvaarden zowel punt als komma (numeriek klavier) | `tectora_roof` (20.0.3.104.0) |
| Tekening: het tekenvlak en het raster lopen door onder alles wat getekend of in beeld is; de pasweergave en de afbeelding op de meetstaat tonen ook wat buiten het plan getekend is | `tectora_roof` (20.0.3.105.0) |
| Tekening: een nieuwe tekening start met het nulpunt 1 m binnen de linkerbovenhoek (kruisje, eerste hoek klikt erop vast); een tekening zonder plan wordt passend op haar vormen getoond | `tectora_roof` (20.0.3.106.0) |
| Tekening: opdeling van een zijde verwijderen (twee delen in elkaars verlengde weer samenvoegen; de producten volgen) | `tectora_roof` (20.0.3.107.0) |
| Fix Ctrl-selectie: het item dat eerst gewoon aangeklikt was, hoort bij de selectie | `tectora_roof` (20.0.3.108.0) |
| Fixes na een volledige test op Odoo 20 (62 tests dakmeting, 21 portaal): dakopbouw vervangen gaf "Record does not exist"; dakproject openen zonder Voorraad; wijzigingen aan de tekening tijdens het opslaan gingen verloren; rechtsklikmenu viel onderaan buiten beeld; dubbelklik op een klein dakobject opende de producten niet; hoeveelheid op een vlak volgt altijd de eigen meetregel; extra producten zoeken in alle verkoopbare producten; voorwaardelijke posten tellen niet mee in het geschat totaal; tapbuis zonder tabblad Afbouw | `tectora_roof` (20.0.3.109.0) |
| Offerte-opbouw: aantal aanvaardt punt en komma; label op offerte en factuur wordt als laatste aangepast, zodat de Wagenpark-app (account_fleet) naast Dakmeting kan installeren | `tectora_roof` (20.0.3.110.0) |
| Nieuwe app Ploegen: leden als contacten, ploegbaas als contact, voertuigen uit het wagenpark per ploeg; werknemers volgen via hun werkcontact | `tectora_teams` (20.0.1.0.0) |
| Planning en urenregistratie lopen via contacten in plaats van werknemers: ploegleden en ploegbaas zijn contacten (in de kern); werkblokken plannen contacten in (Per persoon, dubbel ingepland en geplande uren per contact); het portaal kent het contact (portaaltoegang, planningshorizon en segmenten op het contact, ook zonder werknemersfiche); urenregistraties en uitvoeringsverslagen op contact; urenstaatlijnen enkel voor wie ook werknemer is, de overige uren blijven op de registratie (Geregistreerde uren). Migratie: bestaande ploegen, werkblokken, registraties, verslagen en portaalinstellingen gaan mee via het werkcontact van de werknemer | `tectora_roof` (20.0.3.111.0), `tectora_roof_planning` (20.0.2.1.0), `tectora_portal` (20.0.2.0.0), `tectora_teams` (20.0.1.1.0) |
| Uurkost op het contact (tab Werven & portaal): de uren die een contact zonder werknemersfiche op het portaal registreert, worden aan die uurkost als kostenlijn op de analytische rekening van het project geboekt en tellen mee in Uren en Loonkost van het projectdashboard; annuleren van de registratie verwijdert ze | `tectora_portal` (20.0.2.1.0) |
| Kennisplatform: go-live-plan, operationele workflow en handleidingen met schermafbeeldingen en schermopnames, als artikels in de standaard-app Kennis (`knowledge`, Enterprise) | `tectora_knowledge` (20.0.2.0.0) — met de hand installeren; waar 20.0.1.0.0 al stond: upgraden (de app Kennis wordt mee geïnstalleerd, de eigen schermen verdwijnen) |
| Kennisplatform: nieuw artikel "De bestellijst instellen" (Materiaal en inkoop) | `tectora_knowledge` (20.0.2.1.0) |
| Fix stuklijstoverzicht en "Prijs berekenen uit stuklijst": kost van een component met hercalculatie = benodigde stuks × stukprijs (1 m van een profiel van 3 m = 1/3 stuk), niet 1 m = 1000 stuks; de knop werkt nu ook op werkposten (diensten) | `tectora_sale_bom` (20.0.1.6.0) |
| Kennisplatform: nieuw artikel "Hercalculatie: van meter en m² naar stuks, stap voor stap" (Dakmeting en calculatie) | `tectora_knowledge` (20.0.2.2.0) |
| Materiaallijst: vanuit de lijst zelf extra materiaal toevoegen (Nieuw of "Regel toevoegen"); een extra lijn krijgt het vinkje **Extra** en blijft staan wanneer de lijst opnieuw uit de order wordt opgebouwd | `tectora_roof` (20.0.3.112.0) |
| Fix dropship-order: "Extra materiaal af te halen aan het magazijn" noemt niet langer de producten van de dropship-order zelf; een materiaallijn volgt de route van haar inkooporder (ook wanneer de wizard de route overschreef). Bestaande open dropship-orders worden bij de upgrade rechtgezet | `tectora_purchase` (20.0.1.8.0) |
| Kennisplatform: "Materiaal: bestellen en leveren" aangevuld met extra materiaal toevoegen | `tectora_knowledge` (20.0.2.3.0) |
| Bestellijst zonder instellen: het blok **Bestellijst** op het projectdashboard toont, zolang er geen vaste onderdelen zijn, de materiaallijst uit de stuklijsten per leverancier (tabblad Inkoop van het product) met de status van de lijnen; **Openen** opent de materiaallijst per leverancier | `tectora_project_order_list` (20.0.1.12.0) |
| Materiaallijst: kolom **Status** naast de hoeveelheid, kolom **Voorraad** naast de vrije voorraad, groeperen per **Productcategorie**; lijnen heten naar hun product i.p.v. "tectora.roof.material,24" | `tectora_roof` (20.0.3.112.0), `tectora_purchase` (20.0.1.8.0) |
| Tekening → offerte: de spouwplaat (Solid John, multiplex — categorie Hout & plaatmateriaal, in m²) wordt geteld als lopende meter × (breedte dakrand + hoogte opstand) van de zijde, en volgt de tekening. Bestaande spouwplaatlijnen worden bij de upgrade herrekend; de offerte volgt bij de eerstvolgende wijziging van de tekening | `tectora_roof` (20.0.3.114.0) |
| Productkiezer: wat al aan een zijde (of vlak, hoek, naad) toegewezen is, staat bij het heropenen opnieuw aangeduid — de dakrand of aansluitingen op Randafwerking, de producten aangevinkt op Alle producten; een vinkje weghalen en toepassen verwijdert het product van het item | `tectora_roof` (20.0.3.114.0) |
| EPDM-doeken: elke kant van het doek volgt de grootste ontwikkeling van de zijden die naar die kant gericht zijn (een dwarse zijde telt niet mee, een terugliggende zijde enkel voor wat buiten de rechthoek komt); snijverlies = doek − vlak − opstanden en dakrand − naadoverlap; uitleg van de berekening en van het snijverlies in het tabblad Dakopbouw. Bestaande doeken veranderen pas na opnieuw berekenen | `tectora_roof` (20.0.3.114.0) |
| Tekening: de kimfixatie wordt aangeduid waar ze komt — langs de binnenzijde van de dakranden (voet van opstanden en muren) en rond schoorstenen en koepels — in plaats van op de buitenrand | `tectora_roof` (20.0.3.114.0) |
| Algemene nota's in blokken: centraal beheerd onder Verkoop → Configuratie → Algemene nota's (titel, tekst, volgorde, Standaard); op de Offerte-tab van het dakproject per blok te kiezen, daar aan te passen, te verplaatsen en te verwijderen, en aan te vullen met een eigen blok. De instelling "Standaard algemene nota's" verdwijnt: haar tekst wordt bij de upgrade een centraal blok met Standaard aan, de tekst van elk bestaand dakproject één eigen blok | `tectora_roof` (20.0.3.115.0) |
| Offerte: een product dat bijkomt nadat een **Btw-tarief voor alle regels** gekozen is (tab Overige informatie), krijgt dat tarief vanzelf; bestaande regels wijzigen nog altijd enkel via "Toepassen op alle regels" | `tectora_roof` (20.0.3.115.0) |
| Stuklijsten: elk component dat per stuk geteld wordt (eenheid Stuks of ervan afgeleid), wordt naar boven afgerond op hele stuks, ook zonder hercalculatie — op de materiaallijst op het totaal per product, in de stuklijst van een orderregel per lijn. Maten (m, m², kg, l) blijven ongewijzigd. Bestaande materiaallijsten veranderen pas wanneer ze opnieuw opgebouwd worden | `tectora_roof` (20.0.3.115.0), `tectora_sale_bom` (20.0.1.7.0) |
| Offerte-pdf: met "Dakplan toevoegen" komt enkel de tekening van elk dak achter de offerte (titel Dakplan), zonder de meettabel, de beschrijvingen, de totalen en het geschat totaal. Het afzonderlijke Meetblad dakmeting blijft volledig | `tectora_roof` (20.0.3.115.0) |
| CRM: de verwachte omzet van een lead is automatisch het gemiddelde (excl. btw) van de niet-geannuleerde offertes en orders onder die lead; zonder offerte blijft de ingevulde waarde staan. Bestaande leads met offertes worden bij de upgrade herrekend | `tectora_roof` (20.0.3.115.0) |
| Offerte: het veld **Btw-tarief voor alle regels** (met "Toepassen op alle regels") staat bovenaan het formulier, bij de ordergegevens, in plaats van op de tab Overige informatie | `tectora_roof` (20.0.3.115.0) |
| Portaal: nieuwe tab **Uitvoeringsplan** op de werf — de werken van de offerte (leveren en plaatsen) per hoofdstuk met hun aantallen en eenheid, zonder prijzen en zonder de algemene nota's — en als pdf te downloaden; per contact aan of uit te zetten (Werven & portaal). De pdf staat ook onder Afdrukken op het dakproject | `tectora_portal` (20.0.2.2.0) |
| Portaal: het uitvoeringsplan toont ook de foto's van de werf (Bovenaanzicht, Gevelaanzicht, Transportvoorbeeld van de tab Werf), in de tab en in de pdf | `tectora_portal` (20.0.2.2.0) |
| Bestellijst per product: producten selecteren en **Leveren vanuit magazijn** (knop en Acties) zet ze per dakproject op een uitgaande levering naar de werf (bevestigd, voorraad gereserveerd); ze worden niet meer besteld. Nieuwe kolommen Aanlevering, Ontvangen, Op levering naar werf, Geleverd op werf, Leveringen en Stap | `tectora_project_order_list` (20.0.1.15.0) |
| Inkooporders dragen **Levering**: *Rechtstreeks op de werf* (dropship) of *Levering aan magazijn*, met aparte menu's onder Project › Werf › Bestellijst en filters in Inkoop. Een magazijnorder krijgt na ontvangst de knop **Leveren naar de werf**: het ontvangen materiaal van een project gaat op een uitgaande levering (deelontvangst: enkel het ontvangen deel) | `tectora_project_order_list` (20.0.1.15.0) |
| Nieuw **Logistiek overzicht** (Project › Werf › Bestellijst): per project en aanlevering elk product met zijn stap, plus het menu **Leveringen naar de werf**. De module hangt nu af van `tectora_roof_stock` | `tectora_project_order_list` (20.0.1.15.0) |
| Een backorder van een materiaallevering blijft aan het dakproject hangen | `tectora_roof_stock` (20.0.1.0.1) |
| Magazijnorder: **Leveren naar de werf** staat al op de bevestigde order, niet pas na ontvangst: de uitgaande levering wacht dan op voorraad en reserveert na de ontvangst. Het filter heet nu *Nog naar de werf klaar te zetten* | `tectora_project_order_list` (20.0.1.15.0) |
| Bestellijst per product: knop **Product toevoegen** (altijd zichtbaar) opent een venster om producten met hun hoeveelheid toe te voegen; ze komen als extra lijnen op de materiaallijst van het project en staan meteen op de bestellijst | `tectora_project_order_list` (20.0.1.15.0) |
| Portaal: blok **Mijn werkdag** (Mijn werven en elke werf) met logs per persoon — start werkdag, vertrek naar werf, aankomst werf, start/stop pauze, vertrek werf, vertrek naar en aankomst magazijn, einde werkdag — elk met tijdstip en gps-locatie; alleen de logische knoppen worden getoond. Backoffice: Project › Werf › Werkdagen en Werkdag-logs, met rijtijd, tijd op de werf en pauze. Per contact aan of uit (Werkdag-logs); een vergeten dag sluit na 16 uur automatisch | `tectora_portal` (20.0.2.3.0) |
| Portaal op de gsm: Mijn werven als kaarten, tabs op één schuivende rij die bovenaan blijft staan, grotere knoppen en invoervelden, schermvullende vensters voor uren ingeven en stoppen | `tectora_portal` (20.0.2.3.0) |
