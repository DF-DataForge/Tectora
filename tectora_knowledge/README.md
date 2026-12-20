# Tectora Kennisplatform (`tectora_knowledge`)

De handleidingen van Tectora als artikels in de **standaard-app Kennis van
Odoo** (`knowledge`, Enterprise). De module voegt geen eigen modellen, schermen
of menu's toe: ze laadt alleen de artikels, met hun schermafbeeldingen en
schermopnames. Met de hand te installeren.

## Wat erin zit

In de app **Kennis**, in de werkruimte:

```
Tectora Kennisplatform
├── Go-live                  go-live-plan, eerste stappen, instructievideo's opnemen
├── Werkwijze                operationele workflow
├── Verkoop                  CRM, afspraak, offerte
├── Dakmeting en calculatie  opmeten, producten, meting → offerte, stuklijst
├── Project en planning      projectdashboard, planning
├── Materiaal en inkoop
├── Werf en portaal          portaaltoegang, mijn werven, uren en verslag
└── Beheer                   instellingen, offerte-import, facturatie, kennisbank
```

- **34 artikels**: 1 hoofdartikel, 8 onderwerpen en 25 handleidingen, waaronder
  het **go-live-plan** ([`content/01_go_live_plan.md`](content/01_go_live_plan.md))
  en de **operationele workflow**
  ([`content/02_operationele_workflow.md`](content/02_operationele_workflow.md)).
- Elke handleiding: in het kort, voor wie, de schermopname (waar die bestaat),
  de tekst met schermafbeeldingen en onderaan het videoscript.
- **8 schermopnames** (mp4, zonder geluid, met ondertitelbalk) in
  `static/video/` en ± 65 schermafbeeldingen in `static/img/`, gemaakt op
  Odoo 20 met een demodatabase (fictieve klant en bedragen).

## Rechten

De standaardrechten van de app Kennis. Het hoofdartikel staat in de werkruimte:
elke interne gebruiker leest en bewerkt; de onderliggende artikels volgen. Het
go-live-plan en de operationele workflow zijn vergrendeld tegen ongewilde
wijzigingen. Beperken of delen (ook met portaalgebruikers, zoals de
dakwerkers) gebeurt met **Delen** op het artikel; zie het artikel *De
kennisbank gebruiken en beheren*.

## Inhoud aanpassen

De artikels worden geladen met `noupdate`: na de installatie zijn ze van
Tectora en worden ze **in de app Kennis** bijgewerkt (een module-upgrade
overschrijft ze niet). De bron staat in `content/*.md`; wie de startinhoud wil
wijzigen vóór een eerste installatie:

```bash
pip install markdown
python tectora_knowledge/tools/build_data.py
```

Dat schrijft `data/knowledge_article_data.xml` opnieuw (en controleert dat elke
afbeelding en video bestaat). De videoscripts komen uit `docs/video_scripts/`.

## Instructievideo's

De meegeleverde mp4's zijn stille schermopnames. De definitieve video's met
stem neemt Tectora zelf op, aan de hand van het script onderaan elk artikel;
zie het artikel *Instructievideo's opnemen*, met de opvolgtabel per video.

## Getest

De module hangt af van de Enterprise-app `knowledge`. Ze schrijft alleen de
velden `name`, `body`, `icon`, `sequence`, `parent_id`, `internal_permission`
en `is_locked` van `knowledge.article`.

```bash
odoo-bin -d <db> -i tectora_knowledge --test-tags /tectora_knowledge --stop-after-init
```

## Upgrade vanaf 20.0.1.0.0

De eerste versie hield de artikels in eigen modellen, met een eigen app en een
portaalpagina. Een upgrade naar 20.0.2.0.0 installeert de app Kennis, laadt de
artikels daar en verwijdert de eigen app, de schermen en de portaalkaart
(`migrations/20.0.2.0.0`). Artikels die in de oude app aangepast werden en de
leesbevestigingen gaan niet mee; hun tabellen (`tectora_knowledge_*`) blijven
ongebruikt in de database staan.
