---
title: 'Story 0.3: Felles sideramme og designtokens'
type: 'feature'
created: '2026-12-02'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'adaa031bf2005a033c8f3981be10079e141dc5c5'
context:
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/DESIGN.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-0-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Det finnes ingen sider, maler eller CSS. Epic 1, 2 og 5 trenger samme ramme, farger, testmodus-banner og felles komponenter, og uten dem lager hver story sin egen `base.html` (AD-21).

**Approach:** Lag designtokens fra `DESIGN.md` som CSS-variabler, `base.html` med landemerker og testmodus-banner via en context processor, åtte maldeler i `templates/felles/`, `komponenter.css`, `skjema.js` for venteknappen og fokus, og en enkel startside. Krav: FR-9, NFR-7, NFR-8, UX-DR1 – UX-DR7, UX-DR29, UX-DR30, UX-DR36.

## Boundaries & Constraints

**Always:**
- Ingen skrift, ikoner, skript eller CSS fra nettet. Systemskrift (AD-15, UX-DR1).
- Alle verdier i `tokens.css` står i `rem`, aldri `px`. Lys verdi på `:root`, `-dark`-variant på `:root` og byttet inn under `prefers-color-scheme: dark`. Ingen bryter.
- Banneret vises bare når `kjerne.testmodus.er_testmodus()` er sann. Malene leser variabelen fra context processoren og aldri `settings` (AD-14).
- Skjemaer sendes til malene som context-variabelen `skjema`. `base.html` setter «Feil: » først i `<title>` når `skjema.errors` finnes, og `feiloppsummering.html` lister feilene fra `skjema`.
- Appen virker i hovedsak uten JavaScript (UX-DR36). `skjema.js` legges til med `defer`.
- Tekst brukeren ser, er på norsk med æ, ø og å. Navn i koden er uten (AD-16).

**Never:**
- Ingen innlogging, «Min konto», «Logg ut», steg-sider eller URL-er for Epic 1 og 2. Topplinjen viser bare appnavnet til Epic 1.
- Ingen endring av `kjerne/meldinger.py`, `ki/` eller modeller (det er story 0.4).
- Ingen UI-rammeverk eller byggeverktøy for CSS og JavaScript.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Testmodus | `er_testmodus()` sann, ikke innlogget | Banneret «Testmodus: appen bruker lagrede KI-svar. Prøv eksempel A, B eller C i steg 1.» øverst i `<header>` | N/A |
| KI-modus | `er_testmodus()` usann | Ingen banner | N/A |
| Fremdrift | `aktivt_steg=3`, `siste_steg=3` | Steg 1 og 2 er lenker med «(fullført)». Steg 3 har `aria-current="step"`. Steg 4 er tekst med skjult «(ikke tilgjengelig ennå)» | N/A |
| Tilbake til steg 1 | `aktivt_steg=1`, `siste_steg=3` | Steg 2 er lenke (fullført), steg 1 aktivt, steg 3 og 4 låst. Lenke når nr < `siste_steg` og ikke aktivt | N/A |
| Skjema med feil | `skjema` med feil på ett felt og én feil uten felt | Tittelen starter med «Feil: ». Boksen «Noe må rettes» lenker til `#id_<felt>` og viser feilen uten felt som tekst | N/A |
| Uten feil | `skjema` uten feil, eller ingen `skjema` | Ingen «Feil: », ingen boks | N/A |

**Beslutninger (Henrik, 2026-12-02):**
- `/` viser en enkel startside (`kjerne:start`) med `base.html`, banneret, `h1` «Søknadshjelpen» og én setning om hva appen gjør, og at innlogging kommer. Story 2.2 erstatter den (AD-22). Det lages ingen komponentside.
- Spec-en beholdes hel selv om den er over 1 600 tokens, fordi gruppa godkjente 0.3 som én story.

</frozen-after-approval>

## Code Map

- `app/config/settings.py` -- `TEMPLATES["DIRS"] = [BASE_DIR / "templates"]`, context processoren `kjerne.context_processors.testmodus`, og `STATICFILES_DIRS = [BASE_DIR / "static"]`. Ellers urørt.
- `app/config/urls.py` -- tom i dag. Får `path("", include("kjerne.urls"))`, med `app_name = "kjerne"` og navnet `kjerne:start` (AD-21).
- `app/kjerne/testmodus.py` -- `er_testmodus()` gjenbrukes. Ikke endre den.
- `app/tests/test_innstillinger.py::test_forsiden_svarer_med_djangos_velkomstside` -- erstattes av en test for startsiden.
- `app/tests/test_arkitektur.py` -- reglene gjelder fortsatt. `override_settings(TESTMODUS=False)` er lov i tester.
- `README.md` -- linjen om at `localhost:8000` viser Djangos velkomstside, og mappestrukturen (`templates/`, `static/`), oppdateres.
- `_bmad-output/.../mockups/key-steg1-testmodus.html` -- referanse for HTML og CSS for banner, topplinje, fremdrift, kort, knapper og felt. `DESIGN.md` går foran ved uenighet.
- `kjerne/meldinger.py` finnes ikke ennå (story 0.4). Tekstene står i malene i 0.3.

## Tasks & Acceptance

**Execution:**
- [ ] `app/static/css/tokens.css` -- alle `colors`, `typography`, `rounded` og `spacing` fra `DESIGN.md` som `--farge-*`, `--skrift-*`, `--hjorne-*` og `--avstand-*` i `rem`, med `-dark` og `prefers-color-scheme: dark` -- UX-DR1
- [ ] `app/static/css/komponenter.css` -- grunnstil og komponentene i DESIGN.md: hopp-lenke, banner, topplinje, fremdrift, knapper (hoved, sekundær, fare, opptatt med indikator), lenker, kort, felt, feiloppsummering, KI-varsel, KI-merke, fokusring, midtkolonne på maks 45rem med marg 1rem / 1.5rem fra 37.5em, `forced-colors` og `prefers-reduced-motion` -- UX-DR2 – UX-DR7, UX-DR36
- [ ] `app/static/js/skjema.js` -- en knapp med `data-ki` i et skjema: ved innsending `aria-disabled="true"`, teksten «Jobber …» med indikator, stopper nye innsendinger, og skriver status i `aria-live`-området. Ved lasting: fokus til `.feiloppsummering` hvis den finnes, ellers til `h1` -- UX-DR29, UX-DR30, AD-12
- [ ] `app/templates/base.html` -- `lang="nb"`, `viewport`, CSS og `skjema.js`, «Hopp til innhold», `<header>` med banner og topplinje, `<nav aria-label="Fremdrift">` bare når `aktivt_steg` finnes, `<main id="innhold">`, et `aria-live="polite"`-område fra start, og blokkene `tittel` og `innhold` -- UX-DR2
- [ ] `app/templates/felles/{topplinje,testmodus_banner,fremdriftslinje,knapperad,feiloppsummering,ki_varsel,ki_merke,bekreftelse}.html` -- de åtte maldelene. Fremdriften bruker `kjerne.fremdrift`. `knapperad` tar `tilbake_url`, `hovedknapp` og `ki` (gir `data-ki` og «Dette tar vanligvis 10–30 sekunder»). `bekreftelse` tar tekst, knapp, `fare` og `avbryt_url` -- AD-15
- [ ] `app/kjerne/fremdrift.py` -- de fire stegene (navn, kortnavn, sti fra AD-22) og `lag_fremdrift(aktivt_steg, siste_steg)` med status `fullfort`, `aktivt` eller `last` -- UX-DR7
- [ ] `app/kjerne/context_processors.py` -- `testmodus(request)` gir `{"testmodus": er_testmodus()}` -- FR-9, UX-DR4
- [ ] `app/kjerne/{urls,views}.py` + `app/templates/kjerne/start.html` -- den enkle startsiden på `/` (se beslutningene) -- UX-DR5
- [ ] `app/kjerne/tests/` og `app/tests/` -- tester for matrisen. I tillegg: `tokens.css` har hver farge og verdi fra front matter i `DESIGN.md` og ingen `px`. Ingen `http://`, `https://` eller `//` i `templates/` og `static/`. Alle åtte maldelene og `base.html` vises uten feil for en bruker som ikke er logget inn. Startsiden har én `h1`, `lang="nb"`, «Hopp til innhold» og banneret -- NFR-2
- [ ] `docs/testplan.md` -- ny: manuell sjekk av 320 px, 200 % zoom, trykkflater på 44 × 44 px, fokusring, mørk modus og `forced-colors`, med kolonnene dato, hvem og resultat. Radene står som «ikke kjørt» til Henrik har sjekket -- AD-17
- [ ] `README.md` -- forsiden og mappestrukturen, se Code Map -- NFR-1

**Acceptance Criteria:**
- Given `runserver` i testmodus, when `/` åpnes, then vises startsiden med banneret, uten feil i konsollen og uten forespørsler til andre domener
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, også testene fra story 0.1
- Given `docs/testplan.md`, when Henrik har sjekket startsiden for hånd, then står dato, navn og resultat der

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

- Tokens med norske prefikser (`--farge-aksent`), fordi resten av koden er på norsk. Navnene ellers følger `DESIGN.md` (`--farge-mangler-bg`). Testen leser front matter i `DESIGN.md` med en enkel regex, siden PyYAML ikke står i `requirements.txt`.
- Mediespørringer kan ikke bruke CSS-variabler, så bruddpunktet står som `37.5em` (600 px).
- `skjema.js` bruker `aria-disabled` og ikke `disabled`, så knappen beholder fokus og verdien sendes med.
- Tekstene i `ki_varsel.html` og banneret står i malene. Når `kjerne/meldinger.py` finnes (0.4), kan de flyttes dit. Det føres i `deferred-work.md`.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alle grønne
- `cd app && .venv/bin/python manage.py check` -- expected: ingen feil
- `grep -rnE "https?://|//[a-z]" app/templates app/static` -- expected: ingen treff utenom kommentarer

**Manual checks:**
- `runserver` og `/` i nettleseren på 320 px og 200 % zoom, med tastatur, i mørk modus. Føres i `docs/testplan.md` av Henrik.
