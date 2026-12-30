# Data Forge Dakmeting — Medewerkersportaal

Portaal voor de dakwerkers. Een medewerker (`hr.employee`) krijgt een
**portaallogin** (externe gebruiker, geen backend-licentie) en vindt onder
*Mijn werven* (`/my/werven`) elke werf waarop hij ingepland is — als lid van
een werkblok of als lid/ploegbaas van de ploeg van het project.

## Toegang geven

1. Open de medewerker (Werknemers) en vul een **werk-e-mailadres** in.
2. Klik op **Portaaltoegang geven**. Er wordt een portaalgebruiker aangemaakt
   op het werkcontact van de medewerker, gekoppeld via het standaardveld
   *Gerelateerde gebruiker*, en de uitnodiging om een wachtwoord te kiezen
   wordt verstuurd (module `auth_signup`).
3. De knop wordt **Portaal actief**; de filter *Met portaaltoegang* in de
   werknemerslijst toont wie er al op zit. Een medewerker met een interne
   gebruiker gebruikt gewoon die login.

## Wat de medewerker ziet

*Mijn werven* toont de werven met volgende werkdag, ploeg en status, met de
filters *Gepland* (standaard), *Vandaag*, *Uren lopen* en *Alle werven*. Een
werf opent op vier tabs:

| Tab | Inhoud |
|---|---|
| **Overzicht** | klant, werfadres (link naar Google Maps), projecttype, status, contactpersoon werf en projectleider (bel-links), ploeg en planning, werfinstructies en notities, het **werfblad** (voorbereiding, bereikbaarheid, transport, extra's, EPDM), knoppen Werfblad- en Meetblad-pdf |
| **Materialen** | de materiaallijst van het project (product, hoeveelheid, eenheid, herkomst) |
| **Plan** | het **dakplan** (tekening, kerncijfers, daksecties en dakobjecten) en de **werkdagen** met de ingeplande medewerkers |
| **Uitvoeringsverslag** | de dagverslagen van de ploeg (uitgevoerde werken, materialen, opmerkingen, foto's) met een formulier voor een nieuw verslag, en de uren op de werf |

## Mijn werkdag (logs met tijdstip en gps)

Bovenaan *Mijn werven* en op elke werf staat het blok **Mijn werkdag**. Elke
knop legt een log vast met het tijdstip en, als het toestel ze geeft, de
gps-locatie (met nauwkeurigheid). Het portaal toont alleen de knoppen die in
de huidige status logisch zijn:

| Status | Knoppen |
|---|---|
| Niet gestart | Start werkdag |
| Werkdag gestart (vertrekpunt of magazijn) | Vertrek naar werf · Start pauze · Einde werkdag |
| Onderweg naar werf | Aankomst werf |
| Op de werf | Start pauze · Vertrek werf · Vertrek naar magazijn |
| Werf verlaten | Vertrek naar werf · Vertrek naar magazijn · Start pauze · Einde werkdag |
| Onderweg naar magazijn | Aankomst magazijn |
| Pauze | Stop pauze (terug naar de status van voor de pauze) |

* Bij **Vertrek naar werf** kiest de medewerker de werf: die van vandaag
  staan bovenaan, op een werfpagina staat die werf voorgeselecteerd.
* Onder de knoppen staat de **tijdlijn** van de dag.
* De logs zijn **per persoon** en staan los van de urenregistratie: ze boeken
  geen uren.
* Weigert het toestel de locatie (of duurt het langer dan enkele seconden),
  dan wordt de log zonder locatie vastgelegd.
* Een dag die niemand afsluit, wordt na 16 uur automatisch gesloten op het
  tijdstip van de laatste log (*Automatisch afgesloten*).
* Per contact aan of uit te zetten: vinkje **Werkdag-logs** (Werven & portaal).

Backoffice: *Project › Werf › Werkdagen* (per dag en persoon: totale werkdag,
rijtijd, tijd op de werf, pauze, met de logs en een knop naar de kaart) en
*Werkdag-logs* (elke log apart). Het bureau kan een tijdstip verbeteren; het
getikte tijdstip blijft bewaard als *Oorspronkelijk tijdstip*.

## Op de gsm

Het portaal is ingericht voor gebruik op een telefoon:

* *Mijn werven* toont elke werf als een kaart die je overal kunt aantikken,
  in plaats van een tabel;
* de tabs van een werf staan op één rij die zijwaarts schuift en bovenaan
  blijft staan; de actieve tab schuift in beeld;
* knoppen en invoervelden zijn groot genoeg voor een duim (de knoppen van
  *Mijn werkdag* twee per rij, de eerste over de volle breedte), en velden
  laten de browser niet inzoomen;
* de vensters *Uren ingeven* en *Stop* vullen het scherm, met de knoppen
  onderaan in bereik;
* lange namen en adressen breken af in plaats van de pagina breder te maken.

## Uren registreren (start/stop)

Bovenaan elke werf staat de urenregistratie:

* **Start uitvoering** of **Start afbraak** opent één registratie per werf
  (`tectora.roof.timer`) met die **werksoort**; de uren komen op de taak
  *Uitvoeringswerken* of *Afbraakwerken* van het project (aangemaakt als ze er
  nog niet is), zodat afbraak en uitvoering in de urenstaten uit elkaar te
  houden zijn en naast de geschatte tijd van de order staan. De ploeg
  van die dag wordt uit de planner gehaald: de medewerkers op het werkblok
  van vandaag, anders die van het dichtstbijzijnde werkblok, anders de leden
  van de ploeg. Wie start staat er altijd bij.
* **Stop** vraagt wie aanwezig was (vooraf aangevinkt volgens de planning)
  en een optionele nota, sluit de registratie en boekt **één urenstaatlijn
  per medewerker** (`account.analytic.line`) op het project van de order —
  dat wordt aangemaakt als de order nog niet bevestigd was. Zo komen de
  uren en de loonkost in het projectdashboard en in de standaard
  Urenstaten-rapporten terecht.
* Een registratie die niemand stopt, wordt door een cron na 16 uur gesloten
  (met nota), zodat een vergeten Stop nooit dagen uren boekt.

### Wie logt en hoe: per ploeg

Op de ploeg (*Configuratie → Ploegen*, blok **Uren loggen (portaal)**) staan
twee paren vinkjes; ze zijn **combineerbaar** (van elk paar minstens één):

| Wie logt | |
|---|---|
| **Door ploegleider** (standaard) | de ploegbaas registreert voor de hele ploeg en bevestigt wie aanwezig was; zonder ploegbaas mag elk ploeglid dat |
| **Individueel** | elke medewerker registreert enkel zijn eigen uren (een eigen start/stop per werf, niet terwijl hij al meetelt in een lopende ploegregistratie) |

| Manier van loggen | |
|---|---|
| **Via start – stop** (standaard) | de knoppen Start uitvoering / Start afbraak en Stop |
| **Uren rechtstreeks ingeven** | knop **Uren ingeven**: dag, aantal uren (`7:30` of `7,5`), werksoort en — voor de ploegleider — voor wie; boekt meteen de urenstaatlijnen |

Mag iemand beide (ploeg én individueel), dan kiest hij bij het starten of
ingeven *Voor de ploeg* of *Enkel ikzelf*. Wie niets mag loggen, ziet wie de
uren registreert. Een medewerker zonder ploeg logt zoals voorheen (start –
stop voor de ploeg).

De registraties staan in de backend onder *Dakmeting → Urenregistraties* en
op de tab **Uitvoering** van het projectdashboard, samen met de
uitvoeringsverslagen (*Dakmeting → Uitvoeringsverslagen*). Annuleren van een
registratie verwijdert haar urenstaatlijnen.

## Welke segmenten zichtbaar zijn

Per medewerker, op het werknemersformulier (onder de ploeg), bepalen de
schakelaars **Segmenten op portaal** wat de medewerker van een werf ziet:
*Overzicht*, *Materialen*, *Plan*, *Uitvoeringsverslag* en
*Urenregistratie* (de start/stop- en ingeefknoppen en de uren op de werf).
Standaard staan ze allemaal aan; een verborgen segment wordt niet getoond en
ook de bijhorende acties (verslag indienen, uren loggen) worden geweigerd.

## Hoe ver vooruit de planning zichtbaar is

Per medewerker, op het werknemersformulier (tabblad Werk, onder de ploeg):
**Planning op het portaal** = *1 week*, *1 maand* of *Alles* (standaard).
Werkblokken die later beginnen dan vandaag + die termijn staan niet bij de
werkdagen van een werf, tellen niet mee voor "Gepland" en "volgende
werkdag", en een werf die de medewerker enkel via zo'n blok zou zien,
verschijnt pas wanneer het blok binnen de termijn valt. Wat voorbij is of
vandaag loopt blijft zichtbaar; werven van de eigen ploeg ook.

## Technisch

* Afhankelijkheden: `tectora_roof`, `portal`, `hr_timesheet`.
* De controller (`controllers/portal.py`) zoekt de medewerker achter de
  ingelogde gebruiker en toont enkel de projecten uit
  `tectora.roof.project._tectora_portal_domain()`. Daarna wordt met `sudo`
  gelezen en geschreven, zoals de standaard portaalcontrollers met hun
  toegangstokens: de portaalgroep krijgt geen rechten op de dakmodellen.
* Foto's zijn `ir.attachment`-records op het verslag en worden via
  `/my/werven/<id>/foto/<attachment>` geserveerd na dezelfde controle.
* Routes: `/my/werven`, `/my/werven/<id>?tab=overview|materials|plan|report`,
  `POST …/uren/start`, `POST …/uren/<timer>/stop`, `POST …/verslag`,
  `…/pdf/meetblad`, `…/pdf/werfblad`.
