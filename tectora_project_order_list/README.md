# Bestellijst (`tectora_project_order_list`)

The order list of the Congristruct project dashboard (`df_congristruct_pm`),
starting from an **empty list of standard parts**: every company configures
its own parts.

## Configuration

*Project › Configuratie › Bestellijst-onderdelen*: per part the order (longest lead time on top), the action
**Bestellen** (always order for the project) or **Stock eerst** (check the
stock, order only the shortage), the suggested suppliers (the first one is
chosen by default) and a note on them.

A task template can be marked **Bestellijst afgevinkt (automatisch)**: that
task is ticked off as soon as the whole order list is, opens again when a line
is reopened, and links to the order list on the task page.

## Importeren uit Excel

*Project › Configuratie › Bestellijst importeren*: download de
**standaardlijst** (`Bestellijst.xlsx`), vul ze aan en laad ze terug op.

- Tabblad **Bestellijst**, één regel per onderdeel: *Volgorde* (leeg = de
  volgorde van de regels), *Onderdeel* (verplicht), *Actie* (Bestellen of
  Stock eerst; leeg = Bestellen), *Leveranciers* (namen van contacten,
  gescheiden door `;`; de eerste is de standaardleverancier), *Toelichting
  leveranciers*.
- Een leverancier die niet als contact bestaat, wordt overgeslagen en in het
  verslag vermeld, of aangemaakt met *Ontbrekende leveranciers aanmaken*.
- *Toevoegen en bijwerken* / *Vervangen* en de foutmeldingen per rij: zoals bij
  de taaksjablonen.
- Bestaande bestellijsten van projecten veranderen niet.

## On the project

- A **new project** gets an order list with one line per part. Existing
  projects create theirs with **Bestellijst aanmaken** on the dashboard.
- **Dashboard**: the block *Bestellijst* is per vendor by default: the
  material list from the bills of materials, grouped by each product's first
  supplier (Purchase tab): every product once, whatever its lines, with its
  total quantity and current purchase status (the step still behind), with *Openen* on the same list as a page (one row per product,
  `tectora.order.product.overview`, a view on the material lines) and *Onderdelen* on the
  order list page. While the project has no material yet, it shows the
  progress and the next parts to order (tick them off in place).
- **Order list page**: per line tick off, supplier, order date, expected
  delivery date, status and **Bestellen**, which creates a request for
  quotation for the line's products, charged to the project (*Stock eerst*:
  only the shortage). Filter *Enkel open*, *Lijstweergave* for the editable list.
- **Producten** on a line opens, under it, the products its supplier delivers
  (the supplier on the products' *Inkoop* tab; without a chosen supplier, the
  suggested ones) that are on the project's material list, with the quantity
  the list needs, and the products already on the line. **Ander product
  toevoegen** under the list searches any purchasable product (the
  supplier's first) and adds it, ticked, for what the material list does not
  cover. Every product shows its free stock.
- Once ordered, products are set apart under **Reeds in bestelling bij
  <leverancier>**, per purchase order with its status; what is not ordered
  stays on top and can go to another supplier (a cancelled order puts its
  products back).
- **Leveren vanuit stock** puts the selected products on the project's open
  outgoing delivery of the order list (a new one when there is none, to the
  site), confirmed so the warehouse stock is reserved; they show under
  **Leveren vanuit magazijn** with their reservation. With the roof project's
  transfers installed the delivery is on the roof project, so its material
  transfers do not ship them again. Tick them, set the
  quantity, and **Bestellen** puts exactly those on the request for quotation
  (they are added to the line's products too).
- The **material list** follows the order list, per product (column
  *Bestellijst*): not on it, to order, request for quotation, ordered,
  received, or from the warehouse (waiting, reserved, delivered), with the
  purchase order and vendor or the delivery, and "deels: x van y" when only
  part of what is needed is covered. It is computed live, so always up to
  date; ordering from the material list (tectora_purchase) skips what the
  order list covers already.
- The line's status follows its purchase orders: te bestellen, uit stock,
  prijsaanvraag, besteld, ontvangen, afgevinkt; a line whose expected delivery
  date has passed shows *te laat*.
- *Project › Werf › Bestellijst* lists the open lines of all projects, per project
  or per supplier.

## Logistiek: hoe het materiaal op de werf komt

Elk product van de materiaallijst komt op één van drie manieren op de werf.
De kolom **Aanlevering** van de bestellijst per product toont welke.

| Aanlevering | Hoe | Wat het magazijn doet |
|---|---|---|
| **Besteld — rechtstreeks op de werf** | Inkooporder met de dropship-operatie: de leverancier levert op de werf. | Niets: de order komt niet in het magazijn. |
| **Besteld — via het magazijn** | Inkooporder met een ontvangst in het magazijn. | Ontvangen, daarna **Leveren naar de werf** op de inkooporder. |
| **Uit het magazijn (voorraad)** | Niet besteld: het ligt in het magazijn. | **Leveren vanuit magazijn** op de bestellijst zet het op een uitgaande levering. |

### Product toevoegen

**Product toevoegen** boven de bestellijst per product (altijd zichtbaar):
een venster met een lijstje *product – hoeveelheid – notitie*; per product
staan de eenheid, de eerste leverancier en de vrije voorraad erbij. De
producten komen als **extra lijnen** op de materiaallijst van het project
(ze blijven staan als de lijst opnieuw uit de order opgebouwd wordt) en
staan meteen op de bestellijst: te bestellen of te leveren vanuit het
magazijn. Vanuit een project ligt het dakproject vast; in het logistiek
overzicht kies je het.

### Leveren vanuit magazijn (selecteren en actie)

Op de bestellijst per product (dashboard › Bestellijst › *Openen*, of
*Project › Werf › Bestellijst › Logistiek overzicht*): producten aanvinken en
**Leveren vanuit magazijn** (knop boven de lijst, ook onder *Acties*).

- Per dakproject komen de producten op de open uitgaande levering naar de
  werf (een nieuwe als er geen is), één regel per product voor wat de
  materiaallijst nodig heeft. De levering is bevestigd en reserveert de
  voorraad; is er te weinig, dan wacht ze op voorraad.
- De materiaallijnen staan daarna op *Uit voorraad* en worden niet meer
  besteld (ook de logistieke route volgt).
- Wat al besteld is of al op een levering staat, wordt overgeslagen. Enkel
  producten met voorraadbeheer kunnen uit het magazijn komen.
- Een geannuleerde levering zet de producten terug.

### Inkooporders: rechtstreeks op de werf apart

Elke inkooporder draagt **Levering**: *Rechtstreeks op de werf* (dropship) of
*Levering aan magazijn*, afgeleid uit de operatie van de order, hoe ze ook
gemaakt is (materiaallijst of bestellijst). De twee staan apart onder
*Project › Werf › Bestellijst*: **Inkooporders: rechtstreeks op de werf** en
**Inkooporders: via het magazijn**; in Inkoop zijn het filters en een
groepering.

### Ontvangen en doorleveren

Een order met levering aan het magazijn wordt gewoon ontvangen. Zodra ze
bevestigd is, staat **Leveren naar de werf** op de order (filter *Nog naar
de werf klaar te zetten*):

- wat voor een project besteld is en nog niet op een uitgaande levering
  staat, gaat per dakproject op de open levering naar de werf, vanuit het
  magazijn dat het ontvangt;
- de levering kan dus al **bij het bestellen** klaargezet worden: ze wacht
  dan op voorraad en reserveert zodra de ontvangst gevalideerd is;
- een tweede klik neemt enkel wat sindsdien op de order bijkwam;
- lijnen zonder project blijven in het magazijn;
- de knop **Naar de werf** op de order opent de leveringen.

### Overzicht

*Project › Werf › Bestellijst › Logistiek overzicht*: per project en per
aanlevering elk product, met nodig, ontvangen, op levering naar de werf,
geleverd op de werf, de inkooporders, de leveringen en de **stap**:

| Stap | Betekenis |
|---|---|
| Te bestellen of uit magazijn | nog niets beslist |
| Prijsaanvraag | op een offerteaanvraag |
| Besteld — wacht op leverancier | bevestigd, nog niet ontvangen |
| In magazijn — nog naar de werf | ontvangen, nog niet (volledig) op een levering |
| Uit magazijn — nog klaar te zetten | route *Uit voorraad*, nog geen levering |
| Levering naar de werf klaargezet | staat op een uitgaande levering |
| Geleverd op de werf | door het magazijn of rechtstreeks door de leverancier |

Filters: per aanlevering, *Actie magazijn: klaarzetten of doorleveren* en
*Nog niet op de werf*. **Leveringen naar de werf** in hetzelfde menu toont
alle uitgaande leveringen naar een werf.
