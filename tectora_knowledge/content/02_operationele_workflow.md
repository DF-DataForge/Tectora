---
id: article_operational_workflow
title: De operationele workflow: van aanvraag tot factuur
category: category_workflow
audience: audience_all
summary: Wie doet wat, wanneer en in welk scherm, voor elke werf van eerste contact tot nazorg.
locked: 1
---

Elke werf doorloopt dezelfde negen stappen. Bij elke stap staat **wie** hem
uitvoert, **waar** in Odoo, wat het **resultaat** is en aan wie je
**overdraagt**. Wie zijn stap afwerkt, zet de status goed: de volgende in de
rij werkt vanuit zijn eigen overzicht en hoeft niets te vragen.

## Overzicht

| # | Stap | Wie | Waar in Odoo | Resultaat | Status |
|---|---|---|---|---|---|
| 1 | Aanvraag | verkoop of onthaal | CRM › Pijplijn | opportuniteit met klant, werfadres en volgende activiteit | CRM: *Nieuw* |
| 2 | Plaatsbezoek | verkoper | opportuniteit › afspraak; Dakmeting | afspraak in de agenda, dakproject met meting | CRM: *Gekwalificeerd*; dakproject: *Opgemeten* |
| 3 | Offerte | verkoper, calculatie | dakproject › **Offerte maken**, of opportuniteit › **Nieuwe offerte** | verzonden offerte | CRM: *Lopende offerte*; dakproject: *Offerte gemaakt* |
| 4 | Opvolging en akkoord | verkoper | offerte, klantportaal | ondertekende offerte, bevestigde order | CRM: *Gewonnen*; dakproject: *Order bevestigd* |
| 5 | Werfvoorbereiding | projectleider | projectdashboard › Taken, Werf | taken van de fase Voorbereiding afgevinkt, werfblad ingevuld | project: fase *Voorbereiding* |
| 6 | Materiaal | aankoop, magazijn | dakproject › **Inkoop organiseren**; projectdashboard › Bestellijst | inkooporders, leveringen op de werf of in het magazijn | bestellijst afgevinkt |
| 7 | Planning | planner | Project › Planning | werkblok op een ploeg; ploeg ziet de werf op het portaal | project: ingepland |
| 8 | Uitvoering | ploegbaas, dakwerkers | medewerkersportaal › Mijn werven | uren per medewerker, dagelijks uitvoeringsverslag met foto's | project: fase *Afbraak* / *Uitvoering* |
| 9 | Oplevering, facturatie en nazorg | projectleider, administratie | projectdashboard; order › **Factuur maken** | opleveringsverslag, factuur, betaling, alle taken afgevinkt | project: fase *Facturatie* afgerond |

## Stap 1 — Aanvraag

**Wie**: wie de telefoon opneemt of de mail leest. **Binnen**: dezelfde dag.

1. Open **CRM › Pijplijn** en maak een opportuniteit in de kolom *Nieuw*:
   titel (bv. "Renovatie plat dak Peeters"), klant, verwachte omzet.
2. Bestaat de klant nog niet, maak hem aan met **volledig adres**, telefoon,
   e-mail en het **contacttype** (particulier, bouwonderneming, architect,
   syndicus, ...). Het werfadres is het adres van de klant, tenzij je een
   ander leveradres ingeeft.
3. Noteer in *Notities* wat je weet: grootte van het dak, probleem, timing,
   hoe de klant bij Tectora kwam (veld *Bron*).
4. Plan een **activiteit** voor de volgende stap (bv. "Bellen voor
   plaatsbezoek", morgen) en wijs de **verkoper** toe.

**Regel**: een opportuniteit zonder geplande activiteit bestaat niet. Het
activiteitenoverzicht is de takenlijst van de verkoper.

**Overdracht**: de verkoper ziet de opportuniteit in zijn pijplijn en de
activiteit in zijn overzicht.

## Stap 2 — Plaatsbezoek en opmeting

**Wie**: verkoper. **Binnen**: afspraak binnen 2 werkdagen vastgelegd.

1. Klik op de opportuniteit op de knop **Afspraak** en plan het plaatsbezoek;
   de klant krijgt een uitnodiging per mail.
2. Sleep de opportuniteit naar *Gekwalificeerd*.
3. Klik **Dakproject maken**. Klant en adres worden overgenomen. Kies het
   projecttype (Renovatie of Nieuwbouw).
4. Voor of tijdens het bezoek: tab **Tekening** › wereldbol ›
   **Satellietbeeld ophalen**. Teken elk dakvlak over.
5. Ter plaatse: meet **één goed herkenbare zijde** en geef de lengte in op de
   tekening (rechtsklik op het lengtelabel). De hele tekening schaalt mee.
   Controleer een tweede zijde.
6. Voeg schoorstenen, koepels en afvoeren toe; noteer per vlak en per zijde
   de **originele staat** en de **toekomstige staat**; neem foto's en zet ze
   in de chatter van het dakproject.
7. Vul het tabblad **Werf** in zover je het al weet (bereikbaarheid, stelling,
   parkeren, afvoer).

**Zonder opmeting** (herstelling, dak met gekende maten): sla stap 3 – 6 over
en maak in stap 3 de offerte rechtstreeks uit een sjabloon.

**Overdracht**: het dakproject staat op *Opgemeten*; de verkoper (of
calculatie) maakt de offerte.

## Stap 3 — Offerte

**Wie**: verkoper; calculatie kijkt na boven een afgesproken bedrag.
**Binnen**: 3 werkdagen na het plaatsbezoek.

Er zijn twee wegen. Beide geven dezelfde soort offerte.

**A. Uit de dakmeting**

1. Wijs op de tekening de producten toe: klik op een dakvlak voor de
   **dakopbouw** (dampscherm, isolatie, dakbedekking), op een zijde voor de
   **randafwerking** (dakrand of aansluiting), op een object voor zijn product.
2. Vink op het tabblad **Offerte** de algemene werken en de verplichte
   veiligheidsvoorzieningen aan.
3. Klik **Offerte maken**. De offerte krijgt per dak de hoofdstukken
   *Afbouwwerken* en *Opbouwwerken* met de gemeten hoeveelheden.
4. Wijzigt de tekening nog, dan volgt de offerte. Is de offerte klaar voor de
   klant, klik **Zet offerte vast**: daarna verandert de meting de offerte
   niet meer.

**B. Uit een sjabloon**

1. Klik op de opportuniteit **Nieuwe offerte** en kies het
   **offertesjabloon**.
2. Vul de hoeveelheden in en schrap of voeg lijnen toe.

**Voor beide**

3. Controleer de **btw** (21 %, 6 % voor renovatie van een woning ouder dan
   10 jaar, medecontractant voor btw-plichtige klanten) via de fiscale positie.
4. Wijkt de opbouw af van de standaard, pas dan op de lijn de **stuklijst op
   maat** aan: zo kloppen kostprijs, marge en later de materiaallijst.
5. Controleer de marge. **Regel**: een offerte onder de afgesproken
   minimummarge gaat eerst langs de zaakvoerder.
6. Bekijk de pdf (**Voorbeeld**) met kop- en voetteksten.
7. Klik **Verzenden per e-mail**. De opportuniteit gaat naar *Lopende offerte*.
8. Plan een activiteit "Offerte opvolgen" op 5 werkdagen.

**Overdracht**: de klant krijgt de mail met de link naar zijn klantportaal.

## Stap 4 — Opvolging en akkoord

**Wie**: verkoper.

1. Bel de klant op de geplande dag. Noteer het gesprek in de chatter en plan
   de volgende activiteit.
2. Vraagt de klant een aanpassing: pas de offerte aan (of de tekening, als de
   offerte niet vastgezet is) en verstuur opnieuw.
3. De klant **ondertekent online** op het klantportaal. Een offerte die op
   papier of per mail goedgekeurd wordt: bewijs in de chatter en klik
   **Bevestigen**.
4. Bij bevestiging gebeurt automatisch:
   * de opportuniteit gaat naar *Gewonnen*, het dakproject naar *Order bevestigd*;
   * het **project** ontstaat (klant — gemeente) met de **taken** per fase en
     de **bestellijst**;
   * de **materiaallijst** wordt opgebouwd uit de stuklijsten.
5. Maak, als dat afgesproken is, de **voorschotfactuur** (zie stap 9) of geef
   het door aan administratie met een activiteit op de order.
6. Verloren? Klik **Verloren** en kies de **reden**. Die redenen zijn de
   basis voor de maandelijkse verkoopbespreking.

**Overdracht**: de projectleider ziet het nieuwe project in **Project ›
Projectoverzicht**. De verkoper zet in de chatter van het project wat met de
klant afgesproken is en niet op de offerte staat.

## Stap 5 — Werfvoorbereiding

**Wie**: projectleider. **Binnen**: gestart binnen 2 werkdagen na de order.

1. Open het **projectdashboard** en loop de taken van de fase
   *Voorbereiding* af (bv. startdatum afspreken met de klant, stelling of
   hoogwerker bestellen, parkeervergunning, werfblad nakijken).
2. Vul het **werfblad** aan op het dakproject (tab *Werf*): bereikbaarheid,
   transport, extra's, contactpersoon op de werf, instructies voor de ploeg.
   De ploeg leest dit op het portaal.

   ![Het tabblad Werf van het dakproject: het werfblad](../static/img/dak_werf_tab.png)
3. Controleer de **geschatte uitvoeringstijd** (uren afbraak en opbouw) en
   geef de gewenste periode door aan de planner (activiteit op het project).
4. Vink de taken af. Zijn alle taken van de fase af, dan is de mijlpaal
   bereikt en schuift het project naar de volgende fase.

**Overdracht**: aankoop start met de materiaallijst; de planner plant in.

## Stap 6 — Materiaal

**Wie**: aankoper en magazijnier. **Binnen**: besteld ten laatste 10 werkdagen
vóór de start (langer voor onderdelen met lange levertijd).

1. Open op het dakproject **Inkoop organiseren**. Elke kaart is een
   materiaal met leverancier, hoeveelheid en de vrije voorraad (groen, oranje,
   rood).
2. Beslis per kaart de **route** door te slepen:
   * *Dropship — levering op de werf*: de leverancier levert op het werfadres;
   * *Levering aan magazijn*: de bestelling komt in het magazijn;
   * *Uit voorraad — niet bestellen*: het ligt er al.
3. Klik **Inkooporders aanmaken**: één order per leverancier. Kijk na, vul de
   gewenste leverdatum in en **bevestig**; de leverancier krijgt de bestelling
   per mail.
4. Loop de **bestellijst** op het projectdashboard af voor de onderdelen die
   niet uit de stuklijst komen (bv. stelling, container, maatwerk): leverancier,
   besteldatum, verwachte levering; **Bestellen** maakt de offerteaanvraag.
5. Magazijn: boek elke **ontvangst** bij levering. Zet wat uit het magazijn
   naar de werf gaat klaar met **Levering klaarzetten** op het dakproject.
6. Komt er meerwerk bij, klik opnieuw **Levering klaarzetten**: alleen het
   verschil wordt klaargezet.

**Regel**: een werf wordt pas definitief ingepland als het materiaal met de
langste levertijd een bevestigde leverdatum heeft.

**Overdracht**: de planner ziet op het project dat de bestellijst afgevinkt is.

## Stap 7 — Planning

**Wie**: planner. **Wanneer**: elke donderdag de planning van de volgende week
definitief; dagelijks bijsturen.

1. Open **Project › Planning** (per ploeg). Plan het project in op een ploeg
   met de knop op het projectdashboard of door een blok te tekenen op de
   gantt.
2. Kijk naar de **geplande uren** tegenover de geschatte uitvoeringstijd, naar
   **dubbele boekingen** (rood) en naar het **weerbericht** op elk blok.
3. Verplaats of knip een blok bij regen, ziekte of vertraging in de levering.
4. De ploegleden zien de werf meteen op hun portaal onder **Mijn werven**.
5. Bevestig de startdatum aan de klant (mail vanuit het project, zodat hij in
   de chatter staat).

**Regel**: wat niet in de planner staat, wordt niet uitgevoerd. Ook een halve
dag herstelling krijgt een blok.

## Stap 8 — Uitvoering op de werf

**Wie**: ploegbaas en dakwerkers, op de smartphone via het medewerkersportaal.

1. 's Morgens: open **Mijn werven**, tik op de werf van vandaag. Lees het
   **Overzicht** (adres met route, contactpersoon, werfblad) en de
   **Materialen**.
2. Bij aankomst: **Start afbraak** of **Start uitvoering**.
3. Bij vertrek: **Stop**. Bevestig wie aanwezig was. De uren worden per
   medewerker op het project geboekt.
4. Elke dag: **Uitvoeringsverslag** — uitgevoerde werken, gebruikte
   materialen, opmerkingen, **foto's** (voor, tijdens, na).
5. Probleem, meerwerk of ontbrekend materiaal: bel de projectleider **en**
   schrijf het in het verslag.

**Projectleider, dagelijks**: lees de verslagen van de dag, kijk de uren na
tegenover de planning en vink de taken van de fase af.

**Meerwerk**: de projectleider voegt de lijn toe op de order (of maakt een
aparte offerte voor groot meerwerk), laat de klant akkoord gaan en zet het
materiaal klaar. Geen meerwerk zonder akkoord in de chatter.

## Stap 9 — Oplevering, facturatie en nazorg

**Wie**: projectleider (oplevering), administratie (facturatie).

1. **Oplevering** met de klant: loop de taken van de fase *Oplevering* af,
   foto's van het afgewerkte dak in het laatste uitvoeringsverslag, opmerkingen
   van de klant in de chatter.
2. De projectleider zet een activiteit "Klaar voor facturatie" op de order
   voor administratie. **Binnen**: 2 werkdagen na oplevering.
3. Administratie: open de order › **Factuur maken**. Het voorschot wordt
   verrekend. Controleer btw en vermeldingen, **bevestig** en **verzend**
   (Peppol voor btw-plichtige klanten, e-mail voor particulieren).
4. Punt de betaling af bij de bankverrichtingen. Volg vervallen facturen op
   met de herinneringen.
5. Projectleider: kijk op het **projectdashboard** de eindmarge na (omzet,
   uren, materiaal) en vink de laatste taken af. Zijn alle fases afgerond en
   is de factuur betaald, dan is de werf gesloten.
6. **Nazorg**: een klacht of garantie-aanvraag wordt een nieuwe opportuniteit
   met het label *Nazorg*, gekoppeld aan dezelfde klant, zodat de historiek
   samen blijft.

## Vaste ritmes

| Wanneer | Wie | Wat |
|---|---|---|
| Dagelijks, 's morgens | verkopers | activiteiten van vandaag afwerken; nieuwe opportuniteiten oppakken |
| Dagelijks, 's avonds | projectleiders | uitvoeringsverslagen en uren van de dag nakijken |
| Dagelijks | magazijn | ontvangsten boeken, leveringen voor morgen klaarzetten |
| Maandag | verkoop | pijplijn overlopen: elke lopende offerte heeft een activiteit |
| Dinsdag | aankoop | bestelbord: wat moet deze week besteld worden voor de werven van over 2 – 3 weken |
| Donderdag | planner + projectleiders | planning volgende week definitief |
| Vrijdag | administratie | te factureren orders, vervallen facturen, urenstaten van de week |
| Maandelijks | zaakvoerder + key users | marge per afgeronde werf, redenen van verloren offertes, levertermijnen |

## Wekelijkse controlelijst per key user

* **Verkoop**: geen opportuniteit zonder activiteit; geen verzonden offerte
  ouder dan 10 werkdagen zonder opvolging.
* **Projectleiding**: elk lopend project staat in de juiste fase; geen dag
  zonder uitvoeringsverslag op een werf in uitvoering.
* **Planning**: geen bevestigde order ouder dan een week zonder werkblok of
  reden; geen dubbele boekingen volgende week.
* **Aankoop**: geen werf die binnen 10 werkdagen start met rode kaarten op het
  bestelbord.
* **Administratie**: geen opgeleverde werf zonder factuur; urenstaten van de
  week volledig.

## Uitzonderingen

| Situatie | Wat doen |
|---|---|
| Klant wijzigt na ondertekening | wijziging als extra lijn of aparte offerte; akkoord van de klant in de chatter; materiaallijst en planning nakijken |
| Regen of vorst | planner verplaatst het blok; klant krijgt een mail vanuit het project |
| Materiaal niet geleverd | aankoper past de leverdatum aan op de inkooporder en verwittigt de planner |
| Vergeten te stoppen op het portaal | de registratie sluit zelf na 16 uur; de projectleider corrigeert de urenlijn |
| Fout op een factuur | creditnota vanuit de factuur, daarna een nieuwe factuur; nooit een bevestigde factuur aanpassen |
| Offerte uit het oude systeem | staat in Odoo met het oude nummer; kijk secties en lijnen na vóór je ze opnieuw verstuurt |
| Iets werkt niet in Odoo | meld het aan de key user van je domein, met een schermafbeelding; de key user beslist of het naar Data Forge gaat |
