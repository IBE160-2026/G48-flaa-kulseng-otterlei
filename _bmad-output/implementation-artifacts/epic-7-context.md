# Epic 7 Context: Ta med søknaden ut (P8)

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren kan ta med seg søknadsbrevet eller brevforslagene fra steg 4: kopiere teksten med én knapp, eller laste den ned som Markdown eller PDF. Kopieringen og eksporten bruker alltid teksten slik den står i tekstfeltet fra story 5.5, med brukerens endringer, og den redigerte teksten lagres aldri. Kopieringen er et lite skript i `static/js/`, mens eksporten ligger i `eksport/` (`markdown.py`, `pdf.py` og fontene som allerede finnes i `eksport/fonter/`) med et view som tar imot tekstfeltet med `POST`. Brevoppsettet med dato og avsender i PDF-en (story 7.4) ble kuttet 2026-12-02 (nødplanen, kutt 1), så søknadsbrevet eksporteres som vanlig PDF med bare brevteksten. Henrik eier hele epicet.

## Stories

- Story 7.1: Kopiere teksten
- Story 7.2: Laste ned som Markdown
- Story 7.3: Laste ned som PDF
- ~~Story 7.4: Brevoppsett med dato og avsender i PDF-en~~ (kuttet 2026-12-02, bygges ikke)

## Requirements & Constraints

- **Kopiering:** én knapp kopierer brevet eller brevforslagene, og brukeren får en bekreftelse. Det som kopieres, er innholdet i tekstfeltet med endringene.
- **Eksport:** filen inneholder hele teksten med riktige æ, ø og å, både i Markdown og PDF. Fullt utkast blir avsnitt, kun forslag blir en punktliste. Ingen avsender eller dato. Utenfor: DOC/DOCX og eksport av gap-analysen.
- **Ingen lagring:** den redigerte teksten havner aldri i `Brev`, i økten, i Django-meldinger, i logger, i unntak eller i URL-er. Eksporten sender ingenting til KI-tjenesten.
- **Grense:** den redigerte teksten kan være høyst `BREV_MAKS` (30 000) tegn etter at mellomrom først og sist er fjernet. Grensen håndheves ved eksporten, og en for lang tekst gir steg 4 på nytt med feiloppsummeringen og teksten fortsatt i feltet.
- **Filnavn:** `soknadsbrev.md`/`.pdf` ved fullt utkast og `brevforslag.md`/`.pdf` ved kun forslag, aldri navn, e-post eller ID.
- **Tilgang:** ikke innlogget gir Logg inn, og ingen `Brev` gir det siste steget brukeren kan nå.
- **Tilgjengelighet og språk:** alt virker med tastatur, statusmeldinger går til et `aria-live`-område, trykkflater minst 44 × 44 px, og knapper og meldinger er på norsk uansett brevspråk.
- **Testing:** alle tester uten nettverk. Det finnes ingen testløper for JavaScript, så kopieringen testes med pytest (at markeringen finnes) og for hånd i Chrome og Firefox, ført i `docs/testplan.md` med dato og hvem som sjekket.

## Technical Decisions

- **Tekstfeltet fra story 5.5:** `<textarea>` med `name="brevtekst"` og `id="brevtekst"`. Navnet ble valgt av Claude i 5.5 fordi ingen plandokumenter bestemte det, og Epic 7 bygger på det. Feltet ligger i dag ikke i noe skjema, har `maxlength` lik `BREV_MAKS` og `autocomplete="off"`.
- **Tekstformatet** lages av `analyse.tjenester.brevtekst(brev)`: ved fullt utkast er avsnittene skilt med én tom linje (tomme linjer inne i et avsnitt er gjort om til ett linjeskift), og ved kun forslag står ett punkt per linje med «– » foran (linjeskift inne i et punkt er gjort om til mellomrom). Eksporten deler derfor teksten i avsnitt på tomme linjer, eller i punkter på linjeskift etter at «– » er fjernet, så PDF-en ikke får doble kulepunkter.
- **Formatet bestemmes av `Brev.svarform`,** ikke av teksten. Tone og svarform finnes bare på `Brev`, og språket (for `lang`) på `Analyse.sprak`.
- **`\r\n` (utsatt fra 5.5):** nettlesere sender linjeskift i et tekstfelt som `\r\n`, mens `maxlength` teller `\n` som ett tegn. Eksporten må gjøre `\r\n` om til `\n` før lengdesjekken mot `BREV_MAKS` og før teksten deles, ellers kan en tekst innenfor grensen bli avvist, og punktene får `\r` på slutten. Gjelder `POST`-eksporten i 7.2 og 7.3.
- **Kopiering:** `static/js/kopier.js`, vanlig JavaScript uten byggesteg og uten CDN. Skriptet legger inn knappen selv og finner feltet med et `data-`-attributt, så det kan brukes på alle tekstfelt med samme attributt. Tekstene (bekreftelsen og meldingen ved nektet utklippstavle) ligger i `kjerne/meldinger.py` og sendes til skriptet som `data-`-attributter fra malen.
- **Eksport:** viewet ligger i `eksport/`, fordi avhengigheten går fra `eksport` til `analyse`. Oppdelingen i avsnitt og punkter, fjerning av «– », normaliseringen og grensen ligger i én felles funksjon i `eksport/` som både Markdown og PDF bruker, uten kopiert kode. Markdown er UTF-8 med `Content-Type: text/markdown; charset=utf-8` og `Content-Disposition: attachment`.
- **PDF:** `fpdf2` med DejaVu Sans fra `eksport/fonter/`, uten systembiblioteker. Loggeren `fpdf.output` dempes, fordi `fpdf2` ellers logger tegn fonten mangler, og det er tegn fra brevteksten. Tegn som mangler i fonten (emoji), kan falle bort uten krasj. Testene leser PDF-en med `pdfplumber`.
- **Feilkontrakt og views:** tjenester kaster `BrukerFeil`, og views viser siden på nytt med feilen og status 200. `login_required` og `never_cache`, data hentes med `request.user`, ingen ID-er i URL-er.

## UX & Interaction Patterns

- **Kopier:** «Kopier teksten» legges inn av JavaScript ved tekstfeltet og kopierer innholdet i feltet. «Kopiert!» skrives i et `aria-live="polite"`-område som finnes i HTML-en fra start, og forsvinner etter 3 sekunder. Nekter nettleseren tilgang til utklippstavlen, markeres teksten i feltet, og området sier at den kan kopieres med Ctrl+C (Cmd+C på Mac). Uten JavaScript finnes ingen knapp, og teksten kan markeres og kopieres som vanlig.
- **Last ned:** «Last ned PDF» og «Last ned Markdown» i ett `POST`-skjema til `/resultat/brev/eksport/`, som sender med teksten i tekstfeltet. Ingen avsenderfelt (kuttet), heller ikke ved fullt utkast. Knappene har verb.
- **Rekkefølgen i steg 4:** brevet med hjelpeteksten «Endringene dine lagres ikke. Kopier eller last ned når du er ferdig.», så kopiering, så nedlasting, så `<details>` «Vil du ha et annet utkast?» (5.6) og «Start ny søknad» (5.7) nederst.
- **Knapper:** én fylt hovedknapp per steg. Sekundærknapper har bakgrunnsfarge og `field-border`, 10 px hjørner og minst 44 px høyde. Fokusring 2 px aksent med 2 px avstand.
- **Mockupen** for steg 4 viser «Kopier teksten» som fylt knapp i full bredde rett under hjelpeteksten, med «Kopiert!» synlig under knappen, og nedlastingen som et eget kort med to knapper side om side. DESIGN.md og EXPERIENCE.md går foran mockupen ved konflikt, og mockupen viser fortsatt avsenderfeltene som er kuttet.

## Cross-Story Dependencies

- Bygger på story 5.3 og 5.5 (steg 4 og tekstfeltet), som står som `review` i sprintstatusen. Branchen for 7.1 er laget oppå 5.5 før den er flettet. Til Epic 2 og 3 er bygget, lager testene `CV` → `Analyse` → `Brev` direkte i databasen.
- Kuttes eller endres tekstfeltet fra 5.5, må kopieringen og eksporten bruke teksten i `Brev` i stedet, og det forklares i `docs/endringer/`.
- 7.1 er uavhengig av 7.2 og 7.3. 7.2 lager `/resultat/brev/eksport/`, skjemaet og den felles oppdelingsfunksjonen, og 7.3 legger PDF-knappen i det samme skjemaet og bruker funksjonen. Når skjemaet kommer, må tekstfeltet sendes med (enten inne i skjemaet eller med `form=`). Testen fra 5.5 sier at feltet ikke ligger i noe skjema og ikke har `form=`, og må skrives om da.
- 5.6 («Lag nytt brev») og 5.7 («Start ny søknad») legger egne skjemaer i steg 4. De må ikke sende med den redigerte teksten.
- Ole sin PR #51 og issue #46 (tester for avsenderen) er ikke lenger nødvendige så lenge kuttet av 7.4 står.
