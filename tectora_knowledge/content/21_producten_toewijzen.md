---
id: article_roof_products
title: Producten toewijzen op de tekening
category: category_roof
audience: audience_sales, audience_calc
summary: Dakopbouw per dakvlak, randafwerking per zijde, en de berekening van de EPDM-doeken.
video: video/dak_producten.mp4
video_state: recording
duration: 0:32
script: docs/video_scripts/dakmeting/04_producten_toewijzen.md
---

Elk element van de tekening krijgt zijn producten. De hoeveelheid komt uit de
meting: m² voor een vlak, meter voor een zijde, stuks voor een object.

## Dakopbouw op een dakvlak

1. Klik in de tekenmodus op het dakvlak. Het paneel rechts toont de sectie.
2. Klik bij **3. Producten** op **Toevoegen** (of dubbelklik op het label).

   ![Een dakvlak geselecteerd, met het paneel rechts](../static/img/prod_vlak_geselecteerd.png)

3. Op de tab **Dakopbouw** kies je per laag het product:
   **1. Dampscherm**, **2. Isolatie** (type, dikte, formaat en bevestiging)
   en **3. Dakbedekking** (type, dikte, bevestiging). Een laag op *niet
   wijzigen* blijft zoals ze is.
4. Onder de keuze zie je per laag de hoeveelheid en hoe ze berekend is, en
   het totaal van de dakopbouw.

   ![De dakopbouw kiezen: dampscherm, isolatie en dakbedekking](../static/img/prod_dakopbouw.png)

5. Met **Dakopbouw toepassen op meerdere dakvlakken** (of *Alle dakvlakken*)
   zet je dezelfde opbouw op meerdere secties tegelijk.
6. **Dakopbouw toepassen**.

De producten staan nu op het vlak, en rechts onderaan in de
**Offerte-opbouw** zie je wat er op de offerte komt.

![De producten op het dakvlak en de offerte-opbouw](../static/img/prod_paneel.png)

### Hoe de hoeveelheden berekend worden

| Laag | Hoeveelheid |
|---|---|
| Isolatie | het vlak binnen de dakranden, min de dakobjecten |
| Dampscherm | idem, plus de opstanden en rondom elk object (isolatiedikte + 5 cm) |
| Dakbedekking | de oppervlakte van het vlak |
| Kimfixatie | alle randen van het vlak en rondom schoorstenen en koepels |

### EPDM-doeken berekenen

Onderaan de tab berekent **EPDM-doeken berekenen** één doek per deel van het
vlak tussen de naden: het vlak plus, langs een rand, de opstand, de breedte
van de dakrand en de marge (standaard 10 cm), en langs een naad de overlap
(standaard 15 cm). Een doek breder dan de breedste rol krijgt een
waarschuwing. De doeken komen op het tabblad *Werf*.

![De berekening van de EPDM-doeken](../static/img/prod_epdm_doeken.png)

## Randafwerking op een zijde

1. Klik op het lengtelabel van een zijde en dan **Toevoegen**.
2. Tab **Randafwerking**: kies **Dakrand** voor een vrije zijde (type,
   hoogte, afwerking) of **Aansluiting** voor een zijde tegen een muur, een
   buurdak, een goot of een hellend dak.
3. Met *Binnen- en buitenhoeken mee toevoegen* komen de juiste hoekstukken op
   de hoeken waar twee dakrandzijden samenkomen.
4. Stel de **breedte van de dakrand** en de **opstand** in: ze tellen mee in
   de binnenmaat, het dampscherm en de EPDM-doeken.
5. Meerdere zijden tegelijk: vink ze aan, of *Alle zijden*.

## Dakobjecten, afbouw en de rest

* **Schoorsteen** en **koepel** hebben hun eigen tab in de kiezer (inpakken
  of uitbekleden, koepelset of rookluik).
* Tab **Afbouw**: wat verwijderd wordt (bestaande dakbedekking, isolatie,
  dakranden).
* Tab **Alle producten**: de volledige lijst, voor wat niet in de standaard
  opbouw past.

## Tips

* Begin met de dakopbouw op *Alle dakvlakken* en pas daarna de uitzonderingen
  aan.
* De standaard dakopbouw van het bedrijf wordt voorgesteld tot je er op het
  project een kiest (Dakmeting › Instellingen).
* Ctrl-klik selecteert meerdere elementen.
