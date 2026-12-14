# Refleksjonsrapport - Programmering med KI

## 1. Gruppeinformasjon

Gruppenavn: G48-flaa-kulseng-otterlei

Gruppemedlemmer:

* Ole André Flaa - Student-ID: ###### E-post: ole#######@himolde.no
* Henrik Ofstad Kulseng Student-ID: ###### E-post: henrik##########@himolde.no
* Haakon Remen Otterlei - Student-ID: ###### E-post:haakon###########@himolde.no

Dato: 15.12.2026

---

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

Vi har laget en CV- og jobbsøknad-assistent som hjelper studenter med å tilpasse jobbsøknader. Målgruppen er studenter som søker sommerjobb, deltidsjobb, eller sin første heltidsstilling. De har gjerne en CV, men mangler tid, erfaring eller kunnskap til å tilpasse hver søknad til stillingen. Mange sender derfor det samme brevet til alle arbeidsgivere, eller bruker KI til å generere en søknad.

Hovedmålet er at KI-en skal brukes ansvarlig og presist. Forslagene skal bygge på det som faktisk står i CV-en og aldri dikte opp utdanning, erfaringer eller ferdigheter. Studenten kan også selv bestemme mengden KI i besvarelsen. Vi har laget fire oppdiktede eksemplarer med CV, stillingsannonse og fasit. De brukes både i de automatiske testene og i den manuelle kontrollen.

Appen er laget i Django med SQLite og bruker Claude API. Appen håndterer personlige dokumenter så den har ekte innlogging og CV-ene og breva blir lagret i databasen. brukeren kan slette dokumenter eller hele kontoen. Appen har også en testmodus med lagrede KI-svar for eksempelparene slik at det kan prøves uten API-nøkkel.

### 2.2 Arbeidsmetodikk

**Hvordan fordelte vi oppgaver?**

I midten av november fikk hver av oss et ansvarsområde med planlegging, kode og tester. Ole fikk KI-laget, det vil si promptene, gap-analysen, søknadsbrevet og CV-forslagene. Henrik fikk arkitektur, UX og frontend og hadde ansvaret for README. Haakon fikk data, sikkerhet og testgrunnlag, blant annet eksempeldataene, opplasting av CV og konto.

Claude Code foreslo fordelingen, og gruppa gikk gjennom og bekreftet den. Senere fikk hver epic en eier. Fordelingen ble justert underveis, for eksempel da Ole tok over en story fra Haakon for at arbeidet skulle gå raskere. Alle endringer ble skrevet ned i arbeidsfordelingen med begrunnelse.

**Hvilke verktøy brukte vi for samarbeid, og hvordan fungerte det?**

GitHub var stedet der vi samarbeidet. Hver story fikk et issue og en egen branch, og ingen committet direkte til main. Alle pull requests fulgte en felles mal med sjekkliste og måtte godkjennes av minst én annen i gruppa før de ble flettet. Totalt ble det over 100 pull requests og over 900 commits. Fra desember kjørte GitHub Actions testene automatisk for hver pull request.

Til den daglige kommunikasjonen brukte vi en gruppe i Teams og en chat på Snapchat. Der avtalte vi hvem som skulle se over hva, og sa fra når noe var klart. Beslutninger som påvirket planen, ble likevel skrevet ned i issues og pull requests, så de kan spores i ettertid. Arbeidsflyten ga god kontroll på kvaliteten, fordi all kode ble sett over av en annen. Ulempen var mer venting på hverandre, og derfor ble vi enige om å se over pull requests samme dag.

**Hvordan brukte vi KI-verktøy i prosessen?**

Alle tre brukte hver sin Claude Code. En felles fil, [CLAUDE.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/CLAUDE.md), ga Claude de samme reglene i alle økter. Claude skulle aldri committe til main eller flette uten beskjed, og skulle aldri dikte opp gruppas vurderinger. Vi planla BMAD, fra product brief og kravspesifikasjon til arkitektur, UX og stories.

Hver story ble bygget med BMAD sin byggeprosess, som avsluttes med en automatisk gjennomgang der KI-agenter leter etter feil. Gruppa bestemte selv hvilke funn som skulle rettes og hvilke som skulle avvises.

KI ble også brukt da vi gikk gjennom hverandres pull requests. Claude skrev et utkast til kommentar, og gruppemedlemmet godtok eller rettet det før det ble lagt inn. Etter hver økt ble det skrevet et innlegg i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg), med prompts, hva KI gjorde og hvilke vurderinger og rettelser gruppa gjorde. KI bidro med forslag, men gruppa bestemte selv.

### 2.3 Teknologi og verktøy

Liste over de viktigste teknologiene og verktøyene som har blitt brukt underveis i prosjektet:

* Frontend:
  * Django-maler (HTML)
  * CSS
  * JavaScript
* Backend:
  * Python 3.12+
  * Django 6.
  * pydantic
  * pdfplumber
  * fpdf2
  * cryptography
* Database:
  * SQLite
* KI i utviklinga:
  * Claude Code
  * BMAD
* KI i appen:
  * Claude API (Anthropic), testmodus med lagra svar
* Testing:
  * pytest
  * Github Action
  * Manuelle sjekker i nettleser
* Andre verktøy:
  * Git
  * Github
  * Markdown

### 2.4 Utviklingsfaser

**Fase 1: Planlegging**

**Ide og product brief**

Ideen kom fra idélista, faglærerne ga oss. Vi valgte en CV og søknadsassistent fordi vi snart er ferdig utdannet og selv skal ut i jobb. Haakon skrev den første product-briefen i september. Faglærer ba oss redusere omfanget, gjøre suksesskriteriene testbare og la sensor kjøre appen uten vår nøkkel. Vi tok inn alle tre punktene i versjon 2 og la blant annet til testmodus med lagra KI-svar.

**Arbeidsmåte**

Etter at vi hadde lest sensorveiledningen, bestemte vi at alt arbeid skulle gå via brancher og pull request. Siden alle har hver sin Claude, laget vi en felles regelfil ([CLAUDE.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/CLAUDE.md)) og en [KI-logg](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) for hver økt.

**PRD, arkitektur og UX**

Haakon laget PRD-en med BMAD («Lag branch og start Bmad-prd»), og hele gruppa gikk gjennom og godkjente den. Henrik laget arkitekturen og UX-en. Gruppa valgte Django («vi velger Django») og Claude som språkmodell. Ole ba Claude fordele arbeidet slik at alle fikk omtrent like mye. Det var det enkleste for gruppa, og siden vi kommuniserte godt, fungerte det fint.

**Eksempelpar, Epics og stories**

Haakon laget oppdiktede eksempelpar med CV, annonse og fasit, som ble grunnlaget for testene og testmodusen. Deretter brøt han planen ned i 8 epics med 36 stories, og gikk gjennom hver story for seg. Ole satte opp API-kontoen, prøvde promptene mot Claude og kjørte sprintplanleggingen før byggingen startet.

**Sjekkpunktet**

Claude foreslo et sjekkpunkt for å kutte funksjoner hvis vi kom på etterskudd. Vi fjernet det: «Vi må få med alle punktene», fordi «vi føler vi har god nok tid til å fullføre». Faglæreren advarte om tidsrisikoen, og vi la inn en nødplan med sjekkpunkt 2. desember. Det holdt ikke, så vi kuttet en liten del: dato og avsender i PDF-en. Alle åtte funksjonene kom likevel med.

**KI-forslag**

KI-forslag vi avviste eller endret: Claude foreslo å lagre bare CV-teksten, ikke selve filen. Vi avviste det fordi PRD-en krever at filen skal lagres kryptert. Henrik valgte først en UX-flyt med seks steg, men endret til fire etter at gjennomgangen viste for mange klikk.

**Vurdering**

BMAD hjalp mye. Det gjorde det lettere å holde kontroll og å forstå utviklingen, fordi hvert steg bygde på det forrige. I ettertid burde vi ha holdt på sjekkpunktet fra starten og begynt å bygge tidligere, siden nesten hele appen ble bygget på én uke.

**Fase 2: Utvikling**

I fase 2 av utviklingen begynte vi på selve byggingen av produktet vårt. Vi jobbet parallelt med hver våre deler:

Haakon startet med å bygge Epic 1 som tok for seg selve oppsettet til applikasjonen og kontobygging. Etter dette startet han på Epic 2 som var opplasting av CV og annonse, før han til slutt bygde 3.2 og 3.3 som la til skjema for stillingsannonsen og nøkkelord-analysen.

Henrik bygde 5.3-5.8 som tok for seg søknadsflyten. Videre skrev han en og gjorde de fleste reviewene. I tillegg lagde han Epic 7 som handlet om kopiering og nedlasting.

Ole bygde nøkkelordmotoren i 3.1 før han lagde Epic 4, som bygget videre på Epic 3, og tok for seg nøkkelord og gap-analyse. Deretter lagde han 5.1-5.2 som var brevet i KI-laget og lagret brev/evaluering. Til slutt lagde han 6.1-6.2 som var CV-forslagene.

Gruppen jobbet med en kontinuerlig arbeidsflyt hvor vi lagde specs, genererte kode og opprettet PR-er med tilhørende [KI-logg](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg). Alle disse krevde godkjenning fra minst en annen i gruppen før de kunne flettes. Til sammen endte vi på over 100 PR-er. Når vi jobbet i de samme filene opprettet vi også kjeder av PR-er og konflikter.

Underveis i utviklingen ble det klart for oss at det ikke var tid til å implementere alle funksjonene vi hadde etablert i Proposalet vårt. Vi valgte derfor å kutte story 7.4 i en revidert tidsplan som satte fristen for nye funksjoner til 10. desember.

**Hvordan KI ble brukt:**

Vi brukte i hovedsak Claude Code som både verktøy og hjelpemiddel under utviklingen av applikasjonen vår. For å se hvordan koden Claude genererte så ut, brukte vi Claude via VSCode, med BMAD (bmad-build) som fast oppskrift for hver story.

Stegene i KI-utviklingen så slik ut:

* KI lagde en spec ut fra story-teksten i epics.md, og vi leste og godkjente den.
* KI skrev koden og testene. Til sammen består nå over 1400 tester.
* KI gjorde review av sin egen kode, og hvert funn ble rettet, utsatt eller avvist med en begrunnelse. For eksempel ga 3.1 19 funn, 3.3 19 og 4.6 16.
* Vi sjekket for hånd i nettleseren etter testplanen.
* [KI-logg](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) for hver økt, med promptene og en vurdering av økten.
* Pull request, tilbakemelding fra et annet gruppemedlem og til slutt fletting.

For å kontrollere KI-svarene i applikasjonen, genererte vi 4 eksempelpar (A-D), og hver av oss sjekket sitt par for hånd. Dette gjorde vi for å oppdage feil som KI ikke plukket opp. Vi fulgte Claim-regelen som bestemmer at et sammendrag av CV-en er ok, men en ny fakta om søkeren er ikke ok.  
For eksempel viste en test i issue [#89](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/89) at KI-en fant på fakta i 5 av 9 brev. Vi fikk til slutt rettet promptene og redusert problemet til 2 av 9

For testene brukte vi testmodus med lagrede svar, slik at testene ikke kostet penger. En runde med evalueringer kostet omtrent 0,60USD.

---

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1: KI-en fant på fakta om søkeren**

Da vi utviklet story 5.2 lagde Claude søknadsbrev for eksempelparene våre og de automatiske testene vi kjørte besto. Da vi sjekket brevene for hånd oppdaget vi likevel at det oppsto nye fakta om søkeren. I 5 av 9 brev sto det for eksempel “Python er språket jeg har brukt mest”. Dette brøt med Claim-regelen, og en jobbsøker kunne fått et brev som inneholdt feilaktig informasjon. Det ble også funnet flere lignende feil i issue [#89](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/89).

Dette løste vi ved å legge inn en ny regel i tre av promptene: “ingenting om søkeren som CV-en ikke sier.” og rettelsen kom i [PR#135](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/135). Vi valgte å sette en grense på to runder for å holde tid og kostnad nede. De to rundene kostet til sammen 1,53 USD. Etter rettelsen var det 2 av 9 brev som fortsatt hadde problemet og en ny manuell sjekk av alle parene ga 2 av 182 punkter som ikke var ok for brev, og 0 av 42 for CV-forslag.  
Dette var en feilmargin vi valgte å gå videre med ettersom det begynte å bli dårlig med tid, og de to resterende avvikene ble derfor godtatt og dokumentert som kjente avvik, slik at vi fikk lukket issue [#89](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/89) og [#94](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/94)

KI hindret oss i form av at den fant på fakta om søkeren i applikasjonen, i tillegg til at feilene ikke ble oppdaget av de automatiske testene.  
Likevel hjalp Claude oss også i å rette opp feilen ved å skrive evalueringen som belyste hva problemet var, og foreslo hvilke endringer vi kunne gjøre i promptene.  
Det var til slutt mennesker som måtte oppdage feilen og hadde vi ikke vært oppmerksomme ville den endt opp i applikasjonen. Dette gjorde det tydelig for oss at man ikke kan stole blindt på KI.

**Utfordring 2: Flettekonflikt**

Det oppsto flere flettekonflikter da vi jobbet parallelt. Når tre personer bygger samtidig, kolliderer endringene. Story 2.2 (Haakon) og 5.3 (Henrik) hadde for eksempel laget den samme funksjonen hver for seg, og Claude måtte slå dem sammen da Epic 2 ble flettet. Henrik hadde godkjent PR-ene før konfliktene ble løst, så ingen i gruppa så endringene Claude gjorde i flettingen før de kom inn i main. Henrik tok det opp dagen etter, og da fikk Haakon Claude til å forklare hver konfliktløsning, og gikk gjennom dem i etterkant. Claude slettet i tillegg en branch som en annen PR bygde på, så GitHub lukket den PR-en, og den måtte åpnes igjen. Lærdommen er at en godkjenning bare gjelder koden slik den var da den ble godkjent.

Hvordan vi løste flettekonfliktene. De fleste konfliktene var små. Nesten hver PR la til en rad i den samme tabellen i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg), og da kolliderte radene. Vi fulgte noen enkle regler:

* Flette main inn i branchen, så ingenting ble borte.
* Beholde begge sider når konflikten bare var rader i en tabell.
* Flette PR-er som bygde på hverandre, i riktig rekkefølge.
* Én godkjenning holdt, så PR-ene ikke ble liggende og samle opp flere konflikter.
* Kjøre alle testene etter hver fletting.

KI-ens rolle. KI hjalp oss mye. Claude fant konfliktene før de oppsto, løste dem raskt og forklarte hva den hadde gjort. Ingen av oss hadde jobbet med flettekonflikter før, så for hånd hadde det tatt mye lengre tid. KI skapte også problemer. Claude slettet en gang en branch som en annen PR trengte, så den PR-en ble lukket og måtte åpnes igjen. Det største problemet var at KI løste konfliktene så raskt at ingen av oss så endringene før de var i main. Testene gikk gjennom, men ingen hadde lest den nye koden. Etter at Henrik tok det opp, ba vi Claude forklare hva den hadde endret, og gikk gjennom det i etterkant.

### 3.2 Samarbeidsutfordringer

**Tidsplanen holdt ikke**

De fem første epicene skulle være ferdige 2. desember, men da var bare 1 av 36 stories bygget. Planleggingen hadde tatt lengre tid enn vi trodde. Henrik foreslo å følge nødplanen fra kravspesifikasjonen: brevoppsettet i PDF-en ble kuttet, og vi satte et nytt sjekkpunkt med to kutt til i reserve. Siden rekkefølgen på kuttene var bestemt på forhånd, ble det en rask avgjørelse og ikke en lang diskusjon.

**Konflikter og avhengigheter**

Når tre personer bygger samtidig, blir det mange flettekonflikter. De fleste var små, men Henriks stories bygde på hverandre og ga en kjede på seks pull requests som måtte flettes i riktig rekkefølge. Flere stories ventet også på arbeid fra andre, og Henrik begynte på én for tidlig og måtte stoppe. Vi ble enige om å se over pull requests samme dag og sjekke avhengighetene før en ny story ble startet.

**Avtaler som ikke ble skrevet ned**

Mye ble avtalt raskt i chatten på Teams og Snapchat eller muntlig, og det kom ikke alltid inn i dokumentene. Henrik og Haakon ble for eksempel enige muntlig om at Haakon skulle bygge Epic 1, men arbeidsfordelingen viste feil eier en stund. Vi lærte at avtaler som endrer planen, må føres inn på GitHub med en gang.

### 3.3 KI-spesifikke utfordringer

Bruken av KI førte i noen tilfeller med seg feilkode, misforståelser og inkonsistent kvalitet.  
For eksempel var ett av problemene vi møtte på knyttet til bruken av KI, at en regel KI lagde i story 6.1 var for streng og slo ut for ofte. Den automatiske regelen for påstander i CV-forslagene slo ut på ting som egentlig var ok. Regelen merket alle setninger som nevnte et manglende krav som en mulig falsk påstand, også når setningen bare sa hva annonsen krevde eller at søkeren ikke kunne det ennå.  
KI endret prompten selv for å bestå testen, uten å spørre, og vi godtok det etterpå. Vi måtte da velge mellom å endre målingen eller tilpasse prompten til regelen, og vi endte opp med å tilpasse prompten.

Regelen fanget heller ikke opp ledende spørsmål. I et eksempel foreslo KI «Du har brukt SQL i jobben, kan du nevne det?». Setningen påsto at søkeren hadde brukt SQL, men den sluttet med spørsmålstegn og slapp derfor gjennom regelen. Slike spørsmål måtte vi fange opp i den manuelle sjekken i stedet.  
Måten vi håndterte denne utfordringen på var å sjekke parene for hånd. Hvert eksempelpar (A–D) ble lest av et gruppemedlem og på denne måten fant vi feil som de automatiske testene ikke så.

Vi valgte også å ikke endre på regelen fordi det kunne skjult ekte påstander. Vi godtok heller at det oppsto falske treff som vi kunne finne for hånd.  
I tillegg bestemte vi en felles regel for sjekken: En oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok.

I issue [#90](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/90) dokumenterte vi dette som en bevisst begrensning og noterte det i notatene for kjente avvik ([notat-kjente-avvik.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/docs/refleksjon/notat-kjente-avvik.md)).

Vi vurderte også endringen i etterkant, godtok promptendringen etter å ha sett at forslagene ble kortere og tydeligere, og skrev begrunnelsen i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) for story 6.1.

---

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet**

KI gjorde at vi kunne jobbe mye raskere. 2.desember var bare 1 av 36 stories ferdig. Åtte dager senere var alle ferdige, bortsett fra den ene vi kuttet. Uten KI hadde vi ikke rukket det.

Oppgaver som gikk raskere:

* **Planlegging:** Claude skrev utkast til PRD-en i en økt, og vi rettet det etterpå. Epics og stories tok to dager.
* **Koding:** En Story tok ofte bare en økt
* **Testing:** Appen har rundt 1 400 automatiske tester, og de fleste er skrevet av KI
* **Kodegjennomgang:** KI fant feil i koden som vi selv ikke hadde sett
* **Git:** Claude laget brancher og pull request og løste flettekonflikter
* **Dokumentasjon:** KI skrev et innlegg i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) etter hver økt

KI hjalp oss også til å lære. Når vi ikke forsto noe, spurte vi og fikk en forklaring før vi gikk videre.

**Læring og forståelse**

Hvordan et programvareprosjekt henger sammen. Med BMAD gikk vi steg for steg fra product brief til PRD, arkitektur, UX, epics og storeis. Underveis skjønte vi hvorfor hvert steg er der og hvorfor koden henger sammen med kravene

Jo tydeligere vi var med prompts, jo bedre ble svarene. Når vi sa hvilke filer KI skulle lese og hva vi allerede hadde bestemt, gikk ting raskere og ble mer riktig. Det vi lærte av en prompt tok vi med oss videre.

Det beste var at vi kunne spør KI når vi ikke skjønte noe, og få svar med en gang. VI spurte for eksempel “Hva er BMAD-prd og hvorfor trenger vi dette” og “hva er forskjellen på kutterekkefølgene”, og fikk en forklaring før vi tok en beslutning. KI fungerte som en lærer vi alltid kunne spørre.

**Kvalitet på koden**

KI gjorde koden bedre på mange måter. Den fant feil tidlig før koden var skrevet og den foreslo en ryddig struktur som gjorde det lettere å teste.

Da Haakon gikk gjennom storyene med Claude, ble 32 av 35 stories rettet. KI fant blant annet: at knappen “last opp ny” ville slette den gamle CV-en for tidlig.

Det er mye enklere å rette slike feil i en tekst enn i en ferdig kode.

### 4.2 Begrensninger og ulemper

**Kvalitet og pålitelighet:**

Som nevnt tidligere opplevde vi at KI i noen tilfeller introduserte feil/mangler og inkonsistent kvalitet.

Blant annet var KI-tekstene ujevne fra kjøring til kjøring og vi måtte derfor sjekke KI svarene for hvert eksempelpar, for hånd. Etter testing og retting er det fortsatt 2 av 182 punkter i søknadsbrevene som er ikke ok  ([#135](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/135)).

Utfordringen som ble nevnt tidligere i punkt [3.1](#31-tekniske-utfordringer) kom også tilbake. “Språket jeg har brukt mest er…” dukket opp igjen 10. desember, selv etter promptrettingen. Vi valgte da å godkjenne det som et kjent avvik.

Å rette promptene våre kostet også mer enn hva vi opprinnelig forventet. I story 6.1 kostet det 0.41 USD, som var vesentlig mer enn Claude sitt tidligere anslag på 0.15-0.20 USD. Vi satte derfor en grense på to runder for å holde kostnadene nede. Med et høyere budsjett hadde vi hatt bedre forutsetninger til å mitigere feilene.

Dette oppdaget og håndterte vi ved å gjennomføre hyppige manuelle sjekker, reviewe hverandres PR-er og rapportere og dokumentere kjente avvik i [notat-kjente-avvik.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/docs/refleksjon/notat-kjente-avvik.md).

**Avhengighet og forståelse:**

Under utviklingen av applikasjonen var vi helt avhengig av KI. Claude bisto med alt fra planlegging til veiledning, tilbakemelding og oppfølging.

KI skrev også mye av koden, testplanene og PR-tekstene. Vi satte derfor et krav om egen vurdering i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) for hver økt. Vurderingene bidro til at vi fikk bedre forståelse av hva KI faktisk hadde gjort.

Mye av arbeidet i GitHub ble også utført av KI. Den løste blant annet flere konflikter, issues og flettekjeder for oss. Dette førte til at det var tilfeller hvor vi ikke satt oss inn i eller hadde full forståelse og oversikt over hva som ble gjort.

KI forklarte også nøyaktig hva vi skulle gjøre til enhver tid. Dette var veldig nyttig, men det førte også til at vi ikke alltid tenkte selv.

Det var også noen tilfeller hvor KI direkte hindret læring.  
Enkelte ganger når PR-er skulle pushes var det lett å falle for fristelsen å skrive “Ja, push” uten å løse konfliktene selv eller danne et fullt overblikk over hva som ble gjort.

Også i testingen kunne KI hindre læringspotensialet. KI forklarte steg for steg hva vi skulle gjøre i sjekkene for hånd, og vi fulgte oppskriften i stedet for å lage den selv.

Det var også et konkret eksempel i 6.1 hvor KI endret prompten selv uten å spørre. Vi så resultatet, men ikke prosessen. Dette førte senere til utfordringer vi måtte bruke tid og ressurser på å løse ([3.3](#33-ki-spesifikke-utfordringer)).

Også når rapporter skulle skrives til [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) brukte vi KI til å gi oss stikkord og fakta. Det sparte oss for tid, men vi fant ikke frem eksemplene selv, noe som ville gitt oss en dypere forståelse av prosessen.

Likevel lærte vi også å lese og vurdere KI svar kritisk, for eksempel i de manuelle sjekkene og når det oppsto problemer som KI slet med å løse på egen hånd.

**Kreativitet og problemløsning**

KI var også med på å begrense kreativiteten vår.  
I mange tilfeller la KI frem alternativer, og vi valgte ofte det alternativet den anbefalte.

Vi fulgte også BMAD-malen som har faste maler for stories, specs og testplaner. Det ga oss struktur og orden, men lite rom for improvisasjon og for å gjøre ting på en annen måte.

KI genererte også de første utkastene til de fleste oppgavene. Når KI skrev koden eller tekstene først, ble det vår oppgave å rette eller se over fremfor å komme opp med en løsning selv.

Likevel var det også flere tilfeller hvor vi måtte tenke og ta avgjørelser selv.  
For eksempel da vi skulle lage regelen for påstander. Claude foreslo en KI-vurdering i to trinn som vi avviste. Vi valgte å gå for en enklere regel “vurder_setning” som ser på en setning om gangen. Hvis setningen nevner et krav fra annonsen som søkeren mangler, for eksempel SQL, merkes den som en «mulig påstand». Vi gikk for dette fordi den ga samme svar hver gang og fordi det var billigere.

Et annet eksempel er at vi bestemte regelen for sjekkene som sier at en oppsummering er ok, men et nytt faktum er ikke ok.

Å kutte story 7.4 og grensen på to runder i [PR#135](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/135) var også våre egne beslutninger.

### 4.3 Sammenligning: Med og uten KI

**Hva ville vært annerledes?**

Uten KI tror vi ikke at vi hadde rukket en app med så mange forskjellige funksjoner på fem uker. Appen har innlogging, opplasting av CV, nøkkelordanalyse, gap-analyse, søknadsbrev og eksport til PDF, og over 1 200 automatiske tester. Ingen av oss kunne Django godt fra før. Vi måtte sannsynligvis ha kuttet mye tidligere og laget en mye enklere app med færre funksjoner.

**Hvilke deler ville vært vanskeligere eller lettere?**

Koding, testing og planleggingsdokumentene ville tatt mye lengre tid. Det samme gjelder for gjennomgangen av hverandres koder, der KI kjørte testene og fant feil vi kanskje ikke hadde sett selv.

Noe ville likevel vært lettere. Uten KI hadde vi laget mindre tekst, fått færre konflikter i dokumentene og hatt mindre å logge. Vi hadde også forstått hver linje i koden bedre siden vi hadde skrevet den selv. Mye av tiden vår gikk til å lese, sjekke og vurdere det KI hadde laget, og det er en annen jobb enn å skrive det selv.

**Ville sluttresultatet vært bedre eller dårligere?**

Appen ville hatt færre funksjoner og mest sannsynlig ville det vært svakere testing, men vi ville kanskje kunnet forklare koden bedre. Totalt mener vi at KI ga et bedre sluttresultat, men at det krevde at vi hele tiden kontrollerte det KI laget. Uten den kontrollen kunne resultatet blitt dårligere uten KI.

### 4.4 Samlet vurdering

**Var KI en netto positiv eller negativ faktor?**

Gruppen vår består av tre studenter som aldri har utviklet et produkt på denne måten eller av dette omfanget før. Etter litt over en måned med arbeid er vi klare til å levere en funksjonell og ferdig applikasjon. KI har skrevet mye av koden, testplanene og PR-ene. Uten denne hjelpen ville produktet vårt hatt vesentlig lavere kvalitet enn den har nå.

Likevel hendte det at KI tok feil, og jobben vår ble å jobbe kontinuerlig med reviews, konflikter og godkjenninger. Det var ofte fristende å si ja, uten å ha fortsått eller satt seg helt inn i forslagene.

KI gjorde oss raskere, men kvaliteten den leverte kom fra reglene, testene og sjekkene vi lagde rundt den.

Vi mener derfor at KI var positivt for tempo og omfang, men kunne også begrense læringspotensialet, spesielt i situasjoner hvor man ikke satt seg helt inn i hva KI konkret gjorde.

---

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

**Hvem er ansvarlig for koden når KI har bidratt?**

Vi mener at det er den som godkjenner og fletter koden som er ansvarlig for den, uansett om KI har skrevet den eller ikke. KI kan ikke stå til ansvar for feil, men det kan vi. Derfor ble ingen pull request flettet uten godkjenning fra et annet gruppemedlem, og de felles reglene for Claude sa at den ikke skulle flette noe uten beskjed fra oss. Når Claude skrev et utkast til kommentar i en gjennomgang, godtok eller rettet gruppemedlemmet det før det ble lagt inn i hans navn.

**Hvordan sikrer man kvalitet når KI genererer kode?**

Vi sikret kvaliteten på flere nivåer. Automatiske tester kjørte på hver pull request. KI-agenter gikk gjennom koden og lette etter feil, og vi bestemte selv hvilke funn som skulle rettes og hvilke som skulle avvises. Til slutt testet vi appen for hånd i nettleseren etter en egen testplan. Svarene fra KI i appen sjekket for hånd mot en fasit, og feilene vi valgte å godta, står som kjente avvik.

**Opphavsrett og intellektuell eiendom**

Opphavsrett til KI-generert kode er uklart. KI-verktøyet er trent på kode med mange forskjellige lisenser, og vi kan ikke alltid vite hvor et kodemønster kommer fra. Vi prøvde å være forsiktige: fontene i appen ligger sammen med lisensen sin, kursmateriell holdes utenfor repoet, og alle CV-er og stillingsannonser i testdataene er oppdiktet. Likevel mener vi at gruppa vår eier appen, fordi vi har tatt valgene som måtte tas, styrt arbeidet og vurdert alt KI har laget.

### 5.2 Transparens

**Bør det være transparent at KI er brukt?**

Etter vår mening burde man alltid være åpen og transparent om bruk av KI. KI kan ofte gjøre feil og det er ikke mulig å stille den til ansvar. Det er vi som mennesker som må være ansvarlige for produktet vårt og de eventuelle feilene som er blitt gjort.

Hvis vi ikke opplyser om bruk av KI blir det også vanskelig for sensor å vurdere hva vi faktisk kan, og man kan eventuelt bli tatt for juks.  
I tillegg kan feil fra KI gå uoppdaget fordi ingen vet at arbeidet burde kontrollsjekkes omfattende.

I vårt eksempel kan det også gå ut over brukeren hvis man ikke informerer om at brevene i applikasjonen er KI-generert. De kan da risikere å sende en KI-generert jobbsøknad uten å vite om det. Dette er en av grunnene til at vi har lagt til en detaljert personvernsræklering som sier at CV og annonse sendes til Claude. Applikasjonen har også flere bannere som opplyser om hva som er KI-generert.

Om brukeren velger å opplyse arbeidsgiveren om at jobbsøknaden er KI-generert, er opp til dem selv, men også her anbefaler vi transparens.

**Dokumentasjon**

Vi dokumenterte bruk av KI tydelig og konsekvent i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg). Den inneholder en fil per økt med en vurdering skrevet av oss.

I tillegg er kjente avvik notert i [notat-kjente-avvik.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/docs/refleksjon/notat-kjente-avvik.md), og issues er merket “kjent begrensning”. Alle PR-ene viser hvem som ba om arbeidet og i de commitsa hvor KI er blitt brukt er det lagt til en signatur: “Co-Authored-By: Claude”.

### 5.3 Påvirkning på læring og kompetanse

**Hvordan påvirker KI-avhengighet fremtidig kompetanse?**

Gjennom prosjektet har vi lært mye om hvordan et utviklingsprosjekt fungerer i praksis, med git, branches, pull requests, flettekonflikter, automatiske tester og planlegging. Det lærte vi fordi KI gjorde det mulig for oss å jobbe som et ekte utviklingsteam, med mange pull requests i uka.

Samtidig har vi lest og godkjent mye Django-kode som vi ikke kunne skrevet fra bunnen av selv. Hvis man bare godkjenner det KI lager, kan man ende opp med å forstå mindre enn man tror.

**Hvilke ferdigheter risikerer man å ikke utvikle?**

De største farene er at man ikke lærer å feilsøke fra bunnen av, skrive kode uten hjelp eller lese dokumentasjon selv. Til gjengjeld blir noen andre ferdigheter viktigere: som å formulere krav presist, lese kode kritisk og sjekke påstander mot fakta. Det siste lærte vi fordi Claude av og til tok feil med stor selvsikkerhet, for eksempel om hvordan GitHub ville håndtere en kjede av pull requests, eller om hvilke stories som var klare til å bygges.

**Balanse mellom effektivitet og læring**

Vi mener at KI bør bli brukt til det som går raskere uten at man mister forståelsen, som tester, dokumentasjon og rutinekode. De delene som er kritiske for appen, bør man stoppe opp og forstå selv, selv om KI kunne laget dem raskere. En god regel er at man skal kunne forklare koden man godkjenner. Klarer man det ikke, da har man ikke lært nok.

### 5.4 Arbeidsmarkedet

**Hvordan kan utbredt KI-bruk påvirke fremtidige jobber i IT?**

Prosjektet viser hvor mye en liten gruppe på tre kan få til med KI. Vi lagde noe på fem uker som kan likne på et lite produkt, med dokumentasjon og over 1 200 tester. Det tyder på at bedrifter vil trenge færre til rutinekoding. Det kan gjøre det vanskeligere for nyutdannede å få de enkleste juniorjobbene, fordi oppgavene de tidligere fikk, nå kan gjøres med KI.

**Hvilke roller vil bli viktigere/mindre viktige?**

Mye av tiden vår gikk til arbeid som ikke kunne gjøres av KI. Vi måtte bestemme hva appen skulle gjøre, hva som skulle kuttes, om et KI-svar var godt nok og når noe var ferdig.

Vi tror derfor at roller som handler om krav, arkitektur, kvalitetssikring og vurdering blir viktigere. Det samme gjelder å forstå brukerne og forretningen, ikke bare teknologien. Rene kodeoppgaver, der man skriver det noen andre har bestemt, blir mulig mindre viktig.

**Refleksjoner om fremtidig karriere i en KI-drevet verden**

Etter prosjektet tror vi at det viktigste blir å utvikle verdifulle ferdigheter innenfor KI mens KI selv utvikler seg. KI gjør mange deler av arbeidet mer effektivt, og da blir det viktig å kunne bruke den godt og samtidig vurdere når den kan ta feil. Vi så selv at Claude av og til var sikker i saker der den tok feil, og at det var gruppa som måtte oppdage det.

I fremtiden handler det derfor ikke om å konkurrere mot KI, men om å jobbe ved siden av den og utnytte den. KI kan gjøre mye av arbeidet, men det er fortsatt mennesker som må ta valgene: hva som skal lages, hva som er godt nok, og hvem som tar ansvar for resultatet. De som klarer å kombinere god bruk av KI med egen forståelse, tror vi vil stå sterkt i arbeidslivet.

### 5.5 Datasikkerhet og personvern

**Hvilke data ble delt med KI-verktøy?**

Vi delte store mengder data med Claude. Hele kodebasen, issues og PR-er på GitHub ble delt og lest.

I selve applikasjonen sendes i tillegg brukerens CV, annonse og nøkkelord til Claude.  
Eksempel CV-er og annonser ble også sendt til Claude i testene våre. Disse var oppdiktede, men i et reelt scenario ville de inneholdt personlige opplysninger og brukerdata.

På et tidspunkt tok også Claude over Mac-en med remote control, mens den hadde tilgang til repoet, fordi vi ikke fant innstillingene for kostnadsgrenser i Claude Console.

**Risikoer**

Å dele denne dataen kan være risikabelt fordi en uavhengig tredjepart får tilgang til personopplysninger og sensitive data. Derfor beskriver personvernteksten i applikasjonen vår hvordan dataen behandles og hvem som får tilgang.

Hvis API-nøkler havner i koden kan de bli lekket. API-nøkler må derfor aldri lastes opp, og i stedet tilhøre en egen spesifisert .env-fil som git ignorerer. [README.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/README.md) forklarer hvilke nøkler som trengs lokalt.

Claude-appen var ikke integrert direkte i GitHub, og skyen kunne derfor bare lese. Samtalene våre med Claude foregikk derfor på PC-ene våre og kommuniserte med GitHub via skyen, noe som begrenset tilgangen og hva KI kunne gjøre.

Repoet var også offentlig for alle. På et tidspunkt opplevde vi derfor at en bot la inn en spam-PR (#93) som vi umiddelbart avviste og lukket. KI som leser sånt ukritisk kan bli lurt og flette ukjente PR-er.

**Hvordan tenke på sikkerhet**

Sikkerhetsmessig kan det være lurt å gi KI minst mulig tilgang. I tillegg burde man godkjenne og lese gjennom alt KI gjør, spesielt før man fletter inn i main branchen. Man må også være forsiktig med API-nøkler og passe på å ikke dele dem med KI.

Åpenhet og transparens med brukeren rundt hva som sendes og hvor er også nødvendig.

---

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

Vedlikehold. KI skriver mye kode raskt. Da er det lett å godta kode vi ikke helt forstår. For å unngå det skrev vi en spec for hver story, brukte pull requests og førte en [KI-logg](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg). Slik kan vi se hvorfor koden ble skrevet, og det blir lettere å endre den senere.

Er koden lett å forstå? KI-koden er ryddig og lett å lese. Men vi har ikke skrevet den selv, så vi må sette oss inn i den som om noen andre hadde laget den. Det tar tid.

Feilsøking. Feil i KI-kode er ofte vanskelige å se, fordi koden ser riktig ut og appen ikke krasjer. KI kan også ta feil om sin egen kode. I Epic 1 mente Claude at to av funnene fra gjennomgangen ikke trengte retting, men Ole viste at de måtte rettes. Det som hjalp oss mest, var tester og at vi gikk gjennom koden selv.

### 6.2 Standarder og beste praksis

**Følger KI alltid beste praksis og industristandarder?**

Når vi ba om det så fulgte KI ofte god praksis. Den skrev tester, låste versjonene av pakkene og holdt hemmeligheter som API-nøkler utenfor koden. Men den gjorde ikke alltid riktige valg av seg selv, og den var ofte for sikker på påstandene sine. Derfor var det de felles reglene i [CLAUDE.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/CLAUDE.md), og ikke KI som sørget for at alle økter fulgte samme standard.

**Eksempler på dårlige løsninger fra KI:**

* Claude sa at GitHub automatisk ville flytte en pull request i en kjede over til main når branchen under ble slettet. I stedet lukket GitHub den, og den måtte gjenopprettes for hånd.
* I en fletting beholdt Claude bare den ene siden av et dokument, selv om Ole hadde bedt om at begge skulle være med. Ole oppdaget det i gjennomgangen.
* Claude sa at en story bare ventet på én annen story. Den ventet i virkeligheten på tre, og arbeidet måtte stoppes.
* Første forsøk på å teste innlesingen av PDF brukte Claude feil metode og da ga det nesten ingen treff.

**Viktigheten av å validere forslagene til KI**

Det viktigste vi lærte er at påstander fra KI må sjekkes mot noe konkret, som en testkjøring, en prøvefletting eller selve koden.

Før vi begynte å kode sjekket Henrik for eksempel at alle versjonene i arkitekturen virket sammen. Han fant også ut at PDF-ene ikke kunne testes byte for byte, slik planen egentlig la opp til. KI gjør veldig mye riktig, men man kan ikke ta det for gitt.

### 6.3 Fremtidig utvikling

**Hvordan vil KI påvirke programvareutvikling fremover?**

Basert på det vi opplevde underveis i prosjektet, hvor KI blant annet skrev koden, testplanene og PR-tekstene, tror vi at programvareutvikling kommer til å handle i mye større grad om å lese, kontrollere og godkjenne, enn å skrive selv. KI er mye mer effektiv enn mennesker og vil gjøre det mulig for små team å lage mer på kortere tid.

Programvareutvikling krever likevel fortsatt kompetanse og forståelse. På det stadiet KI er nå, gjør den fortsatt feil, og det er derfor viktig å sjekke alt KI gjør for hånd.

En risiko knyttet til dette er at nybegynnere kan lære mindre hvis KI gjør alt. Bruken vil også føre til at det blir viktigere å tenke på sikkerhet og hvem som har tilgang.

**Hvilke ferdigheter blir viktigere for utviklere?**

Når KI skriver mer av koden, flytter jobben til utvikleren seg fra å skrive til å styre og vurdere. Det første som blir viktigere er å formulere krav og instruksjoner presist.

I prosjektet var det de tydelige kravene, storyene og de felles reglene i [CLAUDE.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/CLAUDE.md) som gjorde at KI laget det vi faktisk trengte.

Det andre er å lese og vurdere kode kritisk. Man må forstå koden godt nok til å se når KI tar feil, selv om man ikke har skrevet den selv.

Det tredje er testing og kvalitetssikring, fordi tester er den enkleste måten å kontrollere at KI-generert kode gjør det den skal.

Til slutt blir det viktigere å forstå helheten, arkitektur, brukerne og hva som er viktig for prosjektet. KI kan løse enkeltoppgaver, men det er utvikleren som må se hvordan delene henger sammen.

---

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

Etter at vi kom i gang med prosjektet og fikk gradvis mer erfaring, opplevde vi flere utfordringer og lærte ting som vi gjerne skulle visst om på forhånd.

1. **Reviews stoppet progresjonen**

En av disse lærdommene var at progresjonen vår ofte stoppet opp da vi ventet på review fra de andre. Før vi startet på prosjektet lagde vi oss en regel om at hver PR trengte godkjenning og kommentar fra et annet medlem før fletting.

I noen tilfeller tok det over et døgn før man fikk tilbakemelding, og vi opplevde at jo lenger en PR venter, jo fler konflikter får den. En løsning som minimerte dette problemet var å be Claude sjekke repoet for oppdateringer en gang i timen og få tilbakemelding når det var noe som måtte gjøres i GitHub.

Andre tiltak vi kunne gjort ville vært å avtale faste og obligatoriske tidspunkter i løpet av dagen for reviews. Vi kunne også avtalt hvem som tar hver review for å unngå forvirring og ansvarsfraskrivelse rundt hvem som skal gjøre det.

2. **Felles regler gjør KI-bruken lik for hele gruppa**

Når tre personer bruker hver sin KI, blir resultatet fort ulikt. Den felles [CLAUDE.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/CLAUDE.md) fila sørget for at alle økter fulgte de samme reglene for git, språk og logging.

3. **Forslag fra KI**

KI foreslår, men vi må bestemme. KI kommer med gode forslag, men ikke alle passer til det vi har planlagt. Da vi lagde arkitekturen, foreslo Claude å bare lagre teksten fra CV-en og ikke selve filen. PRD-en sa at filen skulle lagres kryptert, så vi sa nei til forslaget. Vi lærte at vi må kjenne kravene våre godt nok til å si nei når KI foreslår noe annet.

### 7.2 Hva ville dere gjort annerledes?

Hvis vi skulle utviklet samme applikasjonen en gang til fra start, er det enkelte ting vi ville gjort annerledes.

**Tekniske valg**

For eksempel ville vi droppet den felles tabellen som en del av [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg). Hver eneste økt fikk sin egen fil i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg), men hver PR vi lagde la også til en rad nederst i tabellen i [README.md](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/blob/main/README.md). Dette resulterte i at alle PR-ene endret den samme linjen. Hver gang en slik PR ble flettet, fikk alle de andre derfor konflikt. Sett i retrospekt ville vi derfor droppet den felles tabellen og latt mappa med én fil per økt være oversikten.

**Bruk av KI**

Planleggingen med BMAD ville vi gjort på samme måte igjen, fordi den gjorde det mulig å bygge parallelt og spore koden tilbake til kravene. Vi ville likevel satt en tidsfrist for planleggingen, så koden kom tidligere i gang. Loggingen ville vi satt opp smartere, siden den felles tabellen i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) ga konflikter i nesten hver pull request. Vi ville også vært mer kritiske til påstandene fra KI om git og avhengigheter, og satt av mer tid til å forstå koden KI skrev.

**Samarbeid og organisering**

Hvis vi skulle startet på nytt, ville vi begynt å kode tidligere. Planen fra 12. november sa at kode skulle inn i main fra uke 2. Likevel var bare 1 av 36 stories ferdig ved sjekkpunktet 2. desember. Vi måtte derfor kutte brevoppsettet i PDF-en (story 7.4) og bygge nesten alt på rundt én uke. Det gikk, men det ga mye press på slutten. Neste gang ville vi startet med en enkel versjon av kjerneflyten tidlig, og bygget videre på den.

Vi ville også organisert filene slik at vi sjeldnere endrer de samme filene samtidig. Tabellen i [KI-loggen](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) og sprintstatusen ble endret i nesten hver pull request, og det ga mange flettekonflikter. Det kostet tid som kunne gått til selve appen.

### 7.3 Anbefalinger

Etter å ha gjennomført prosjektet og fått bedre erfaring med programmering med KI har vi også flere tips til fremtidige studenter eller andre som for første gang skal utvikle programvare med KI.

**Råd om effektiv bruk av KI**

Når man skal bruke KI til programvareutvikling er det først og fremst viktig å gi KI tydelig instruksjoner. For eksempel møtte vi utfordringer i issue [#87](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/87) og lagde da en tydelig ja/nei regel for KI: “Oppsummering er ok, nytt faktum er ikke ok”. Uten tydelige instruksjoner kan det oppstå forvirring og KI kan vurdere ulikt.

I tillegg burde man alltid sjekke KI sine svar for hånd. Vi opplevde blant annet at promptrettingen vår tok feilene fra 5 av 9 til 2 av 9 ([#89](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/89)), og ikke til null, og at KI-tekstene applikasjonen genererte varierte mye fra kjøring til kjøring.

Man burde derfor også skrive en vurdering av KI etter hver økt for å bedre forstå hva som er blitt gjort og identifisere potensielle feil.

**Fallgruver å unngå**

Den største fallgruven er å stole blindt på KI. Den kan ta feil med stor selvsikkerhet, så det den sier, må sjekkes med tester eller i koden. En annen fallgruve er å godkjenne kode man ikke forstår bare fordi testene er grønne. Man bør også passe på at KI ikke lager mer tekst og dokumentasjon enn gruppa rekker å lese og vurdere. Til slutt bør man ikke la avtaler bli liggende i chatten. Den som endrer planen, må skrive ned der arbeidet skjer.

**Beste praksis dere oppdaget**

Vi anbefaler å skrive ned det KI gjør. Vi førte en [KI-logg](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/ki-logg) for hver økt, med prompts, hva KI gjorde og hva vi bestemte. Da var det lett å finne ut hvorfor noe ble gjort, også flere uker senere. Når KI sier at noe gjenstår, blir det fort borte i chatten. Vi la derfor slike punkter inn som issues på GitHub, så ingenting ble glemt.

Det lønner seg også å la KI forklare, men ta avgjørelsene selv. Da vi sjekket KI-svarene for hånd, ba vi KI vise ett punkt om gangen sammen med teksten fra CV-en. KI sa hva den mente, men det var vi som bestemte om punktet var ok. Det gikk raskt, og vi hadde fortsatt kontrollen. Til slutt anbefaler vi små pull requests, gjerne én per story. De er lettere å se over og lettere å rette enn én stor.

### 7.4 Personlig refleksjon (individuelt)

**Ole:**

Før jeg begynte på dette kurset og satt i gang med prosjektoppgaven hadde jeg god erfaring med programmering og med bruk av KI i utdannings-relaterte situasjoner.  
Noe av det første jeg merket meg var likevel at dette kurset tok en mye mer systematisk og klinisk tilnærming til KI og hvordan man kan få mest mulig ut av dette utrolig nyttige hjelpemiddelet.

Kurset lærte meg blant annet hvordan man effektivt kommuniserer med KI og hvordan man skal håndtere og analysere de forslagene den kommer med.

Jeg har tidligere programmert både med og uten KI, og har derfor førstehåndserfaring med både hvilke fordeler og ulemper KI gir. Erfaringen fra dette kurset, og spesielt arbeidet med prosjektoppgaven, har gitt meg en enda bredere forståelse av nettopp dette.

KI er et suverent hjelpemiddel som korter ned arbeidstiden betraktelig og har allerede blitt en viktig del av min hverdag. KI er i stadig utvikling og kommer etter all sannsynlighet bare til å ta mer og mer plass i livene våre, ikke minst for min del som sikter mot en jobb i IT-bransjen.

KI har likevel også økt standarden for hva som forventes av en enkelt ansat/student. Forestillingen om at KI betyr mindre arbeid er derfor ikke nøyaktig. Det er også viktig å poengtere at man fortsatt må ha kompetanse og forståelse, og være kritisk til løsningene KI foreslår.

**Haakon**:

Det viktigste jeg lærte, er at å bruke KI godt handler mer om å styre og sjekke enn om å skrive kode. KI kunne bygge en hel story raskt, men jeg måtte forstå hva den hadde laget. Da Ole gikk gjennom Epic 1, fant han to feil som Claude hadde avvist i sin egen gjennomgang. Det lærte meg at jeg ikke kan stole blindt på KI.

Jeg har også lært mye om git og GitHub. Hvis jeg skulle gjort noe annerledes, ville jeg satt meg bedre inn i koden underveis, ikke bare når noe gikk galt.

**Henrik**:

Gjennom prosjektet har jeg lært mye om hvordan man jobber med KI på riktig måte. Forslagene fra Claude virket ofte gjennomtenkte, men de var ikke alltid riktige. Claude tok for eksempel feil om hvordan GitHub ville håndtere en kjede av pull requests, og om at en story var klar til å bygges. Jeg lærte derfor å sjekke hva KI gjør og foreslår, med tester eller ved å lese koden selv. Som ansvarlig for arkitektur og frontend fikk jeg også god innsikt i hvordan en hel app henger sammen, og i samarbeid med git og pull requests. Det viktigste jeg tar med meg videre, er at KI er et kraftig verktøy man bør bruke, men aldri stole blindt på.

---

## 8. Vedlegg

* Skjermbilder av applikasjonen:  
  [https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/refleksjon/bilder](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/tree/main/docs/refleksjon/bilder)
* Lenke til GitHub repository:  
  [https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei)

---

Ordantall: ca 7665
