# Manuelle sjekker for steg 4

## 2026-12-09 kl. 00:52 — Henrik Kulseng

### Oppgave
Henrik ba først Claude starte på story 5.6. Da den viste seg å være blokkert, valgte han å kjøre de manuelle sjekkene for steg 4 i stedet (issue #112). Fortsettelse av [svar på gjennomgangene](979-2026-12-08-20-21-09-svar-pa-gjennomgangene.md).

### Plan
- Story 5.6 med `bmad-build`: ny branch fra `main`, lese kontekstfila for Epic 5 og koden.
- Sjekkene: starte appen, lage testbrev i den lokale databasen og ta sjekkene i fem runder (utseende, feil og eksport, kun forslag og bevegelse, «Start ny søknad» og skjermleser). Henrik sjekker i Chrome, og Claude fører inn i `docs/testplan.md` og committer etter hver runde.

### Resultat
- **Story 5.6 ble stoppet før spec-en.** `lag_brev`, skjemaet og `POST` på `/resultat/brev/` skulle komme med 5.4. `Analyse` har ikke annonsen og nøkkelordresultatet (3.3) eller gap-analysen (4.2). Claude hadde tidligere i kvelden sagt at 5.6 bare trengte steg 4, og det var feil. Branchen fikk nytt navn, `docs/manuelle-sjekker-steg-4`, før noe var endret.
- **30 sjekker kjørt** i Chrome på macOS for 5.3, 5.5, 5.7, 7.1, 7.2 og 7.3. Alle er ok, bortsett fra skjermleseren. Commits: `ac72b5c`, `6ff986a`, `f8f0c35`, `dab30eb` og `0ecd18c` (skjermleser og KI-logg).
- **Ny seksjon i testplanen for 5.5**, og **rettet fremgangsmåte** for «Nektet utklippstavle»: innstillingen i Chrome stoppet ikke knappen, så nå får man nektet tilgang fra konsollen.
- **Funn:** VoiceOver leste ikke «Kopiert!» ved andre trykk, og leste hele brevet i stedet for meldingen om Cmd+C når tilgangen var nektet. Ført som issue #142.
- **PR #143** er laget. Issue #112 har fått en kommentar om hva som er kjørt og hva som gjenstår.
- **Lokalt:** Testbrukeren `test@eksempel.no` har fått et nytt passord i den lokale databasen, som ikke er i git. Serveren er stoppet.

### Åpne punkter
- Issue #142: skjermleseren i «Kopier teksten».
- Issue #112: 6 rader for Firefox og skjermleser med NVDA gjenstår.
- Story 5.6 venter på 3.3, 4.2 og 5.4. Den følges opp i sprintstatusen, og det er ikke laget en egen issue.
