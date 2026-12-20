---
id: article_go_live_plan
title: Go-liveplan Tectora
category: category_golive
audience: audience_keyuser, audience_all
summary: Wat er wanneer moet gebeuren, door wie, en wanneer we beslissen om live te gaan.
locked: 1
---

Dit plan beschrijft hoe Tectora het platform (Odoo 20 met de Tectora-modules)
klaarmaakt voor de go-live. Het is geschreven als werkdocument: elke taak heeft
een eigenaar, een deadline en een criterium waaraan je ziet dat ze af is.

> **Voorgestelde go-livedatum: maandag 1 februari 2027.** Alle data hieronder
> zijn daarvan afgeleid en staan ook als "G − x weken". Verschuift de datum,
> dan schuift alles mee. De datum is een voorstel: de stuurgroep legt hem vast
> op de kick-off (taak 0.1).

## 1. Wat betekent "live"

Vanaf de go-livedatum geldt:

1. Elke **nieuwe aanvraag** komt in de CRM van Odoo, nergens anders.
2. Elke **nieuwe offerte** wordt in Odoo gemaakt (uit een sjabloon of uit de
   dakmeting). Het oude systeem (Simpla) is alleen nog **leesbaar**.
3. Elke **bevestigde order** krijgt zijn project, taken, bestellijst en
   planning in Odoo.
4. De **ploegen** zien hun werven op het medewerkersportaal en registreren
   daar hun uren en het uitvoeringsverslag.
5. **Facturen** vertrekken uit Odoo (via Peppol waar dat verplicht is).

Wat op de go-livedag nog in het oude systeem loopt (lopende offertes, lopende
werven), is vooraf overgezet met de offerte-import. Facturen die vóór de
go-live in het oude systeem gemaakt zijn, blijven daar.

## 2. Wie doet wat

| Rol | Wie (in te vullen) | Verantwoordelijk voor |
|---|---|---|
| **Projecteigenaar** | zaakvoerder Tectora | beslissingen, go/no-go, prioriteiten |
| **Projectleider go-live** | 1 persoon bij Tectora | dit plan opvolgen, wekelijkse stand van zaken, aanspreekpunt Data Forge |
| **Key user verkoop** | | CRM, offertesjablonen, kop- en voetteksten, klantportaal |
| **Key user calculatie** | | dakmeting, productcatalogus, prijzen, stuklijsten |
| **Key user projecten en planning** | | projectfases, taaksjablonen, ploegen, planning |
| **Key user aankoop en magazijn** | | leveranciers, logistieke routes, bestellijst, beginvoorraad |
| **Key user administratie** | | facturatie, btw, Peppol, betalingen, gebruikers |
| **Ploegbazen** | | medewerkersportaal testen, eigen ploeg opleiden |
| **Data Forge** | | techniek, installatie, imports, opleiding van de key users, hypercare |

Eén persoon kan meerdere rollen opnemen. Belangrijk is dat **elk domein
precies één key user** heeft: die test, beslist over de inrichting van zijn
domein en is na de go-live het eerste aanspreekpunt voor collega's.

**Overleg**: elke maandag 30 minuten stand van zaken (projectleider go-live,
key users, Data Forge). Open punten staan op één lijst, met eigenaar en datum.

## 3. Kalender

| Fase | Periode | G − | Resultaat |
|---|---|---|---|
| **0. Kick-off** | 16 – 18 dec 2026 | 6 wk | datum, rollen en scope liggen vast |
| **1. Inrichting en stamgegevens** | 21 dec – 8 jan | 6 – 3 wk | staging is volledig ingericht met echte gegevens |
| **2. Testen en opleiden** | 11 – 22 jan | 3 – 1 wk | alle testscenario's geslaagd, iedereen opgeleid |
| **3. Generale repetitie en cutover** | 25 – 31 jan | 1 wk | live-omgeving klaar, laatste import gedraaid |
| **Go/no-go** | do 28 jan, 16 u | | beslissing aan de hand van de criteria in deel 6 |
| **Go-live** | ma 1 feb 2027 | G | iedereen werkt in Odoo |
| **4. Hypercare** | 1 – 26 feb | G + 4 wk | dagelijkse opvolging, daarna normale ondersteuning |

De periode 24 december – 3 januari telt als halve capaciteit. Daarom ligt het
zwaartepunt van fase 1 op het werk dat de key users alleen kunnen doen
(gegevens nakijken), en dat van fase 2 volledig in januari.

## 4. Taken per fase

### Fase 0 — Kick-off (G − 6 weken)

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| 0.1 | Go-livedatum en scope (deel 1) bevestigen | projecteigenaar | datum staat in ieders agenda |
| 0.2 | Rollen uit deel 2 invullen met namen | projecteigenaar | tabel ingevuld, key users weten het |
| 0.3 | Lijst van alle gebruikers: naam, e-mail, rol, kantoor of portaal | key user administratie | lijst bezorgd aan Data Forge |
| 0.4 | Toegang tot staging voor alle key users | Data Forge | elke key user is één keer ingelogd |
| 0.5 | Module Kennisplatform installeren op staging | Data Forge | *Tectora Kennisplatform* staat in de app Kennis |

### Fase 1 — Inrichting en stamgegevens (G − 6 tot G − 3 weken)

Alles gebeurt eerst op **staging**. Wat daar goedgekeurd is, zet Data Forge in
fase 3 over naar live.

**A. Platform (Data Forge)**

| # | Taak | Klaar als |
|---|---|---|
| A1 | Live-instantie Odoo 20 Enterprise op Cloudpepper, met dagelijkse back-up | instantie bereikbaar op het definitieve adres; een back-up is teruggezet als test |
| A2 | Modules installeren in de juiste volgorde: standaardapps, Tectora-modules, daarna met de hand `tectora_roof_planning`, `tectora_contact_type` en `tectora_knowledge` | alle modules "Geïnstalleerd", serverlog zonder fouten |
| A3 | **Projectplanner (Gantt) nakijken op Enterprise**: per ploeg, per medewerker, per project; knippen, verslepen, dubbele boekingen, weerbericht | testscenario T6 geslaagd. Dit onderdeel kon niet op de ontwikkelomgeving getest worden en krijgt daarom een eigen controle |
| A4 | **Pdf-afdruk nakijken** (wkhtmltopdf): offerte in de vijf stijlen met kop- en voetteksten, meetblad, werfblad, logistieke lijsten, inkooporder, factuur | elke pdf is afgedrukt en goedgekeurd door de key user verkoop |
| A5 | Uitgaande e-mail: eigen domein, SPF en DKIM, afzenderadressen per type document | offerte en factuur komen aan in Gmail en Outlook, niet in spam |
| A6 | Google Maps-sleutel (Geocoding en Static Maps) voor het satellietbeeld | "Satellietbeeld ophalen" werkt op een echt werfadres |
| A7 | Online ondertekenen (en eventueel betalen) aanzetten in Verkoop | een klant kan een offerte ondertekenen op het klantportaal |
| A8 | Peppol activeren voor uitgaande en inkomende facturen | testfactuur verstuurd en ontvangen |
| A9 | Afsluiten van een werf: de status *Afgerond* van het dakproject is vandaag niet in te stellen vanuit het scherm. Beslissen hoe een werf gesloten wordt (knop, of automatisch na de laatste fase en betaling) | een afgewerkte testwerf staat onder *Afgerond* in het projectoverzicht |

**B. Bedrijfsinstellingen**

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| B1 | Bedrijfsgegevens, logo, bankrekening, btw-nummer | administratie | staan juist op een afgedrukte offerte |
| B2 | Documentlay-out kiezen (Tectora Briefpapier, kleurschema) | verkoop | pdf goedgekeurd (zie A4) |
| B3 | Btw: 21 %, 6 % (renovatie, woning ouder dan 10 jaar) en 0 % medecontractant, met de fiscale posities en de verplichte vermeldingen | administratie + boekhouder | drie testoffertes tonen de juiste btw en vermelding |
| B4 | Betalingsvoorwaarden en voorschotregeling (bv. 30 % bij bestelling) | administratie | staan op de offertesjablonen |
| B5 | Gebruikers aanmaken met de juiste rechten; tweestapsverificatie voor wie bij facturatie of instellingen kan | administratie + Data Forge | elke gebruiker is ingelogd en ziet alleen zijn apps |
| B6 | Contacttypes toekennen aan de klanten (particulier, bouwonderneming, architect, syndicus, ...) | verkoop | steekproef van 20 klanten klopt |

**C. Verkoop**

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| C1 | CRM-fases nalopen (Nieuw, Gekwalificeerd, Lopende offerte, Gewonnen) en redenen van verlies | verkoop | fases staan vast; iedereen gebruikt dezelfde betekenis |
| C2 | Verkoopteams, verkopers en labels (renovatie, nieuwbouw, herstelling) | verkoop | elke opportuniteit heeft een verkoper |
| C3 | Offertesjablonen nakijken: lijnen, optionele lijnen, geldigheid | verkoop + calculatie | de vijf meest gebruikte sjablonen geven een correcte offerte |
| C4 | Kop- en voetteksten van de offerte (voorblad, voorstelling, algemene voorwaarden) | verkoop | staan op elke nieuwe offerte, pdf goedgekeurd |
| C5 | Standaardtekst "Algemene nota's" en e-mailsjablonen (offerte, herinnering, orderbevestiging) | verkoop | teksten goedgekeurd door de zaakvoerder |

**D. Dakmeting, producten en stuklijsten**

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| D1 | Productcatalogus nakijken: categorieën, eenheden, leverancier per product | calculatie | geen producten in een verkeerde categorie in de steekproef van 50 |
| D2 | **Prijzen**: alle producten met het label *Prijs berekend* (verkoopprijs = kostprijs × 1,85) en *Prijs op aanvraag* nalopen | calculatie | elk verkoopproduct dat op een sjabloon staat heeft een bevestigde prijs |
| D3 | Stuklijsten van de werkposten nakijken (hoeveelheid materiaal per m², per m, per stuk) | calculatie | de 30 meest verkochte werkposten hebben een goedgekeurde stuklijst |
| D4 | Standaard dakopbouw (dampscherm, isolatie, dakbedekking) en de EPDM-marges in Instellingen › Tectora Dakmeting | calculatie | een nieuwe dakmeting stelt de juiste opbouw voor |
| D5 | Per productcategorie aanduiden waarvoor ze gebruikt kan worden (dakvlak, zijde, object) | calculatie | de productkiezer toont op elk element de juiste producten |
| D6 | Uren per eenheid (afbraak en opbouw) op de werkposten | calculatie + projectleiding | geschatte uitvoeringstijd op een testofferte is realistisch |

**E. Projecten, planning en ploegen**

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| E1 | Projectfases vastleggen (bv. Voorbereiding, Afbraak, Uitvoering, Oplevering, Facturatie) | projectleiding | fases staan in Project › Configuratie |
| E2 | Taaksjablonen per fase invullen of importeren uit de Excel-standaardlijst | projectleiding | een nieuw project krijgt automatisch de juiste taken |
| E3 | Medewerkers aanmaken (functie, afdeling, uurkost, werk-e-mail) | administratie | alle dakwerkers en bedienden staan erin |
| E4 | Ploegen samenstellen: ploegbaas, leden, hoe de uren gelogd worden | planning | elke dakwerker zit in een ploeg |
| E5 | Portaaltoegang geven aan ploegbazen en dakwerkers | planning | iedereen heeft zijn wachtwoord gekozen en ziet "Mijn werven" |
| E6 | Lopende werven inplannen in de projectplanner | planning | de planning van de eerste drie weken na go-live staat in Odoo |

**F. Aankoop en magazijn**

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| F1 | Leveranciers nakijken: adres, bestel-e-mail, betalingsvoorwaarden | aankoop | een testbestelling komt aan bij het juiste adres |
| F2 | Logistieke routes: wat gaat dropship naar de werf, wat naar het magazijn, wat uit voorraad | aankoop | elke grote productgroep heeft zijn standaardroute |
| F3 | Bestellijst-onderdelen (met "Bestellen" of "Stock eerst") invullen of importeren | aankoop | een nieuw project krijgt zijn bestellijst |
| F4 | **Beginvoorraad** tellen en ingeven (alleen wat je echt op voorraad opvolgt) | magazijn | voorraad in Odoo = telling van het weekend vóór go-live |

**G. Gegevens uit het oude systeem**

| # | Taak | Eigenaar | Klaar als |
|---|---|---|---|
| G1 | Export van offertes uit Simpla, **testrun** van de import op staging | Data Forge | verslag van de testrun zonder onbekende statussen |
| G2 | Import op staging en **steekproef**: 20 offertes vergelijken met het oude systeem (klant, bedragen, btw, secties, status) | verkoop | afwijkingen opgelijst en opgelost of aanvaard |
| G3 | Klanten ontdubbelen na de import | administratie | geen dubbele klanten in de steekproef |
| G4 | Lijst van lopende werven: project, ploeg, planning en wat al gefactureerd is | projectleiding | elke lopende werf heeft een project in Odoo met de juiste status |

### Fase 2 — Testen en opleiden (G − 3 tot G − 1 week)

**Testscenario's.** Elke key user doorloopt zijn scenario's op staging met
echte gegevens en tekent ze af. Een scenario is geslaagd als het **zonder hulp
van Data Forge** lukt.

| # | Scenario | Wie test |
|---|---|---|
| T1 | Van aanvraag tot verzonden offerte uit een sjabloon; klant ondertekent op het portaal | verkoop |
| T2 | Dakmeting: satellietbeeld, dak tekenen, schalen op één zijde, producten toewijzen, offerte maken | verkoop + calculatie |
| T3 | Stuklijst op maat op een offertelijn; kostprijs en marge kloppen | calculatie |
| T4 | Order bevestigen: project, taken, bestellijst en materiaallijst ontstaan | projectleiding |
| T5 | Materiaal: inkoop organiseren, inkooporders per leverancier, levering klaarzetten, ontvangst boeken | aankoop + magazijn |
| T6 | Planning: project inplannen op een ploeg, blok verplaatsen, dubbele boeking zien | planning |
| T7 | Portaal op smartphone: werf openen, start en stop, uitvoeringsverslag met foto | ploegbaas |
| T8 | Uren en kosten komen op het projectdashboard; marge klopt | projectleiding |
| T9 | Facturatie: voorschot, eindfactuur, creditnota, verzending via Peppol en e-mail, betaling afpunten | administratie |
| T10 | Meerwerk tijdens de werf: extra lijn, materiaal, facturatie | projectleiding + administratie |
| T11 | Geïmporteerde offerte uit het oude systeem heropenen, aanpassen, opnieuw versturen | verkoop |

Fouten komen op de openpuntenlijst met een **ernst**: *blokkerend* (zonder dit
geen go-live), *hinderlijk* (er bestaat een omweg) of *wens* (na go-live).

**Opleiding.** De key users zijn opgeleid in fase 1 door mee in te richten. In
fase 2 leiden zij hun collega's op, met het Kennisplatform als leidraad.

| Sessie | Voor wie | Duur | Inhoud (artikels in het Kennisplatform) |
|---|---|---|---|
| S1 Verkoop | verkopers | 2 × 2 u | CRM, afspraak, offerte maken en verzenden, klantportaal |
| S2 Dakmeting | verkopers, calculatie | 2 × 2 u | dakproject, opmeten, producten, van meting naar offerte, stuklijst |
| S3 Project en planning | projectleiders, planner | 2 u | projectdashboard, taken, planning |
| S4 Aankoop en magazijn | aankoper, magazijnier | 2 u | materiaallijst, inkoop organiseren, leveren, bestellijst |
| S5 Administratie | administratie | 2 u | facturatie, btw, Peppol, betalingen |
| S6 Werf | ploegbazen, dakwerkers | 1 u, op de smartphone | portaal, uren, uitvoeringsverslag |

Na elke sessie lezen de deelnemers de artikels van hun rol. De key user
tekent dat per deelnemer af op de opleidingslijst en bezorgt die aan de
projectleider go-live.

### Fase 3 — Generale repetitie en cutover (G − 1 week)

| Wanneer | Taak | Eigenaar |
|---|---|---|
| ma 25 jan | Goedgekeurde inrichting van staging naar live overzetten | Data Forge |
| di 26 jan | Generale repetitie op live: scenario's T1, T4, T7 en T9 met één testklant; testgegevens daarna verwijderen | key users |
| do 28 jan, 16 u | **Go/no-go** (deel 6) | projecteigenaar |
| vr 29 jan, 12 u | **Bevriezing**: geen nieuwe offertes of wijzigingen meer in het oude systeem | iedereen |
| vr 29 jan, namiddag | Laatste export uit Simpla; import op live (eerst testrun) | Data Forge |
| za 30 jan | Voorraad tellen en ingeven; steekproef van 20 geïmporteerde offertes; lopende werven inplannen | magazijn, verkoop, planning |
| zo 31 jan | Reserve. Back-up van live nemen. Oude systeem op alleen-lezen | Data Forge |
| ma 1 feb, 7 u | **Go-live**. Data Forge is de hele dag ter plaatse of rechtstreeks bereikbaar | iedereen |

**Terugvalscenario.** Loopt de import of de generale repetitie fout op een
blokkerend punt, dan blijft het oude systeem nog één week in gebruik en schuift
de go-live naar maandag 8 februari. Die beslissing valt ten laatste zondag
31 januari om 12 u, door de projecteigenaar.

### Fase 4 — Hypercare (G tot G + 4 weken)

| Wanneer | Wat |
|---|---|
| week 1, elke dag 8.15 u en 16.30 u | stand-up van 15 minuten: wat liep fout, wat is opgelost |
| week 1 | Data Forge antwoordt binnen het uur op blokkerende vragen |
| week 2 – 4 | stand-up op maandag en donderdag; antwoord binnen de werkdag |
| elke vrijdag | key users lopen hun controlelijst na (zie de operationele workflow, deel "Wekelijks") |
| vr 26 feb | evaluatie: openpuntenlijst leeg of ingepland, oude systeem definitief afgesloten, overdracht naar normale ondersteuning |

Tijdens hypercare komen er **geen nieuwe functies** bij. Alleen fouten en
blokkerende punten worden opgelost; wensen gaan op de lijst voor na 26 februari.

## 5. Kennisplatform en instructievideo's

Het Kennisplatform is de plaats waar elke medewerker terugvindt hoe iets moet.
Het staat in de standaard-app **Kennis** van Odoo, onder het artikel *Tectora
Kennisplatform*. De artikels voor de dakwerkers worden met hen gedeeld.

| # | Taak | Eigenaar | Deadline | Klaar als |
|---|---|---|---|---|
| K1 | Artikels nalezen en aanpassen aan de eigen afspraken van Tectora | elke key user voor zijn categorie | 8 jan | key user heeft elk artikel van zijn categorie goedgekeurd |
| K2 | Schermafbeeldingen vervangen waar de eigen inrichting afwijkt | key users | 15 jan | geen afbeelding toont iets wat de gebruiker niet terugvindt |
| K3 | Instructievideo's opnemen met voice-over (zie hieronder) | projectleider go-live + key users | 20 jan | de definitieve video staat in elk artikel, de opvolgtabel in *Instructievideo's opnemen* is bijgewerkt |
| K4 | Artikels voor de dakwerkers met hen delen (knop **Delen** op het artikel) | planning | 20 jan | ploegbaas opent ze op zijn smartphone |
| K5 | Leesopvolging: iedereen heeft de artikels van zijn rol gelezen (afgetekend op de opleidingslijst) | projectleider go-live | 28 jan | onderdeel van het go/no-go |

**Instructievideo's.** Bij elk artikel met een video staat het **videoscript**
(beeld, voice-over, tekst in beeld). Er zijn twee soorten:

* **Schermopname zonder stem** — al aanwezig bij de artikels waar dat
  vermeld staat. Ze zijn gemaakt op Odoo 20 met de demowerf "Familie Peeters"
  en tonen de stappen met de uitleg als tekst in beeld. Bruikbaar vanaf dag 1.
* **Definitieve video met voice-over** — op te nemen door Tectora op de eigen
  omgeving, zodat de eigen sjablonen, producten en huisstijl in beeld zijn.

Werkwijze voor de definitieve video's:

1. Zet de demowerf klaar op staging (zie het artikel *Instructievideo's
   opnemen*).
2. Neem per video het scherm op (1920 × 1080) terwijl je het script volgt.
3. Spreek de voice-over in (± 130 woorden per minuut) en monteer met
   openings- en eindkaart in de huisstijl.
4. Zet de video op het videokanaal van Tectora (niet publiek vindbaar) en plak
   de link in het veld **Video** van het artikel; zet de status op
   *Definitieve video*.

Volgorde van opnemen: eerst wat de meeste mensen op dag 1 nodig hebben.

| Prioriteit | Video's | Deadline |
|---|---|---|
| 1 | Het medewerkersportaal; CRM; Een offerte aanmaken; Een offerte verzenden | 13 jan |
| 2 | Een dak opmeten; Producten toewijzen; Van meting naar offerte; Projectbeheer; Projectplanning | 20 jan |
| 3 | Materiaal en inkoop; Stuklijst op maat; Offertesjablonen; Kop- en voetteksten; Klantportaal | G + 2 weken |

## 6. Go/no-go

De projecteigenaar beslist op donderdag 28 januari. **Go** als alle punten
hieronder "ja" zijn:

| # | Criterium | Wie bevestigt |
|---|---|---|
| 1 | Alle testscenario's T1 – T11 afgetekend; geen open **blokkerende** punten | key users |
| 2 | Projectplanner en pdf-afdruk goedgekeurd op Enterprise (A3, A4) | Data Forge + key users |
| 3 | E-mail en Peppol werken vanaf de live-omgeving (A5, A8) | administratie |
| 4 | Import van offertes op staging goedgekeurd met steekproef (G2) | verkoop |
| 5 | Prijzen en stuklijsten van de meest gebruikte werkposten goedgekeurd (D2, D3) | calculatie |
| 6 | Alle gebruikers ingelogd; alle dakwerkers hebben portaaltoegang (B5, E5) | administratie, planning |
| 7 | Opleidingen S1 – S6 gegeven; artikels per rol gelezen (K5) | projectleider go-live |
| 8 | Back-up en terugvalscenario getest (A1) | Data Forge |
| 9 | Planning van de eerste drie weken staat in Odoo (E6) | planning |

Is één punt "nee", dan is het **no-go**, tenzij de projecteigenaar het risico
schriftelijk aanvaardt met een omweg en een einddatum.

## 7. Risico's

| Risico | Gevolg | Maatregel |
|---|---|---|
| Kerstperiode: key users niet beschikbaar | fase 1 loopt uit | taken D en G (nakijkwerk) al starten vóór 24 dec; reserveweek (go-live 8 feb) |
| Projectplanner is nog niet op Enterprise getest | planning niet bruikbaar op dag 1 | A3 als eerste taak in fase 1; omweg: planning in de kalender van het project |
| Prijzen "Prijs berekend" niet nagekeken | offertes met foute marge | D2 is een go/no-go-criterium; sjablonen gebruiken alleen bevestigde prijzen |
| Geïmporteerde offertes wijken af (secties zijn een reconstructie) | foute offerte naar de klant | elke geïmporteerde offerte nakijken vóór ze opnieuw vertrekt (T11) |
| Dakwerkers loggen niet in | geen uren, geen verslagen | sessie S6 met de eigen smartphone; ploegbaas logt voor de hele ploeg |
| Nieuwe code zonder upgrade van de modules | instantie valt uit | na elke update de log nakijken; geen updates op live tijdens week 1 tenzij blokkerend |
| E-mails belanden in spam | klant ziet offerte niet | A5 testen naar Gmail en Outlook; verkoper belt na bij elke eerste offerte |

## 8. Afspraken tijdens het traject

* **Staging eerst.** Niets wordt op live ingericht dat niet op staging getest is.
* **Eén openpuntenlijst**, bijgehouden door de projectleider go-live.
* **Wijzigingen aan de software** vraagt alleen de key user van dat domein aan,
  met een ernst. Na 15 januari alleen nog blokkerende punten.
* **Het Kennisplatform is de waarheid**: verandert een werkwijze, dan past de
  key user eerst het artikel aan.
