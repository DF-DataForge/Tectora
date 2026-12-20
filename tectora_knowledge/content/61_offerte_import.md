---
id: article_quotation_import
title: Offertes uit het oude systeem
category: category_admin
audience: audience_keyuser, audience_sales
summary: Hoe de offertes uit Simpla in Odoo komen, en wat je nakijkt vóór je er een opnieuw verstuurt.
---

De offertes uit het oude systeem worden met een **import** overgezet. Elke
offerte wordt een verkooporder met haar verkoopkans, in de staat die bij haar
status hoort.

## Wat je terugvindt in Odoo

| Status in het oude systeem | In Odoo |
|---|---|
| openstaand, on hold, niet goedgekeurd | offerte *verstuurd*; verkoopkans in *Lopende offerte* |
| goedgekeurd | bevestigde order; verkoopkans *Gewonnen*; project met dashboard |
| deels gefactureerd | bevestigde order, te factureren (het al gefactureerde deel staat in het oude systeem) |
| gefactureerd | bevestigde order, telt als gefactureerd; geen project |

* De order draagt het **oude offertenummer**; in Verkoop zoek je erop en
  filter je met *Uit oud systeem*.
* Klanten zijn herkend op btw-nummer, anders op naam en postcode, anders
  nieuw aangemaakt.
* Lijnen waarvan de omschrijving exact een werkpost uit de catalogus is,
  kregen dat product; de andere staan op een generieke werkpost met hun
  oorspronkelijke omschrijving.

## Nakijken vóór je een geïmporteerde offerte opnieuw verstuurt

De secties (hoofdstukken) zijn een **reconstructie**: de export leverde de
lijnen alfabetisch.

1. Staan de lijnen onder het juiste hoofdstuk? Versleep waar nodig.
2. Kloppen de **btw** en het totaal met het oude systeem?
3. Staat de tekst van de *Algemene nota's* erop? Die zat niet in de export.
4. Wil je verder werken met de tekening, open dan het dakproject van de
   order en teken het dak; kies daarna bewust of de offerte de meting moet
   volgen.

## De import draaien (key user met Data Forge)

**Verkoop › Configuratie › Offertes importeren (oud systeem).**

![Het venster Offertes importeren](../static/img/offerte_import.png)

1. Laad de export op en vink **Testrun** aan: je krijgt een verslag (nieuwe
   offertes per status, gekende offertes, nieuwe klanten), er wordt niets
   aangemaakt.
2. Zonder testrun start een importtaak op de achtergrond. Volg ze onder
   **Offerte-imports**.
3. De import kan bij elke nieuwe export opnieuw draaien: een gekende offerte
   wordt nooit dubbel aangemaakt, alleen haar status wordt bijgewerkt.
4. Een onbekende status stopt de import vóór er iets geschreven wordt: voeg
   ze toe onder **Statussen oud systeem**.

De laatste import gebeurt op de vrijdag vóór de go-live, na de bevriezing van
het oude systeem (zie het go-liveplan, fase 3).
