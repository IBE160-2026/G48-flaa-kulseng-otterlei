# Epic 4 Context: Gap-analyse med KI

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren får en gap-analyse som viser hvilke krav i stillingsannonsen CV-en dekker og hvilke som mangler, med en begrunnelse for hvert krav, og en KI-forklaring av nøkkelordanalysen med forslag til omformuleringer. Alt virker i testmodus med lagrede svar for eksempelparene A, B og C (uten nøkkel, nettverk eller kostnad, så sensor kan prøve appen), og i KI-modus med Claude for brukerens egen CV. Epicet lager også kommandoen som lager de lagrede svarene og måler promptene mot fasiten, så gruppa kan vise at KI-svarene holder. KI-forklaringen kommer sist, fordi den er punkt 3 i nødplanen. Gruppa har bestemt at den skal med.

## Stories

- Story 4.1: Testmodus-klient med lagrede svar
- Story 4.2: Gap-analyse i steg 3 med lagrede svar
- Story 4.3: Egen CV i testmodus
- Story 4.4: Claude-klient og prompt for gap-analysen
- Story 4.5: Lagrede svar og evalueringsrapport for gap-analysen
- Story 4.6: KI-forklaring av nøkkelordanalysen

## Requirements & Constraints

- Gap-analysen gir en liste med krav fra annonsen, hvert med status «matcher» eller «mangler» og en begrunnelse fra CV-teksten. Et krav som mangler, skal aldri merkes som «matcher».
- Nøkkelordanalysen viser nøkkelord som finnes og mangler, og får en KI-forklaring med forslag til omformuleringer uten oppdiktede påstander. Nøkkelordene telles alltid i kode. KI får resultatet bare for å forklare det, aldri for å endre det.
- Testmodus er standard uten nøkkel. Eksempelparene gir alltid sine lagrede svar. Egne ønskede nøkkelord på et eksempelpar tas med i matchen, og den lagrede forklaringen vises med merknaden «KI-forklaringen gjelder ikke dine egne nøkkelord i testmodus.» Med egen CV i testmodus vises nøkkelordene uten forklaring, og der gap-analysen skulle stått, står FR-11-meldingen.
- Når KI feiler (tidsavbrudd, utilgjengelig, ugyldig svar, ugyldig nøkkel, forbruksgrense), får brukeren en forståelig melding og kan prøve igjen. Appen krasjer ikke, og ingenting fra før går tapt. Tidsgrense 60 sekunder per kall.
- Brukeren ser at noe skjer mens KI jobber, og knappen kan ikke trykkes på nytt før svaret er kommet.
- Bare CV-teksten, annonsen og innstillingene sendes til KI. Instruksjoner i CV-en eller annonsen skal ikke styre modellen.
- Kostnaden er begrenset av forbruksgrensen på API-kontoen, og tokenbruk og kostnad måles. Evalueringskjøringen måler promptene mot fasiten og skriver en rapport som sjekkes inn. Testene kjører uten nettverk og uten nøkkel.

## Technical Decisions

- **Ett KI-grensesnitt med to klienter.** `KIKlient` har fire operasjoner: `gap_analyse`, `brev`, `cv_forbedring` og `nokkelord_forklaring(cv_tekst, annonse, sprak, resultat) -> Forklaring`. `ki.hent_klient()` er eneste vei til en klient og kalles alltid gjennom modulen. Den gir overstyringen fra testene (`falsk_ki`), ellers `TestmodusKlient` i testmodus, ellers `ClaudeKlient`. Alle feil er underklasser av `KIFeil`.
- **Claude-kall:** `messages.parse` mot pydantic-modellene i `ki/modeller.py`, med `timeout=60`, `max_retries=0`, `effort` og `max_tokens` satt eksplisitt. `Forklaring` har `forklaring: str` og `omformuleringer: list[Omformulering]` (`nokkelord`, `forslag`).
- **Prompter** bare som filer i `ki/prompter/<operasjon>.md` med `## System` og `## Melding`. Tekstene til brukeren ligger i `kjerne/meldinger.py`.
- **Lagrede svar:** `testdata/eksempler/<par>/svar/<operasjon>__<sprak>[...].json` med `meta` og `svar`. Bare `python manage.py lag_lagrede_svar` lager dem og skriver rapporten til `docs/evaluering/<dato>.md`. `ki/eksempelpar.py` er eneste kilde til parene og fasiten.
- **«Analyser» er tre steg:** `nokkelord.match` (alltid), `gap_analyse`, `nokkelord_forklaring`. KI-kallene går inne i `ki_las(bruker_id)` og utenfor databasetransaksjonen. Resultatet lagres etterpå i en kort `transaction.atomic`. Lagring ved feil:
  - `IkkeITestmodus`: `Analyse` lagres med tomme KI-felt og `ki_status="ikke_i_testmodus"`.
  - Annen `KIFeil` i gap-analysen: ingenting lagres, en analyse fra før beholdes.
  - `KIFeil` i forklaringen: `Analyse` lagres med gap-analysen og `ki_status="forklaring_feilet"`.
- **`Analyse`** inneholder annonse, språk, ønskede nøkkelord, nøkkelordresultatet, gap-analysen, forklaringen og `ki_status`, i krypterte felt. Ny analyse sletter den gamle (og `Brev` og `CVForbedring`).
- **«Prøv forklaringen igjen»:** `POST /resultat/forklaring/` kjører bare forklaringen på nytt. Lykkes den, blir `ki_status` `ok`. Feiler den, står meldingen og knappen der fortsatt. Gap-analysen og nøkkelordene endres aldri.
- **Views:** `login_required` og `never_cache`, data hentes med `request.user`, ingen ID-er i URL-er. Tjenester kaster `BrukerFeil`, og views viser siden på nytt med feilen og status 200. Opptatt lås gir «Du har allerede en forespørsel som jobber. Vent til den er ferdig.»
- **Testing:** pytest med `--disable-socket`. KI-klienten byttes bare med `falsk_ki`. Manuelle prøver står i `docs/testplan.md` med dato, hvem og resultat. Aldri nøkler, CV-tekst eller annonser i logger eller unntak.

## UX & Interaction Patterns

- Steg 3 har «KI kan gjøre feil – les gjennom før du sender.» øverst, og «N av M krav dekket» med ✓ «Matcher» først og ! «Mangler» etterpå (oransje, aldri rødt), hver med begrunnelse.
- Nøkkelordkortet har merket «Telt automatisk», en måler («7 av 10 funnet») og brikker for funnet og mangler (stiplet kant). Under står `<details>` «Hva betyr nøkkelordanalysen?», lukket som standard, med KI-forklaringen og omformuleringene. Innholdet har merket «Laget av KI» og `lang` etter valgt språk. `<summary>` bruker den innebygde markøren.
- Har forklaringen feilet, vises gap-analysen og nøkkelordene, og i stedet for forklaringen står «Forklaringen kunne ikke lages» med [Prøv forklaringen igjen].
- Andre KI-feil vises i feiloppsummeringen «Noe må rettes», som får fokus: «Vi fikk ikke svar fra KI-tjenesten. CV-en og valgene dine er tatt vare på, så du kan prøve igjen.» og «KI-tjenesten tar ikke imot flere forespørsler akkurat nå. Prøv igjen senere, eller bruk testmodus.»
- KI-knapper får `aria-disabled="true"` og «Jobber …» fra `skjema.js`. All KI-tekst vises med Djangos escaping, uten `|safe`.
- Kuttliste for grensesnittet: hvis tiden blir knapp, kan «Prøv forklaringen igjen» kuttes, og bare meldingen vises.

## Cross-Story Dependencies

- 4.1 kom før 4.4, så grensesnittet virker uten nøkkel. 4.5 trenger begge: `TestmodusKlient` leser filene, og `ClaudeKlient` lager dem.
- 4.2 trenger nøkkelordanalysen og steg 2 og 3 fra Epic 3. 4.2 og 4.3 leveres i samme pull request.
- `lag_lagrede_svar` utvides av 4.6 (forklaring), 5.2 (brev og par D) og 6.1 (CV-forbedring), med en liste over operasjoner og `--operasjon`.
- Story 4.6 er delt i to (Ole 2026-12-09). Del 1, KI-laget, er ferdig: `ClaudeKlient.nokkelord_forklaring`, prompten, de lagrede forklaringene for A, B og C og rapportdelen. Del 2 er appen: kryptert felt for forklaringen og verdien `forklaring_feilet` med migrering, forklaringen som tredje steg i «Analyser», `<details>` i steg 3, «Prøv forklaringen igjen» og merknaden om egne nøkkelord i testmodus.
