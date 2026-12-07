# Epic 2 Context: CV-en (steg 1)

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren skal kunne laste opp CV-en som PDF eller TXT, se og rette teksten appen har hentet ut, bruke en CV som er lagret fra før, prøve eksempel A, B eller C med én knapp i testmodus, og slette dokumentene sine. Dette er steg 1 i veiviseren og grunnlaget for alt som kommer etter: analysen bygger på CV-teksten som lagres her. Epicet viser også at innlesingen virker på to-kolonne-CV-en C, at dokumentene er kryptert i databasen, og at én bruker ikke når en annens CV. Koden ligger i `dokumenter/` (CV-en og innlesingen), `ki/eksempelpar.py` (eksempelparene) og `analyse/` (`siste_steg`, `/` og eksempelknappen). Steg 2 finnes ikke før Epic 3, så til da sender «Bruk denne og gå videre» brukeren tilbake til steg 1 med en bekreftelse.

## Stories

- Story 2.1: Lese CV-teksten fra PDF og TXT
- Story 2.2: Laste opp CV og se teksten
- Story 2.3: Rette CV-teksten og bruke en lagret CV
- Story 2.4: Prøve med eksempel A, B eller C
- Story 2.5: Slette dokumentene mine

## Requirements & Constraints

- **Opplasting:** én CV som PDF eller TXT. Andre filtyper, filer over 5 MB og PDF-er uten tekst avvises med fast norsk melding. Ny opplasting erstatter forrige CV og sletter resultatet. DOC/DOCX, bilder og OCR er utenfor.
- **Innlesing:** for CV A, B og C skal CV-teksten inneholde alle kvalifikasjonene i fasiten. For to-kolonne-CV-en C kommer venstre kolonne samlet, ikke blandet med høyre.
- **CV-teksten:** vises etter opplasting og kan rettes. Det er den rettede teksten som brukes videre. Over 30 000 tegn eller tom tekst (etter at mellomrom først og sist er fjernet) gir melding, og ingenting lagres. Endret tekst etter en analyse sletter analysen.
- **Eksempelknapper:** bare i testmodus, bare A, B og C. I KI-modus, og for D eller ukjente par, gir `POST` 404 og ingenting lagres.
- **Tilgangskontroll:** bruker 1 ser aldri CV-en til bruker 2, heller ikke ved å endre adressen. Testes med to brukere.
- **Kryptering:** filnavn, CV-tekst og filinnhold skal ikke finnes i klartekst når SQLite-filen leses direkte. Testes.
- **Sletting:** «Slett mine dokumenter» krever bekreftelse. Etterpå finnes ingen `CV`-, `Analyse`-, `Brev`- eller `CVForbedring`-rad for brukeren, men kontoen finnes.
- **Testdekning:** FR-1, FR-14, FR-15 og FR-16 skal dekkes av automatiske tester uten nettverk. `fakta_i_cv` er omskrevet og sjekkes for hånd mot CV-teksten, med resultat i `docs/testplan.md`.
- **Sporbarhet:** docstringen i hver ny tjeneste og testfil nevner FR-ene den realiserer.

## Technical Decisions

- **Innlesing:** `dokumenter/pdf_innlesing.py: les_cv(filnavn, innhold: bytes) -> str` er den eneste som leser CV-filer og sjekker type og størrelse. Skjemaet sjekker bare at det finnes en fil. Filtype avgjøres av endelsen og kontrolleres mot innholdet (PDF må starte med `%PDF-`). TXT leses som UTF-8 med eller uten BOM, ellers cp1252. Feil kastes som `FeilFiltype`, `ForStorFil` eller `TomPDF` (underklasser av `InnlesingFeil`).
- **To kolonner:** `pdfplumber` med standard `extract_text()` blander kolonnene i CV C. `les_cv` må selv finne den loddrette stripen uten tekst mellom kolonnene og lese hver kolonne med `page.crop()`. CV A skal ikke påvirkes. Klarer ikke `pdfplumber` det, er `pypdf` reserven, og arkitekturen oppdateres.
- **Eksempelpar:** `ki/eksempelpar.py` er eneste sted som kjenner eksempelparene. `hent_eksempelpar(par)` gir CV-fil, annonse og pydantic-modellen `Fasit` (`par`, `fakta_i_cv`, `krav_matcher`, `krav_mangler`, `nokkelord`, `floskler`, `sprak_og_tone`). Fasiten leses bare herfra. Referanseteksten er alltid `les_cv()` på parets CV-fil. Tekst sammenlignes med `kjerne.tekst.normaliser()`, som ikke lages på nytt. Eksemplene ligger i `settings.EKSEMPLER_DIR`.
- **Eierskap:** bare `dokumenter` skriver til og sletter `CV`, gjennom `dokumenter/tjenester.py` (`lagre_cv`, `lagre_cv_tekst`, `slett_cv`). `dokumenter` importerer aldri `ki` eller `analyse`, så eksempelknappen (`/eksempel/<A|B|C>/`) og `/` ligger i `analyse/`. `dokumenter` ser analysen bare gjennom `cv.analyse`. `kontoer` importerer ingen andre apper, så Min konto lenker til slettesiden med URL-navnet.
- **Datamodell:** `CV` er `OneToOne` til `Bruker` med `CASCADE`, og `Analyse` → `Brev`/`CVForbedring` henger på den. `lagre_cv` sletter den gamle raden og lager en ny. `lagre_cv_tekst` sletter `Analyse` bare når teksten er endret etter `normaliser()`. Kjeden sletter resten.
- **Kryptering:** filen, filnavnet og CV-teksten lagres i `KryptertBinaerFelt` og `KryptertTekstFelt`. `slett_cv` sletter uten å lese de krypterte feltene (for eksempel `.only("pk")`), så slettingen virker også når dataene ikke kan dekrypteres.
- **Steget:** `analyse.tjenester.siste_steg(bruker)` gir 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`, og er det eneste stedet steget regnes ut. Ingen tilstand i økten.
- **Tilgang og personvern:** `login_required` og `never_cache` på alle views med brukerdata. Data hentes alltid med `request.user`, og ingen URL har ID-er. Dokumentinnhold aldri i økt, Django-meldinger, logger, unntak eller URL-er. Skjemaer med slikt innhold bruker `POST`.
- **Feilkontrakt:** tjenestene oversetter `InnlesingFeil` til `BrukerFeil`. Views viser skjemaet på nytt med `form.add_error(None, …)` og status 200. Alle tekster i `kjerne/meldinger.py`, grensene i `kjerne/grenser.py` (`CV_FIL_MAKS_BYTE`, `CV_TEKST_MAKS`).

## UX & Interaction Patterns

- **URL-er:** steg 1 er `/cv/`. `/` sender innloggede til steget sitt og besøkende til Logg inn, og erstatter startsiden fra story 0.3. `LOGIN_REDIRECT_URL`, registreringen og appnavnet i topplinjen bruker `/`. Etter innlogging havner brukeren i steg 1 når `siste_steg` gir 1 eller 2, ellers i steget `siste_steg` gir. Et steg som ikke kan nås, sender til det siste som kan nås.
- **Opplasting:** filfelt med `<label>` som godtar `.pdf` og `.txt`, uten dra-og-slipp. Etterpå vises CV-teksten i et redigerbart felt under «Sjekk at teksten ble riktig».
- **Lagret CV:** «Vil du bruke cv.pdf?» med teksten synlig og redigerbar, hovedknappen «Bruk denne og gå videre» og sekundærknappen «Last opp ny». Den lagrede CV-en slettes først når en ny fil faktisk er lastet opp.
- **Varsel:** når en `Analyse` finnes, står «Dette erstatter analysen og utkastet du har nå.» over «Bruk denne og gå videre».
- **Eksempelknapper:** «… eller prøv med et eksempel: [A] [B] [C]» ved opplastingen. Et klikk fyller inn CV-teksten og blir stående i steg 1.
- **Feil:** feiloppsummeringen «Noe må rettes» med fast ordlyd: «Bare PDF og TXT kan lastes opp.», «Filen er større enn 5 MB.», «Vi fant ingen tekst i PDF-en. Er den skannet? Prøv en PDF laget fra et tekstprogram, eller en TXT-fil.»
- **Sletting:** egen bekreftelsesside (`GET` sletter ingenting) laget med `templates/felles/bekreftelse.html`: «Er du sikker? CV-en, annonsen og resultatet slettes, og det kan ikke angres.» med rød knapp og [Avbryt], ingen dialogvindu. Etterpå: «Dokumentene dine er slettet.»
- **Fremdriftslinjen:** steg 1 er aktivt. Med CV men uten analyse er bare steg 1 en lenke.

## Cross-Story Dependencies

- Hele Epic 0 må være flettet. Epicet bruker kjernen (krypterte felt, `normaliser`, meldinger, grenser, `er_testmodus()`), skjelettene av `CV` og `Analyse`, sideramma og fremdriftslinjen.
- Epic 1 trengs for innlogging og registrering (2.2) og for Min konto, der story 2.5 legger inn «Slett mine dokumenter».
- Story 2.1 kommer først: 2.2 og 2.4 bruker `les_cv`, og 2.4 bruker `hent_eksempelpar`. Story 2.3 bygger på opplastingen i 2.2.
- Story 2.5 legger knappen «Slett mine dokumenter» også inn på siden for dekrypteringsfeil fra story 0.4.
- Epic 3 endrer «Bruk denne og gå videre» til å gå til `/analyse/`, og bruker `finn_eksempelpar` (story 3.2) til å fylle inn annonsen for eksempelparene.
- En test sjekker at `cv_kilde.txt` og `fakta_i_cv` for par D er like de for A, siden D bare brukes i evalueringen.
