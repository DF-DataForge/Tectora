# Tectora Kennisplatform (`tectora_knowledge`)

Het kennisplatform van Tectora in Odoo 20: artikels met schermafbeeldingen en
instructievideo's, per categorie en per doelgroep, met een leesbevestiging per
gebruiker. Werkt in Community en Enterprise (eigen lichte modellen, geen
`knowledge`-app nodig). Met de hand te installeren.

## Wat erin zit

- **Kennisplatform → Artikels**: kanban per categorie, zoeken op doelgroep,
  filter *Nog niet gelezen*, knop **Markeer als gelezen**; tabblad *Lezers* voor
  de beheerder.
- **Kennisplatform → Instructievideo's**: alle artikels met een video, per
  status (script klaar → schermopname → definitief). Een video is een URL:
  YouTube, Vimeo of een mp4 (bv. `/tectora_knowledge/static/video/crm.mp4`).
- **Portaal** (`/my/kennis`): de artikels met *Op het portaal* aangevinkt, voor
  de dakwerkers, met de knop *Gelezen en begrepen*.
- **23 artikels** bij installatie, waaronder:
  - het **go-live-plan** ([`content/01_go_live_plan.md`](content/01_go_live_plan.md));
  - de **operationele workflow** ([`content/02_operationele_workflow.md`](content/02_operationele_workflow.md));
  - handleidingen per stap (CRM, offerte, dakmeting, stuklijst, project,
    planning, materiaal en inkoop, portaal, beheer).
- **8 schermopnames** (mp4, zonder geluid, met ondertitelbalk) in
  `static/video/` en ± 70 schermafbeeldingen in `static/img/`, gemaakt op
  Odoo 20 met een demodatabase (fictieve klant en bedragen).

## Rechten

| Groep | Recht |
|---|---|
| Interne gebruiker | lezen, als gelezen markeren |
| Beheerder (Instellingen) | artikels, categorieën en doelgroepen beheren |
| Portaalgebruiker | alleen de artikels *Op het portaal*, via `/my/kennis` |

## Inhoud aanpassen

De artikels worden geladen met `noupdate`: na de installatie zijn ze van
Tectora en worden ze **in Odoo** bijgewerkt (een module-upgrade overschrijft ze
niet). De bron staat in `content/*.md`; wie de startinhoud wil wijzigen vóór een
eerste installatie:

```bash
pip install markdown
python tectora_knowledge/tools/build_data.py
```

Dat schrijft `data/knowledge_article_data.xml` opnieuw (en controleert dat elke
afbeelding en video bestaat). De videoscripts komen uit `docs/video_scripts/`.

## Instructievideo's

De meegeleverde mp4's zijn stille schermopnames. De definitieve video's met
stem neemt Tectora zelf op, aan de hand van het script op het tabblad
*Videoscript* van elk artikel; plak daarna de link in *Video-URL* en zet de
status op *Definitief*. Zie het artikel "Instructievideo's: overzicht en
opnameplan".

## Tests

```bash
odoo-bin -d <db> -i tectora_knowledge --test-tags /tectora_knowledge --stop-after-init
```
