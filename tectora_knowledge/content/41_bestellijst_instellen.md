---
id: article_order_list_setup
title: De bestellijst instellen
category: category_material
audience: audience_purchase, audience_keyuser
summary: De standaardonderdelen van de bestellijst aanmaken, zodat elk nieuw project zijn bestellijst krijgt.
---

> **Niets instellen is ook goed.** Het blok **Bestellijst** op het
> projectdashboard toont standaard de materiaallijst uit de stuklijsten van
> de order, per leverancier (de eerste leverancier op het tabblad *Inkoop*
> van het product): elk product staat er één keer, met de totale hoeveelheid
> en zijn huidige bestelstatus, ook als het al besteld of ontvangen is. Zijn er ook vaste
> onderdelen, dan opent de knop **Onderdelen** die afvinklijst; zolang het
> project nog geen materiaal heeft, toont het blok de vaste onderdelen. **Openen**
> toont de lijst per leverancier, met de interne voorraad en de status per
> lijn; je groepeert ze ook per productcategorie, route of status en voegt
> er extra materiaal aan toe. De vaste onderdelen hieronder zijn een optie
> voor wie met een afvinklijst wil werken.

Staat er op het projectdashboard in het blok **Bestellijst** de melding *Nog
geen bestellijst-onderdelen ingesteld*, dan bestaan er nog geen
standaardonderdelen. Je stelt ze één keer in; daarna krijgt elk nieuw project
automatisch een bestellijst met die onderdelen.

![De bestellijst van een project](../static/img/project_bestellijst.png)

## 1. De onderdelen aanmaken

Ga naar **Project › Configuratie › Bestellijst-onderdelen** en maak één regel
per groep materiaal die je per werf bestelt (bijvoorbeeld EPDM, isolatie,
dakranden, koepels, stelling, container).

| Veld | Wat je invult |
|---|---|
| **Volgorde** | het onderdeel met de langste levertermijn bovenaan |
| **Onderdeel** | de naam, zoals de aankoper ze gebruikt |
| **Actie** | *Bestellen*: altijd bestellen voor het project. *Stock eerst*: eerst de voorraad nakijken en alleen het tekort bestellen |
| **Leveranciers** | de mogelijke leveranciers; de eerste wordt standaard voorgesteld |
| **Toelichting leveranciers** | vrije nota (optioneel) |

## 2. Of importeren uit Excel

Bij veel onderdelen gaat het sneller via **Project › Configuratie ›
Bestellijst importeren**.

1. Download de **standaardlijst** (`Bestellijst.xlsx`).
2. Vul het tabblad **Bestellijst** aan, één regel per onderdeel: *Volgorde*
   (leeg = de volgorde van de regels), *Onderdeel* (verplicht), *Actie*
   (Bestellen of Stock eerst; leeg = Bestellen), *Leveranciers* (namen van
   contacten, gescheiden door `;`; de eerste is de standaardleverancier) en
   *Toelichting leveranciers*.
3. Laad het bestand terug op. Kies **Toevoegen en bijwerken** of
   **Vervangen**.
4. Een leverancier die niet als contact bestaat, wordt overgeslagen en in het
   verslag vermeld, tenzij je **Ontbrekende leveranciers aanmaken** aanvinkt.

## 3. De lijst op een bestaand project zetten

Alleen **nieuwe** projecten krijgen de bestellijst vanzelf. Op een project
dat al bestond, klik je op het dashboard in het blok Bestellijst op
**Bestellijst aanmaken**.

Wijzig je later de onderdelen, dan veranderen de bestellijsten van bestaande
projecten niet.

## 4. Leveranciers op de producten

Bij een lijn van de bestellijst toont **Producten** wat de gekozen
leverancier levert én op de materiaallijst van het project staat. Dat werkt
alleen als de leverancier op het tabblad **Inkoop** van het product staat.
Ontbreekt die, dan blijft de lijst leeg en kies je de producten met **Ander
product toevoegen**.

## 5. Optioneel: de taak automatisch afvinken

Op een taaksjabloon kan je **Bestellijst afgevinkt (automatisch)** aanzetten.
Die taak wordt afgevinkt zodra de hele bestellijst af is, gaat weer open als
je een lijn heropent en verwijst op de taakpagina naar de bestellijst.

## Veelgemaakte fouten

* **Te veel onderdelen.** Eén regel per groep die je samen bij één
  leverancier bestelt, niet één per product.
* **Verkeerde volgorde.** De lijst dient om op tijd te bestellen: lange
  levertermijnen bovenaan.
* **Bestaande projecten vergeten.** Na het instellen heeft een lopend project
  nog geen lijst tot je **Bestellijst aanmaken** klikt.

Het dagelijkse gebruik van de bestellijst staat in *Materiaal: bestellen en
leveren*.
