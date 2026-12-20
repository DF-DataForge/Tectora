---
id: article_recalculation
title: Hercalculatie: van meter en m² naar stuks, stap voor stap
category: category_roof
audience: audience_calc, audience_purchase, audience_keyuser
summary: Hoe een product dat je per stuk koopt maar per m of m² verwerkt wordt ingesteld, en hoe stuklijst, kostprijs en materiaallijst ermee rekenen, aan de hand van de Iconik-kralen.
---

Een profiel koop je per stuk van 3 m, een isolatieplaat per plaat van
1,2 × 0,6 m. Op het dak reken je in lopende meter en vierkante meter. De
**hercalculatie** legt die twee aan elkaar: de stuklijst telt in m, m² of m³,
en het platform rekent dat om naar stuks, voor de kostprijs en voor de
bestelling.

Dit artikel volgt één voorbeeld van begin tot eind: de werkpost **[S00091]
Leveren en plaatsen van de 2-delige aluminium kralen Iconik in RAL naar
keuze**, verkocht per meter.

## De stuklijst van het voorbeeld

Per verkochte meter kraal is nodig:

| Component | Hoeveelheid | Gekocht als | Kostprijs per stuk |
|---|---|---|---|
| [P01207] Iconik basisprofiel 3m | 1 m | stuk van 3 m | 46,13 € |
| [P00479] Iconik sierlijst 3m | 1 m | stuk van 3 m | 138,39 € |
| [P00534] Iconik sierlijst voegclips | 0,34 stuk | stuk | 8,26 € |
| [P00988] Parco schroef 4,5x45 | 4 stuks | stuk | 0,02 € |
| [P01077] Soudal Silirub EPDM 310 ml | 0,05 stuk | stuk | 8,40 € |

De eerste twee hebben een hercalculatie: de stuklijst vraagt meters, de
leverancier levert stukken van 3 m.

## Stap 1 — Het product instellen

Open het component (**Producten**, zoek op de code) en vul op het tabblad
**Algemene informatie** in:

1. **Eenheid: Stuk(s).** Het product wordt per stuk gekocht en gestockeerd.
2. **Kostprijs en verkoopprijs per stuk**, niet per meter. Het basisprofiel
   kost 46,13 € per stuk van 3 m.
3. **Hercalculatie** aanvinken.
4. **Reken-UoM**: de eenheid waarin de stuklijst telt.
   * **m**: één stuk = de lengte (profielen, buizen, tape, rollen per meter);
   * **m²**: één stuk = lengte × breedte (platen, folies, rollen per m²);
   * **m³**: één stuk = lengte × breedte × hoogte.
5. **Afmetingen (L × B × H)** in **millimeter**. Voor het profiel: 3000 × 0 ×
   0. Rechts ervan staat de controle: *= 3,0000 m per stuk*.
6. **Veiligheidsmarge (%)** als je standaard extra voorziet voor snijverlies
   of overlap (stap 6).

![Het basisprofiel: per stuk, met hercalculatie in meter en een lengte van 3000 mm](../static/img/hercalc_product.png)

Bij reken-UoM m mag je breedte en hoogte invullen ter info; ze tellen niet mee.
Bij m² zijn lengte én breedte verplicht: een plaat van 1200 × 600 mm is
0,72 m² per stuk.

## Stap 2 — De stuklijst

Open de stuklijst van de werkpost (**Productie › Producten › Stuklijsten**, of
de knop **Stuklijsten** op het product).

* Voeg het component toe. De **eenheid van de lijn** springt vanzelf naar de
  reken-UoM (**m**), ook al staat het product per stuk.
* Vul de hoeveelheid in **per hoeveelheid van de stuklijst**: 1 m profiel per
  1 m kraal.
* De kolom **Omrekening** toont wat dat in stuks is: *1,00 m ÷ 3 m per stuk =
  0,33 stuks*.

![De stuklijst: de twee profielen in meter, met de omrekening naar stuks](../static/img/hercalc_stuklijst.png)

Componenten zonder hercalculatie (clips, schroeven, kit) blijven gewoon in
stuks.

## Stap 3 — De kost in het stuklijstoverzicht

Klik op de stuklijst op **Overzicht stuklijst**. Per component staat de kost
voor de gevraagde hoeveelheid:

| Component | Berekening | Kost per m kraal |
|---|---|---|
| Basisprofiel | 1 m ÷ 3 m = 0,333 stuk × 46,13 € | 15,38 € |
| Sierlijst | 1 m ÷ 3 m = 0,333 stuk × 138,39 € | 46,13 € |
| Voegclips | 0,34 × 8,26 € | 2,81 € |
| Schroeven | 4 × 0,02 € | 0,08 € |
| Silirub | 0,05 × 8,40 € | 0,42 € |
| **Kostprijs per eenheid** | | **64,82 €** |

![Het stuklijstoverzicht: één meter kraal kost 64,82 € aan materiaal](../static/img/hercalc_overzicht.png)

Het overzicht rondt **niet** af naar hele stukken: één meter kraal kost een
derde van een profiel. Afronden gebeurt pas bij een echte bestelling (stap 5).

Zet je bovenaan **Aantal** op 20, dan zie je de kost voor 20 m: 20 × 64,82 €.

## Stap 4 — De kostprijs van de werkpost

Op de werkpost zelf (het verkochte product) staat onder de kostprijs de knop
**Kostprijs berekenen op basis van stuklijst**. Die zet de kostprijs van de
werkpost op de kost uit het overzicht: 64,82 € per meter.

![De werkpost met de knop om de kostprijs uit de stuklijst te berekenen](../static/img/hercalc_werkpost.png)

Gebruik de knop opnieuw wanneer de kostprijs van een component of de
stuklijst verandert; de kostprijs van de werkpost volgt niet vanzelf.

## Stap 5 — Op de offerte en de materiaallijst

Verkoop je **20 m** kraal, dan heeft de werf nodig:

| Component | Nodig | In stuks | Te voorzien |
|---|---|---|---|
| Basisprofiel | 20 m | 20 ÷ 3 = 6,67 | **7 stuks** |
| Sierlijst | 20 m | 20 ÷ 3 = 6,67 | **7 stuks** |
| Voegclips | 6,8 | | 6,8 |
| Schroeven | 80 | | 80 |
| Silirub | 1 | | 1 |

* De **materiaallijst** van het dakproject rondt componenten met
  hercalculatie **naar boven af op hele stukken, per orderlijn**: 6,67 wordt
  7. Dat is wat besteld en geleverd wordt.
* In de **stuklijst op maat** van de orderlijn (het stuklijst-icoon op de
  lijn) zie je per component het totaal, de **stuks** en de **kost = stuks ×
  kostprijs**. Ga met de muis over het aantal stuks voor de berekening.
  Daar tellen de hele stukken: 7 × 46,13 € = 322,91 € voor het basisprofiel,
  tegenover 20 × 15,38 € = 307,53 € in het overzicht. Het verschil is het
  stuk dat overblijft.

## Stap 6 — De veiligheidsmarge

Met een **veiligheidsmarge** op het product komt er eerst materiaal bij, daarna
wordt omgerekend:

* 5 % op het basisprofiel: 20 m + 5 % = 21 m ÷ 3 m = **7 stuks**;
* 5 % bij 30 m: 31,5 m ÷ 3 m = 10,5 → **11 stuks** (zonder marge 10).

De marge telt ook mee in het stuklijstoverzicht en in de kostprijs van de
werkpost: 1 m wordt 1,05 m, dus 0,35 stuk. In de stuklijst op maat kan je de
marge per lijn aanpassen.

## Een voorbeeld in m²

Isolatieplaat van 1200 × 600 mm, reken-UoM **m²**: één plaat is 0,72 m². Een
dak van 100 m² vraagt 100 ÷ 0,72 = 138,89 → **139 platen**. Met 3 %
veiligheidsmarge: 103 m² ÷ 0,72 = 143,06 → **144 platen**.

## Veelgemaakte fouten

* **Prijs per meter laten staan.** Na de overstap naar Stuk(s) moet de
  kostprijs de prijs van één stuk zijn. Een profiel van 3 m aan 15,38 €/m
  kost 46,13 € per stuk. Blijft de meterprijs staan, dan is de kost drie keer
  te laag.
* **Afmetingen in meter ingevuld.** Het veld is in millimeter: 3 m is 3000.
* **Breedte vergeten bij m².** Zonder breedte is de oppervlakte per stuk 0 en
  weigert het product de hercalculatie.
* **Verkeerde reken-UoM.** Een rol tape reken je in m, een rol dampscherm in
  m². Kies de eenheid waarin de stuklijst de hoeveelheid uitdrukt.
* **Eenheid van de stuklijstlijn aangepast.** De lijn hoort in de reken-UoM
  te staan; het platform zet ze er zelf in.
* **Kostprijs van de werkpost niet herberekend** na een prijswijziging van
  een component.
