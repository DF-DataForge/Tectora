---
id: article_project_dashboard
title: Order bevestigd: het projectdashboard
category: category_project
audience: audience_pm, audience_keyuser
summary: Wat er bij de bevestiging ontstaat en hoe je de werf opvolgt op één scherm.
video: video/project.mp4
video_state: recording
duration: 0:52
script: docs/video_scripts/dakmeting/07_project_en_dashboard.md
---

## Wat de bevestiging doet

Klik op de offerte **Bevestigen** (of de klant ondertekent online). Odoo doet
dan vier dingen:

1. het dakproject gaat naar **Order bevestigd** en de opportuniteit naar
   *Gewonnen*;
2. het **project** ontstaat, met de naam *klant — gemeente*;
3. het project krijgt zijn **taken per fase** en zijn **bestellijst**;
4. de **materiaallijst** wordt opgebouwd uit de stuklijsten.

![De bevestigde order met de knoppen Projecten, Dakproject en Projectdashboard](../static/img/order_bevestigd.png)

## Het dashboard

Open het met **Projectdashboard** op de order of het dakproject, of via
**Project › Projectoverzicht**.

![Het projectdashboard](../static/img/project_dashboard.png)

| Kaart | Toont |
|---|---|
| **Omzet** | order excl. btw; gefactureerd en nog te factureren |
| **Kosten** | nacalculatie: geboekte en verwachte kosten |
| **Marge** | omzet min kosten, in euro en procent |
| **Materiaalkost** | uit de stuklijsten |
| **Inkoop** | de inkooporders voor deze werf |
| **Urenstaten** | geboekte uren en loonkost |
| **Facturen**, **Leveringen** | aantal en wat openstaat |
| **Taken** | open en afgerond |
| **Planning** | de volgende werkdag met ploeg en medewerkers |

Elke kaart is doorklikbaar naar wat erachter zit. Bovenaan brengen
**Dakmeting openen**, **Planning** en **Projectinstellingen** je verder.

![Het dashboard van een ingeplande werf met inkooporders](../static/img/project_dashboard_uren.png)

Onderaan staan de tabs **Dakmeting** (tekening en maten), **Uitvoering**
(de verslagen van de ploeg), **Taken** en **Materiaallijst**.

## Taken per fase

Het blok **Taken** toont de fases als tijdlijn en de open taken van de
huidige fase. Vink een taak af waar ze staat.

![Een taak afgevinkt op het dashboard](../static/img/project_taak_afgevinkt.png)

**Openen** toont alle taken per fase, met hun subtaken.

![De takenpagina per fase](../static/img/project_taken_pagina.png)

* Zijn alle taken van een fase af, dan is de mijlpaal bereikt; **Fase
  afronden** sluit ze in één keer.
* Alle subtaken af = hoofdtaak af.
* Optionele taken zet je per project aan of uit.
* De taak *Bestellijst afgevinkt* gaat vanzelf af zodra de hele bestellijst
  afgevinkt is.

## Dagelijks voor de projectleider

1. **Project › Projectoverzicht**: welke werven lopen, in welke fase.
2. Per werf in uitvoering: tab **Uitvoering** (verslag en foto's van
   gisteren) en de kaart **Urenstaten** tegenover de geschatte tijd.
3. Taken afvinken; problemen als activiteit toewijzen.

![Het projectoverzicht](../static/img/projectoverzicht.png)
