---
id: article_invoicing
title: Facturatie: voorschot, eindfactuur en creditnota
category: category_admin
audience: audience_admin
summary: Factureren vanuit de order, met de juiste btw, en de betaling opvolgen.
---

Facturen worden altijd gemaakt **vanuit de order**, zodat omzet en marge op
het projectdashboard kloppen.

## Factuur maken

1. Open de bevestigde order (Verkoop › Orders, of via het projectdashboard).
2. Klik **Factuur maken** en kies:

| Keuze | Wanneer |
|---|---|
| **Standaard factuur** | de eindfactuur: alles wat nog niet gefactureerd is; eerdere voorschotten worden afgetrokken |
| **Aanbetaling (percentage)** | het voorschot bij bestelling, bv. 30 % |
| **Aanbetaling (vast bedrag)** | een voorschot met een afgesproken bedrag |

![Factuur maken vanuit de order](../static/img/order_factuur.png)

3. **Concept maken**. Kijk de conceptfactuur na: klant en facturatieadres,
   lijnen, btw, betalingsvoorwaarde.
4. **Bevestigen**. De factuur krijgt haar nummer.
5. **Verzenden**: via **Peppol** voor btw-plichtige klanten, per e-mail voor
   particulieren.

## Btw

| Situatie | Btw | Let op |
|---|---|---|
| Nieuwbouw, woning jonger dan 10 jaar | 21 % | |
| Renovatie privéwoning ouder dan 10 jaar | 6 % | de verplichte vermelding moet op de factuur staan |
| Btw-plichtige klant, werk in onroerende staat | btw verlegd | vermelding "btw verlegd"; btw-nummer van de klant verplicht |

De btw volgt de **fiscale positie** van de order. Klopt ze niet op de
factuur, verbeter ze dan op de order en maak de factuur opnieuw. De juiste
toepassing is afgestemd met de boekhouder (go-liveplan, taak B3).

## Betalingen opvolgen

* Punt de bankverrichtingen af in **Facturatie**: de factuur wordt *Betaald*.
* **Vervallen facturen**: filter *Vervallen* in de klantfacturen; stuur de
  herinnering vanuit de factuur.
* Het projectdashboard toont per werf wat gefactureerd is en wat openstaat.

## Een fout verbeteren

Een bevestigde factuur pas je **nooit** aan. Maak vanuit de factuur een
**creditnota** (volledig of gedeeltelijk) en daarna een nieuwe factuur vanuit
de order.

## Leveranciersfacturen

Inkomende facturen komen binnen via Peppol of worden opgeladen. Koppel ze aan
de **inkooporder**: zo komt de kost op het juiste project en klopt de
nacalculatie.

## Wekelijks (vrijdag)

1. Verkoop › Te factureren: is elke opgeleverde werf gefactureerd?
2. Vervallen facturen opvolgen.
3. Urenstaten van de week: staan alle werven erin?
