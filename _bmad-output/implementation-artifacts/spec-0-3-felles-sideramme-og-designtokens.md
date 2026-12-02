---
title: 'Story 0.3: Felles sideramme og designtokens'
type: 'feature'
created: '2026-12-02'
status: 'done'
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
| Tilbake til steg 1 | `aktivt_steg=1`, `siste_steg=3` | Steg 2 og 3 er lenker (fullført), steg 1 aktivt, steg 4 låst. Lenke når nr ≤ `siste_steg` og ikke aktivt | N/A |
| Ugyldig kombinasjon | `siste_steg` < `aktivt_steg`, eller utenfor 1–4 | Ingen fremdriftslinje lages | `ValueError` |
| Skjema med feil | `skjema` med feil på ett felt og én feil uten felt | Tittelen starter med «Feil: ». Boksen «Noe må rettes» lenker til `#id_<felt>` og viser feilen uten felt som tekst | N/A |
| Uten feil | `skjema` uten feil, eller ingen `skjema` | Ingen «Feil: », ingen boks | N/A |

**Beslutninger (Henrik, 2026-12-02):**
- `/` viser en enkel startside (`kjerne:start`) med `base.html`, banneret, `h1` «Søknadshjelpen» og én setning om hva appen gjør, og at innlogging kommer. Story 2.2 erstatter den (AD-22). Det lages ingen komponentside.
- Spec-en beholdes hel selv om den er over 1 600 tokens, fordi gruppa godkjente 0.3 som én story.
- **Endret etter gjennomgang 1:** Alle steg brukeren kan nå, er lenker i fremdriftslinjen: nr ≤ `siste_steg` og ikke det aktive. Før var regelen nr < `siste_steg`, som ga «ikke tilgjengelig ennå» på et steg som finnes. Henrik valgte også å rette spec-en og sende målrettede rettinger i stedet for å rulle koden tilbake.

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
- [x] `app/static/css/tokens.css` -- alle `colors`, `typography`, `rounded` og `spacing` fra `DESIGN.md` som `--farge-*`, `--skrift-*`, `--hjorne-*` og `--avstand-*` i `rem`, med `-dark` og `prefers-color-scheme: dark` -- UX-DR1
- [x] `app/static/css/komponenter.css` -- grunnstil og komponentene i DESIGN.md: hopp-lenke, banner, topplinje, fremdrift, knapper (hoved, sekundær, fare, opptatt med indikator), lenker, kort, felt, feiloppsummering, KI-varsel, KI-merke, fokusring, midtkolonne på maks 45rem med marg 1rem / 1.5rem fra 37.5em, `forced-colors` og `prefers-reduced-motion` -- UX-DR2 – UX-DR7, UX-DR36
- [x] `app/static/js/skjema.js` -- en knapp med `data-ki` i et skjema: ved innsending `aria-disabled="true"`, teksten «Jobber …» med indikator, stopper nye innsendinger, og skriver status i `aria-live`-området. Ved lasting: fokus til `.feiloppsummering` hvis den finnes. Ellers fokus til `h1` bare på stegsider (når `aktivt_steg` finnes) og bare når adressen ikke har et `#`-fragment. Andre sider beholder vanlig fokus, så banneret og «Hopp til innhold» kommer først -- UX-DR29, UX-DR30, AD-12
- [x] `app/templates/base.html` -- `lang="nb"`, `viewport`, CSS og `skjema.js`, «Hopp til innhold», `<header>` med banner og topplinje, `<nav aria-label="Fremdrift">` bare når `aktivt_steg` finnes, `<main id="innhold">`, et `aria-live="polite"`-område fra start, og blokkene `tittel` og `innhold` -- UX-DR2
- [x] `app/templates/felles/{topplinje,testmodus_banner,fremdriftslinje,knapperad,feiloppsummering,ki_varsel,ki_merke,bekreftelse}.html` -- de åtte maldelene. Fremdriften bruker `kjerne.fremdrift`. `knapperad` tar `tilbake_url`, `hovedknapp` og `ki` (gir `data-ki` og «Dette tar vanligvis 10–30 sekunder»). `bekreftelse` tar tekst, knapp, `fare` og `avbryt_url` -- AD-15
- [x] `app/kjerne/fremdrift.py` -- de fire stegene (navn, kortnavn, sti fra AD-22) og `lag_fremdrift(aktivt_steg, siste_steg)` med status `fullfort`, `aktivt` eller `last` -- UX-DR7
- [x] `app/kjerne/context_processors.py` -- `testmodus(request)` gir `{"testmodus": er_testmodus()}` -- FR-9, UX-DR4
- [x] `app/kjerne/{urls,views}.py` + `app/templates/kjerne/start.html` -- den enkle startsiden på `/` (se beslutningene) -- UX-DR5
- [x] `app/kjerne/tests/` og `app/tests/` -- tester for matrisen. I tillegg: `tokens.css` har hver farge og verdi fra front matter i `DESIGN.md` og ingen `px`. Ingen `http://`, `https://` eller `//` i `templates/` og `static/`. Alle åtte maldelene og `base.html` vises uten feil for en bruker som ikke er logget inn. Startsiden har én `h1`, `lang="nb"`, «Hopp til innhold» og banneret -- NFR-2
- [x] `docs/testplan.md` -- ny: manuell sjekk av 320 px, 200 % zoom, trykkflater på 44 × 44 px, fokusring, mørk modus og `forced-colors`, med kolonnene dato, hvem og resultat. Radene står som «ikke kjørt» til Henrik har sjekket -- AD-17
- [x] `README.md` -- forsiden og mappestrukturen, se Code Map -- NFR-1

**Acceptance Criteria:**
- Given `runserver` i testmodus, when `/` åpnes, then vises startsiden med banneret, uten feil i konsollen og uten forespørsler til andre domener
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, også testene fra story 0.1
- Given `docs/testplan.md`, when Henrik har sjekket startsiden for hånd, then står dato, navn og resultat der

## Implementation Notes

- **Tokennavn:** navnene i `DESIGN.md` er oversatt: `background` → `bakgrunn`, `surface` → `flate`, `text` → `tekst`, `text-muted` → `tekst-dempet`, `border` → `kant`, `field-border` → `feltkant`, `accent` → `aksent`, `on-accent` → `pa-aksent`, `match` → `matcher`, `missing` → `mangler`, `danger` → `fare`, `on-danger` → `pa-fare`, og `-bg` og `-dark` beholdes. Typografiroller: `overskrift`, `overskrift-liten`, `brodtekst`, `liten`, `etikett`, `merke`, `brev`, med `-storrelse`, `-vekt`, `-linjehoyde` og `-sperring`. Hjørner: `--hjorne-liten`, `--hjorne` (DEFAULT) og `--hjorne-full` (`624.9375rem`, altså 9999 px). Avstander: `--avstand-1` – `--avstand-7`, `--avstand-innhold-maks`, `--avstand-marg-mobil` og `--avstand-marg-pc`. Oversettelsen står i `tests/test_designtokens.py`.
- **Fremdriftslinjen i malen:** en mal kan ikke kalle `lag_fremdrift(aktivt_steg, siste_steg)` direkte, så `kjerne/templatetags/sideramme.py` har taggen `{% lag_fremdrift aktivt_steg siste_steg as stegliste %}`. Mangler `siste_steg`, brukes det aktive steget. Kortnavnet har `aria-hidden`, og det fulle navnet er skjult for øyet under 37.5em, så skjermlesere leser «Steg 2: Annonse og valg (fullført)».
- **Feiloppsummeringen** tas inn av `base.html` øverst i `<main>`, så sidene skal ikke ta den inn selv. Lenkene bruker `felt.auto_id` (`id_<felt>`), som også finnes på beholderen til radioknapper. Feil uten felt står først.
- **`ki_merke.html`** tar `telt_automatisk` (sann gir «Telt automatisk», ellers «Laget av KI»), så tekstene står i malen og ikke i viewene.
- **`skjema.js`** skriver «…» og «–» som `\u2026` og `\u2013`, så teksten blir riktig uansett tegnkoding. Ved `pageshow` fra hurtigbufferen (tilbakeknappen) settes knappen tilbake. `<link rel="icon" href="data:,">` i `base.html` hindrer en forespørsel etter `favicon.ico`.
- **Startsiden** godtar bare GET og HEAD (`require_safe`).
- **Fokus ved lasting:** `skjema.js` gir `.feiloppsummering` fokus når den finnes, ellers `h1` bare på stegsider (`<main data-steg>`, satt av `base.html` når `aktivt_steg` finnes) og bare uten `#`-fragment i adressen.
- **Sjekket i headless Chrome (Claude, ikke Henriks manuelle sjekk):** ingen vannrett rulling på 320 px og 200 % zoom, fokus til feiloppsummeringen, knappen får `aria-disabled`, «Jobber …» og indikator, andre trykk stoppes, og ingen forespørsler utenom `localhost`.

## Spec Change Log

- **Gjennomgang 1 (2026-12-02), intent_gap og bad_spec. Koden er ikke rullet tilbake, etter Henriks valg.**
  - **Funn:** Regelen nr < `siste_steg` ga «ikke tilgjengelig ennå» på et steg brukeren kan nå (B5, E4). Fokus til `h1` på alle sider gjorde at skjermlesere hoppet over banneret og «Hopp til innhold» (B1).
  - **Endret:** Regelen i matrisen er endret til nr ≤ `siste_steg` (Henriks beslutning). En ny rad gir `ValueError` når `siste_steg` < `aktivt_steg`. Fokusregelen i oppgaven for `skjema.js` gjelder nå bare stegsider og sider uten `#`-fragment.
  - **Unngår:** feil status for skjermlesere og en fokusflytting som skjuler testmodus-banneret.
  - **KEEP:** tokens, CSS, maldelene, testene og resten av `skjema.js` beholdes slik de er.

## Review Triage Log

Gjennomgang 1 (2026-12-02), tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V).

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| B5, E4: Et steg brukeren kan nå, vises som låst og «ikke tilgjengelig ennå» | medium | Med `lag_fremdrift(1, 3)` er steg 3 `last`, selv om analysen finnes | intent_gap → Henrik: nr ≤ `siste_steg` |
| B1, B2: Fokus til `h1` på alle sider hopper over banneret, og testplanen sier to ting som ikke går sammen | medium | `settFokus()` kjøres på hver side. EXPERIENCE.md sier «når et nytt steg er lastet» | bad_spec → spec rettet, patch |
| E11: Fokus til `h1` overstyrer et `#`-fragment i adressen | low | `settFokus()` ser ikke på `location.hash`. Rettes sammen med B1 | patch |
| V-annet, B6, E3: `siste_steg` < `aktivt_steg` godtas | low | `lag_fremdrift(3, 1)` gir låste steg før det aktive. Én linje å rette | patch |
| E1: `siste_steg=0` blir stille til det aktive steget | low | `if siste_steg` behandler 0 som tomt. Rettingen er én linje (`in (None, "")`) | patch |
| V1: Reserven i taggen når `siste_steg` mangler, testes ikke | low | Alle testene sender `siste_steg` | patch |
| B9, E15: `id="ki-ventetid"` blir duplisert når to KI-knapperader står på samme side | medium | Steg 3 har både «Vis forslag til CV-en» og «Lag søknad». Punktum mangler også | patch |
| B8: `aria-labelledby` på en vanlig `<div>` | low | ARIA tillater ikke navn på generic-rollen. Rettes med `role="region"` | patch |
| B3: Testplanen sjekker ikke siden uten JavaScript (UX-DR36) | low | Ingen rad for det | patch |
| V2, B4: `skjema.js` (venteknappen og fokus til feiloppsummeringen) sjekkes verken automatisk eller for hånd | medium | Det finnes ingen JS-testløper, og ingen side bruker `data-ki` ennå. Radene legges inn i testplanen som «venter på første side med KI-knapp» | patch (rader i testplanen) |
| E7: En annen handler har kalt `preventDefault` | low | Knappen blir stående opptatt uten at noe sendes. Én linje å rette | patch |
| E16: Binære filer i `static/` får testen for nettadresser til å krasje | low | Fonter og bilder kommer senere. Rettes ved å begrense til tekstfiler | patch |
| B13: Sjekkene for «Min konto» og «Logg ut» kan aldri feile | low | Ingen mal har strengene. Sjekkene slettes | patch |
| B11: Stiene i fremdriftslinjen er hardkodet og gir 404 i dag | low | Lenkene vises bare på stegsider, som kommer i Epic 2. Story 2.2 bytter til `reverse()` | defer |
| B7, E5: Feiloppsummeringen lenker til beholderen for radioknapper, og skjulte felt tas med | low | Django gir beholderen `id_<felt>`, så lenken virker. Feil på skjulte felt er sjeldne | avvist |
| B8b: Bare én `skjema` per side får feiloppsummering | low | Ingen side har to skjemaer ennå. Kan løses i Epic 1 (Min konto) | avvist |
| B10: CSS for felt uten noen maldel, og stil for en lenke i banneret som ikke finnes | low | CSS-en er klar til skjemaene i Epic 1 og 2 og gjør ingen skade | avvist |
| B12: KI-logg mangler i diffen | false | Den lages sammen med PR-en | avvist |
| E2: Fremdriftslinjen uten `aktivt_steg` krasjer | false | `base.html` tar den bare inn når `aktivt_steg` finnes | avvist |
| E6: Et formset uten feil gir «Feil: » | low | Ingen side sender et formset som `skjema` | avvist |
| E8: Skjemaet blir stående låst hvis brukeren stopper innlastingen | low | Sjelden. Rettingen ville krevd en tidsavbrudd-løsning | avvist |
| E9: Nettlesere uten `SubmitEvent.submitter` | low | Alle nettlesere i bruk i dag støtter det | avvist |
| E10: `data-ki` på `<input type=submit>` eller en knapp med ikon | low | Maldelene bruker `<button>` med tekst | avvist |
| E12: Bekreftelsen kan sendes to ganger ved dobbeltklikk | low | Andre gang finnes ingenting å slette, og siden sendes videre | avvist |
| E13, E14: `avbryt_url` eller `hovedknapp` mangler i context | low | Det er en programmeringsfeil, og den synes med en gang | avvist |
| E17: Negative px-verdier i DESIGN.md | false | Det finnes ingen | avvist |
| E18: Regexen for `//` fanger ikke alle former | low | Dekker de vanlige formene | avvist |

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
