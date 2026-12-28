---
id: article_material_purchase
title: Materiaal: bestellen en leveren
category: category_material
audience: audience_purchase, audience_pm
summary: Van materiaallijst naar inkooporders en leveringen, met de drie logistieke routes.
video: video/materiaal.mp4
video_state: recording
duration: 0:44
script: docs/video_scripts/dakmeting/09_materiaal_en_inkoop.md
---

## De materiaallijst

Na de bevestiging van de order staat op het dakproject (tab
**Materiaallijst**) wat de werf nodig heeft, berekend uit de stuklijsten.

![De materiaallijst van een dakproject](../static/img/materiaal_lijst.png)

**Extra materiaal toevoegen.** Heeft de werf iets nodig dat niet uit de
stuklijsten komt? Klik in de lijst op **Nieuw** (of op **Regel toevoegen**
onder een groep), kies het product en vul het aantal in. Eenheid, kostprijs,
leverancier en route volgen het product. Zo'n lijn krijgt het vinkje
**Extra** en blijft staan wanneer de lijst opnieuw uit de order wordt
opgebouwd; je bestelt ze samen met de rest.

Per lijn: het materiaal, de benodigde hoeveelheid, de **leverancier** (de
goedkoopste uit de inkoopprijslijst), de **logistieke route**, de vrije
voorraad en de inkoopstatus. Leverancier en route zijn per lijn te wijzigen.

## De drie routes

| Route | Wat gebeurt er |
|---|---|
| **Dropship — levering op de werf** | de leverancier levert rechtstreeks op het werfadres |
| **Levering aan magazijn** | de bestelling komt binnen in het magazijn (standaard) |
| **Uit voorraad — niet bestellen** | het ligt er al; er wordt niets besteld |

![De logistieke routes](../static/img/logistieke_routes.png)

## Inkoop organiseren: het bestelbord

Klik op het dakproject **Inkoop organiseren** (of **Dakmeting ›
Materiaalbehoefte** voor alle werven samen).

![Het bestelbord met één kolom per route](../static/img/materiaal_bestelbord.png)

* Elke kaart: leverancier, product, hoeveelheid, het dakproject en de geplande
  start van de werf.
* De **badge** toont de vrije voorraad en het tekort: groen = volledig op
  voorraad, oranje = deels, rood = niet.
* **Sleep een kaart** naar een andere kolom om de route te kiezen.

![Een kaart versleept naar Dropship](../static/img/materiaal_bestelbord_gesleept.png)

## Waar komt een materiaal vandaan?

In de materiaallijst staat achteraan elke lijn een klein **i**-icoon. Het
opent een venster met de herkomst: per orderlijn van de verkooporder en per
stuklijst hoeveel die bijdraagt aan de lijn, met het totaal. Bij een lijn die
met de hand is toegevoegd (*Extra*) staat dat er.

De bestellijst op het projectdashboard toont elk product één keer; **Openen**
geeft dezelfde lijst, per leverancier, en het lijst-icoon achteraan opent de
materiaallijnen van dat product. Wil je bepaalde producten bij een andere
leverancier bestellen, vink ze dan aan en kies **Acties › Bij andere
leverancier bestellen**: je kiest de leverancier, de inkooporder gaat naar
hem en de producten staan daarna onder die leverancier.

## Inkooporders aanmaken

1. Klik **Inkooporders aanmaken** (alles op het bord, of alleen de
   geselecteerde kaarten).
2. Het venster toont per route en leverancier wat besteld wordt en voor welk
   bedrag. Vul eventueel de **gewenste leverdatum** in.

   ![De samenvatting vóór het aanmaken van de inkooporders](../static/img/materiaal_inkoop_wizard.png)

3. **Inkooporders aanmaken**: één order per leverancier. Dropship-orders
   krijgen het werfadres; magazijnorders groeperen de lijnen per dakproject.

   ![De aangemaakte inkooporders](../static/img/materiaal_inkooporders.png)

4. Kijk elke order na en **bevestig**. De leverancier krijgt de bestelling per
   mail.

   ![Een inkooporder](../static/img/materiaal_inkooporder.png)

## Ontvangen en leveren

* **Ontvangst**: boek elke levering in het magazijn (Voorraad › Ontvangsten).
  Een deellevering boek je voor wat er is; de rest blijft openstaan.
* **Levering klaarzetten** (knop op het dakproject): zet klaar wat uit het
  magazijn naar de werf gaat, één regel per materiaal, gepland op de start
  van de werf. Klik je later opnieuw (meerwerk), dan wordt **alleen het
  verschil** klaargezet.
* De ploeg ziet op het portaal de **logistieke lijsten**: wat af te halen in
  het magazijn, wat er nog binnenkomt, wat op de werf geleverd wordt.

## De bestellijst

Voor wat niet uit een stuklijst komt (stelling, container, maatwerk) heeft
elk project een **bestellijst** op het dashboard.

![De bestellijst van een project](../static/img/project_bestellijst.png)

* *Bestellen*: altijd bestellen voor het project. *Stock eerst*: eerst de
  voorraad nakijken en alleen het tekort bestellen.
* Per onderdeel: leverancier, besteldatum, verwachte levering, status.
* **Bestellen** maakt de offerteaanvraag; **Producten** toont wat die
  leverancier levert.
* De onderdelen stel je in onder **Project › Configuratie ›
  Bestellijst-onderdelen**, van lange naar korte levertijd.
  Zie *De bestellijst instellen*.

## Wekelijks

Elke dinsdag: bestelbord voor alle werven, gefilterd op de werven die binnen
2 – 3 weken starten. Geen rode kaarten meer binnen 10 werkdagen vóór de start.
