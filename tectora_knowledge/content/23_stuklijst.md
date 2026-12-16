---
id: article_sale_bom
title: Stuklijst op maat op een offertelijn
category: category_roof
audience: audience_calc
summary: De materialen achter een werkpost aanpassen voor één werf, met kostprijs, marge en berekende prijs.
video: video/stuklijst.mp4
video_state: recording
duration: 0:25
script: docs/video_scripts/08_bom_builder.md
---

Achter elke werkpost op de offerte zit een **stuklijst**: de materialen die
er echt voor nodig zijn. Na de bevestiging bouwt de **materiaallijst** van de
werf daarop. Wijkt een werf af van de standaard, pas dan de stuklijst van die
ene lijn aan.

## Openen

Klik op de offerte op het **lijstje** naast het product.

![De stuklijst van een offertelijn](../static/img/stuklijst_op_maat.png)

| Kolom | Betekenis |
|---|---|
| **Hoeveelheid** | per verkochte eenheid (bv. 1,10 m² dampscherm per m² dak) |
| **Vast** | aangevinkt = de hoeveelheid geldt één keer voor de hele lijn (bv. één afvalcontainer) |
| **Totaal** | wat deze werf nodig heeft |
| **Extra marge %** | snijverlies of reserve bovenop |
| **Kostprijs**, **Kost** | per eenheid en voor de hele lijn |

Bovenaan: **Kostprijs per eenheid**, **Marge (%)**, **Berekende prijs** en de
**Huidige prijs** op de lijn.

## Aanpassen

1. Wijzig een hoeveelheid of kostprijs, verwijder een component of voeg er een
   toe met **Regel toevoegen**.
2. Kost, marge en berekende prijs volgen meteen.

   ![Een aangepaste hoeveelheid: de kost volgt](../static/img/stuklijst_aangepast.png)

3. Kies hoe je bewaart:

| Knop | Wat gebeurt er |
|---|---|
| **Opslaan** | de stuklijst geldt voor deze lijn; de prijs op de offerte blijft |
| **Berekende prijs als verkoopprijs product** | de berekende prijs wordt de prijs |
| **Opslaan als standaardstuklijst** | wordt de standaard van het product voor elke volgende offerte. Alleen voor calculatie |
| **Sluiten** | niets bewaren |

Een lijn met een stuklijst op maat herken je aan het **gekleurde lijstje**.

![De gekleurde knop op een aangepaste lijn](../static/img/stuklijst_knop_gekleurd.png)

## Afspraken

* Pas de stuklijst aan **vóór** de order bevestigd wordt: de materiaallijst
  wordt bij de bevestiging opgebouwd.
* *Opslaan als standaardstuklijst* verandert alle toekomstige offertes: doe
  dat alleen in overleg met de key user calculatie.
* Verandert een leveranciersprijs, pas dan de **kostprijs van het product**
  aan (Dakmeting › Producten), niet de stuklijst van één offerte.
