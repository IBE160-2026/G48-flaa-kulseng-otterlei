# Epic 4 Context: Gap-analyse med KI

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren får en gap-analyse som viser hvilke krav i stillingsannonsen CV-en dekker og hvilke som mangler, med en begrunnelse for hvert krav. Analysen virker i testmodus med lagrede svar for eksempelparene A, B og C (uten nøkkel, nettverk eller kostnad, så sensor kan prøve appen), og i KI-modus med Claude for brukerens egen CV. Epicet lager også kommandoen som lager de lagrede svarene og måler promptene mot fasiten, så gruppa kan vise at KI-svarene holder. KI-forklaringen av nøkkelordanalysen kommer sist, fordi den kan kuttes.

## Stories

- Story 4.1: Testmodus-klient med lagrede svar
- Story 4.2: Gap-analyse i steg 3 med lagrede svar
- Story 4.3: Egen CV i testmodus
- Story 4.4: Claude-klient og prompt for gap-analysen
- Story 4.5: Lagrede svar og evalueringsrapport for gap-analysen
- Story 4.6: KI-forklaring av nøkkelordanalysen

## Requirements & Constraints

- Gap-analysen gir en liste med krav fra annonsen, hvert med status «matcher» eller «mangler» og en begrunnelse fra CV-teksten. Et krav som mangler, skal aldri merkes som «matcher».
- Testmodus er standard uten nøkkel. Eksempelparene skal alltid gi sine lagrede svar. En egen CV i testmodus gir en forklaring i stedet for en feil.
- Når KI feiler (tidsavbrudd, utilgjengelig, ugyldig svar, ugyldig nøkkel, forbruksgrense), får brukeren en tydelig melding, og ingenting fra før går tapt.
- Bare CV-teksten, annonsen og innstillingene sendes til KI. Instruksjoner i CV-en eller annonsen skal ikke styre modellen.
- Kostnaden er begrenset av forbruksgrensen på API-kontoen (5 USD i måneden), og tokenbruk og kostnad måles.
- En evalueringskjøring i KI-modus måler promptene mot fasiten og skriver en rapport som sjekkes inn. Testene skal kjøre uten nettverk og uten nøkkel.

## Technical Decisions

- **Ett KI-grensesnitt med to klienter.** `KIKlient` har fire operasjoner: `gap_analyse`, `brev`, `cv_forbedring` og `nokkelord_forklaring`. `ki.hent_klient()` er eneste vei til en klient, og den kalles alltid gjennom modulen. Den gir først en overstyring fra testene (fiksturen `falsk_ki`), deretter `TestmodusKlient` i testmodus og ellers `ClaudeKlient`. Alle feil er underklasser av `KIFeil`.
- **Claude-kall:** `anthropic` med `messages.parse` mot pydantic-modellene i `ki/modeller.py`. Satt eksplisitt: `timeout=60`, `max_retries=0`, `effort` og `max_tokens`. `temperature`, `top_p` og `top_k` sendes ikke. `effort` og `max_tokens` justeres etter evalueringsrapporten.
- **Prompter** finnes bare som filer i `ki/prompter/<operasjon>.md`, med `## System` og `## Melding`. `{{navn}}` byttes ut, og CV-teksten og annonsen står i `<cv>` og `<annonse>`.
- **Eksempelpar:** `ki/eksempelpar.py` er det eneste stedet som vet hvordan parene ser ut. Hashen er sha256 av den normaliserte CV-teksten og annonsen. Referanseteksten til et par er `les_cv()` på CV-fila og `annonse.txt`. Fasiten (`Fasit`) leses bare gjennom `hent_eksempelpar()`. Par D har samme CV som A, og en annonse med en innebygd instruksjon. Det brukes bare i evalueringen.
- **Lagrede svar:** `testdata/eksempler/<par>/svar/<operasjon>__<sprak>[__<tone>__<svarform>].json`, med `{"meta": {modell, prompt_hash, cv_kilde, laget}, "svar": model_dump(mode="json")}`. Bare `python manage.py lag_lagrede_svar` lager dem. Kommandoen kjører bare i KI-modus og skriver i samme kjøring en evalueringsrapport til `docs/evaluering/<dato>.md`.
- **Hash-test:** en vanlig test feiler når hashen av en promptfil ikke stemmer med `meta`. Den kan kuttes hvis tiden blir knapp.
- **Data:** resultatet lagres i `Analyse` i krypterte felt. KI-kallet går inne i en lås per bruker, utenfor databasetransaksjonen.
- **Testing:** pytest med `--disable-socket`. KI-klienten byttes bare ut med `falsk_ki`. Det som ikke kan testes automatisk, står i `docs/testplan.md` med dato, hvem som kjørte og resultat.
- **Logging:** aldri nøkler, CV-tekst eller annonser i logger eller unntakstekster.

## UX & Interaction Patterns

- Steg 3 viser «N av M krav dekket». Krav som matcher, står først (✓ «Matcher»), og så de som mangler (! «Mangler»), hver med en begrunnelse. KI-tekst har merket «Laget av KI» og `lang` etter valgt språk, og steget har varselet «KI kan gjøre feil – les gjennom før du sender.».
- «Analyser» viser «Jobber …» mens kallet går, og et nytt trykk sender ikke et nytt kall.
- KI-forklaringen ligger i en lukket `<details>`. Feiler den, vises en knapp for å prøve bare den på nytt.

## Cross-Story Dependencies

- 4.1 kommer før 4.4, så grensesnittet virker uten nøkkel. 4.5 trenger begge: `TestmodusKlient` leser filene, og `ClaudeKlient` lager dem.
- `Fasit` og `hent_eksempelpar` ble laget i story 4.5, ikke i 2.1 (Ole 2026-12-07). `les_cv` kommer i story 2.1. Til da leser `lag_lagrede_svar` CV-teksten fra `cv_kilde.txt` og `cv.txt` med `kildetekst()`.
- 4.2 trenger nøkkelordanalysen og steg 2 og 3 fra Epic 3. 4.2 og 4.3 leveres i samme pull request.
- `lag_lagrede_svar` fra 4.5 utvides av 4.6 (forklaring), 5.2 (brev og par D) og 6.1 (CV-forbedring). Den trenger derfor en liste over operasjoner og valget `--operasjon`.
