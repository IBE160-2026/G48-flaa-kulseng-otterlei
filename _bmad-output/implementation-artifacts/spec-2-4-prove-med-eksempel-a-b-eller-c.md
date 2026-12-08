---
title: 'Story 2.4: Prøve med eksempel A, B eller C'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '962edcbb6a84dc58b5b8f64c9fbc04b0402c3fd2'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Testmodus-banneret ber sensor prøve eksempel A, B eller C i steg 1, men det finnes ingen knapper. Sensor må ha en egen CV-fil for å prøve appen.

**Approach:** I testmodus viser steg 1 «… eller prøv med et eksempel:» med knapper for A, B og C ved opplastingen. Et trykk sender `POST /eksempel/<par>/`, som lagrer parets CV med `dokumenter.tjenester.lagre_cv` og sender tilbake til steg 1, der teksten vises. Krav: FR-9, FR-10. UX-DR10. Styres av AD-2, AD-6, AD-14, AD-22.

## Boundaries & Constraints

**Always:**
- Viewet ligger i `analyse/`, fordi `dokumenter` aldri importerer `ki`. Views importerer aldri `ki` heller (AD-2), så `analyse/tjenester.py` henter paret med `ki.eksempelpar.hent_eksempelpar` og lagrer det med `dokumenter.tjenester.lagre_cv(bruker, cv_fil.name, cv_fil.read_bytes())`. CV-teksten er da `les_cv()` på parets CV-fil (AD-6).
- Bare A, B og C, og bare i testmodus (`kjerne.testmodus.er_testmodus()`, AD-14). Ellers gir `POST` 404, og ingenting lagres. D brukes bare i evalueringen.
- Har brukeren en CV, erstattes den som ved opplasting, og `CASCADE` sletter analysen (AD-8).
- `never_cache`, `require_POST` og `login_required`, med metoden sjekket før innloggingen. Etter lagring Post/Redirect/Get til `/cv/` (UX-DR35). Data bare med `request.user`.
- Knappene står bare i opplastingstilstanden i steg 1 (uten CV, eller med `?ny=1`), og bare i testmodus. De er knapper uten felt, så feiloppsummeringen og regelen om ett skjema med feil per tilstand (#63 B8b) er uendret.

**Never:**
- Ikke endre `analyse.tjenester.siste_steg` eller `/` (issue #125). Ikke fylle inn annonsen (Epic 3, `finn_eksempelpar`). Ikke sletting (2.5).
- Ingen JavaScript, og ingen tilstand i økten.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Knappene | testmodus, `GET /cv/` uten CV eller med `?ny=1` | «… eller prøv med et eksempel:» og knappene A, B og C | N/A |
| KI-modus | `TESTMODUS=False`, `GET /cv/` | Ingen knapper | N/A |
| Lagret CV | testmodus, `GET /cv/` med CV | Ingen knapper («Vil du bruke …?»-tilstanden) | N/A |
| Velg C | testmodus, `POST /eksempel/C/` | CV-en fra `C/cv.pdf` lagres, 302 til `/cv/`, og steg 1 viser «Vil du bruke cv.pdf?» med teksten fra to-kolonne-CV-en | N/A |
| Velg B | `POST /eksempel/B/` | `B/cv.txt` lagres | N/A |
| Erstatter | CV og `Analyse` finnes, `POST /eksempel/A/` | Ny CV, analysen er slettet | N/A |
| KI-modus | `TESTMODUS=False`, `POST /eksempel/A/` | 404 | ingenting lagres |
| D og ukjent | testmodus, `POST /eksempel/D/`, `/eksempel/a/`, `/eksempel/X/` | 404 | ingenting lagres |
| Feil metode | `GET`/`HEAD`/`PUT /eksempel/A/`, også uten innlogging | 405 | N/A |
| Uten innlogging | `POST /eksempel/A/` | 302 til Logg inn | ingenting lagres |
| `\r\n` tilbake | teksten fra tekstfeltet etter `POST /eksempel/<par>/`, med `\r\n` som linjeskift | `normaliser()` gir samme tekst som `normaliser(les_cv(...))` på parets CV-fil (AD-6), for A, B og C | N/A |

**Beslutninger (Haakon, 2026-12-08):**
1. Knappene har teksten «A», «B» og «C» (UX-DR10) og `aria-label="Prøv med eksempel A"` osv.
2. Ingen egen melding etter valget. Steg 1 viser «Vil du bruke cv.pdf?» med teksten, og det er bekreftelse nok.
3. Spec-en beholdes samlet, selv om den er litt over 1 600 tokens.

</frozen-after-approval>

## Code Map

- `app/ki/eksempelpar.py` -- `PAR_I_TESTMODUS = ("A", "B", "C")`, `hent_eksempelpar(par)` (gir `cv_fil: Path`, ValueError for ukjent par), `_referansetekst(par)` (referanseteksten). Ikke endre.
- `app/kjerne/testmodus.py` -- `er_testmodus()`. Malen har `testmodus` fra context processoren `kjerne.context_processors.testmodus`.
- `app/dokumenter/tjenester.py` -- `lagre_cv(bruker, filnavn, innhold)` leser med `les_cv`, sletter gammel CV med `.only("pk")` og lager ny. Ikke endre.
- `app/analyse/tjenester.py` -- har `siste_steg` (ikke endre). Legg til `eksempelpar_i_testmodus() -> tuple[str, ...]` (`PAR_I_TESTMODUS` i testmodus, ellers `()`) og `bruk_eksempelpar(bruker, par) -> CV`.
- `app/analyse/views.py`, `urls.py` -- `start` finnes. Legg til `eksempel` og `path("eksempel/<str:par>/", …, name="eksempel")`.
- `app/templates/dokumenter/cv.html` -- opplastingstilstanden (`{% if not tekst_tilstand %}`). Knappene legges etter opplastingsskjemaet, i ett eget `<form method="post">` med en knapp per par og `formaction="{% url 'analyse:eksempel' par %}"`. Parene skrives i malen (`dokumenter` kan ikke importere `ki`), og en test i `analyse/tests/` sjekker at de er de samme som `PAR_I_TESTMODUS`.
- `app/static/css/komponenter.css` -- `.knapp`, `.knapp--sekundaer`. Ingen ny CSS hvis det ikke trengs.
- `app/tests/test_arkitektur.py` -- forbyr at views og `dokumenter/` importerer `ki`. Testene som bruker `ki` eller `Analyse`, ligger i `analyse/tests/`.
- `app/testdata/eksempler/{A,B,C,D}/` -- `cv.pdf` for A, C og D, `cv.txt` for B.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/tjenester.py` -- `eksempelpar_i_testmodus`, `bruk_eksempelpar` -- FR-10, AD-2, AD-6
- [x] `app/analyse/views.py`, `urls.py` -- `eksempel`: 404 når `par` ikke er i `eksempelpar_i_testmodus()`, ellers lagre og 302 til `/cv/` -- FR-10, AD-14
- [x] `app/templates/dokumenter/cv.html` -- knappene i opplastingstilstanden, bare når `testmodus` er sann -- UX-DR10
- [x] Tester: `analyse/tests/test_tjenester.py`, `analyse/tests/test_views.py` (eller en ny `test_eksempel.py`) -- hele matrisen med `override_settings(TESTMODUS=…)`, at parene i malen er `PAR_I_TESTMODUS`, og to brukere
- [x] `docs/testplan.md` (manuell prøve av A, B og C i nettleseren, også teksten fra C), `README.md` hvis den beskriver testmodus i steg 1, `deferred-work.md` (eksempelknappene er bygget, #63 B8b) -- dokumentasjon

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` gir ingen endringer.
- Given testmodus og en ny bruker, when sensor trykker C i steg 1, then står sensor i steg 1 med teksten fra CV C, der venstre kolonne kommer samlet.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

- Testene ligger i en ny `app/analyse/tests/test_eksempel.py`, som spec-en åpner for.
- `.eksempler` i `komponenter.css` trengs, fordi `.knapperad` skyver den første sekundærknappen til venstre (`margin-right: auto`) og ville skilt A fra B og C.
- Parene sjekkes både i viewet (404) og i `bruk_eksempelpar` (`ValueError`). Begge bruker `eksempelpar_i_testmodus()`, så de kan ikke komme i utakt. Sjekken i tjenesten er et ekstra vern hvis noen kaller den fra et annet sted.
- Etter funn B7 står varselet om analysen også i opplastingstilstanden (`?ny=1`). UX-DR11 nevner bare «Bruk denne og gå videre», men både opplastingen og eksempelknappene erstatter CV-en og sletter analysen. Testen `test_ingen_varsel_ved_last_opp_ny` fra 2.3 sjekket det motsatte og er erstattet av to tester i `test_eksempel.py`.
- `test_ingen_knapper_fra_senere_stories` i `dokumenter/tests/test_views.py` sjekker ikke lenger «eksempel», fordi knappene nå finnes i testmodus. `test_eksempel.py` sjekker når de skal og ikke skal vises.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-08, full rute: Blind Hunter, Edge Case Hunter og Verification Gap). 15 funn: 7 rettet, 1 utsatt og 7 avvist. Verification Gap fant ingen hull.

| Funn | Påstand | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| B7 | `?ny=1` med analyse viser A, B og C, og ett trykk sletter analysen uten varselet fra UX-DR11 | medium | Stemmer, og det gjelder også vanlig opplasting fra 2.3. `har_analyse` regnes nå ut når brukeren har en CV, og varselet står også i opplastingstilstanden | patch |
| B4 | Malkommentaren sier «ett skjema hver», men opplastingen har nå to `<form>` | low | Stemmer. Kommentaren sier nå ett skjema med felt per tilstand | patch |
| B3 | «Implementation Notes» er tom, selv om koden avviker litt fra Code Map | low | Stemmer. Skrevet | patch |
| B9 | README sier ikke hvor annonsene til parene ligger | low | Stemmer. Én setning lagt til | patch |
| B10 | Ledeteksten er ikke koblet til knappene | low | Stemmer. `role="group"` og `aria-labelledby` lagt til | patch |
| B11 | Ingen test av at `POST /eksempel/<par>/` uten CSRF-nøkkel avvises | low | Stemmer. Test med `enforce_csrf_checks=True` lagt til, som for Logg ut i 1.2 | patch |
| B12 | Testplanen dekker ikke Tab-rekkefølgen med `?ny=1`, og KI-modus ser ut til å kreve en ekte nøkkel | low | Stemmer. Raden for `?ny=1` er lagt til, og en oppdiktet nøkkel holder, fordi siden ikke kaller Claude | patch |
| E3 | Utløper økten og brukeren trykker A, går `next` til `/eksempel/A/`, og etter innlogging gir `GET` 405 | low | Gjelder også `/cv/tekst/` fra 2.3. Bør løses ett sted for alle POST-adresser | defer |
| B5/E1 | Feil fra `lagre_cv` (`BrukerFeil`, manglende fil) gir 500 | low | Eksempelfilene er faste data i repoet, og testene lagrer alle tre. En manglende fil er en ødelagt installasjon, og da er 500 riktig | reject |
| E2 | `hent_eksempelpar` leser også fasiten, så en ødelagt fasit stopper knappen | low | Fasiten valideres av egne tester fra Epic 0. Å bruke `_cv_fil` krever en privat funksjon fra `ki` | reject |
| E4 | Skjemaet har ingen `action` og er avhengig av `formaction` | low | `formaction` virker i alle nettlesere appen støtter (HTML5) | reject |
| B6 | Parene sjekkes to steder | low | Begge bruker `eksempelpar_i_testmodus()`. Se Implementation Notes | reject |
| B8 | A og C heter begge `cv.pdf`, så brukeren ser ikke hvilket eksempel som ble valgt | low | Haakon valgte ingen egen melding (beslutning 2). Nevnes for gruppa | reject |
| B1 | Sprintstatus er `in-progress`, mens spec-en er `in-review` | false | Settes til `review` i steg 5 | reject |
| B2 | KI-logg mangler | false | Lages i steg 5 | reject |
