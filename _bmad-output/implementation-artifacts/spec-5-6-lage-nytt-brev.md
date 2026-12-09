---
title: 'Story 5.6: Lage nytt brev med annen tone eller svarform'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '3795e626517ee72c86d88383b03529d0de0406e3'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-4-be-om-soknad-i-steg-3.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** I steg 4 kan brukeren ikke be om et nytt utkast med annen tone eller svarform. Brukeren må tilbake til steg 3 for å gjøre det (FR-4, UX-DR24).

**Approach:** Steg 4 får `<details>` «Vil du ha et annet utkast?» under nedlastingen, med tone, svarform og «Lag nytt brev». Det bruker `BrevSkjema` og `lag_brev` fra story 5.4. Et skjult felt `fra` sier om skjemaet kom fra steg 3 eller 4, så en KI-feil viser riktig steg på nytt. Akseptansekriteriene står under story 5.6 i `epics.md`.

**Beslutninger:**
- **Stablet på #162 (5.4):** Branchen `feature/5-6-nytt-brev` bygger på `feature/5-4-be-om-soknad`, og PR-en får den som base. Den byttes til `main` når #162 er flettet.
- **Sekundærknapp:** «Lag nytt brev» er en sekundærknapp, fordi «Kopier teksten» er hovedknappen i steg 4 (Henrik, 2026-12-08, story 7.1).

## Boundaries & Constraints

**Always:**
- Gjenbruk `BrevSkjema` og `tjenester.lag_brev` fra 5.4. Ingen ny KI-operasjon. Bare `Brev` erstattes, og `Analyse` og `CVForbedring` står (AD-8).
- `fra` godtar bare `steg3` og `steg4`. Mangler den eller har den en annen verdi, gir `POST /resultat/brev/` 400 uten KI-kall. Kortet i steg 3 sender `fra=steg3`.
- En feil fra steg 4 viser steg 4 på nytt med status 200. Det gamle brevet står i tekstfeltet, meldingen står i feiloppsummeringen, valgene står, og `<details>` er åpent. En feil fra steg 3 viser steg 3 som i 5.4.
- Teksten rett over knappen kommer fra `kjerne/meldinger.py` (AD-20). Knappen har `data-ki`, så `skjema.js` viser «Jobber …».
- Skjemaet ligger utenfor eksportskjemaet (ingen nestede `<form>`). Det virker uten JavaScript.

**Never:**
- Ingen endring i `ki/`, i modellene eller i eksporten (7.2, 7.3), utover at eksportens feilvisning fortsatt viser `<details>`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Steg 4 vises | `Brev` med kun forslag og uformell | `<details>` med de verdiene valgt og teksten over knappen | N/A |
| Nytt brev | `fra=steg4`, uformell, falsk KI | Nytt `Brev`, `nytt_brev` satt, 302 til steg 4. Bare `brev` er kalt. `Analyse` og `CVForbedring` står | N/A |
| KI-feil fra steg 4 | `fra=steg4`, `KITidsavbrudd` | Steg 4 med 200, gammelt brev, meldingen, valgene, `<details open>` | Ingenting lagres |
| KI-feil fra steg 3 | `fra=steg3`, `KITidsavbrudd` | Steg 3 med meldingen og valgene | Ingenting lagres |
| Ugyldig `fra` | `fra=steg9` eller uten `fra` | 400 | Ingen KI-kall |
| Eksportfeil | Tom tekst til eksporten (7.2) | Steg 4 med eksportfeilen, og `<details>` vises fortsatt | N/A |

</frozen-after-approval>

## Code Map

- `app/analyse/forms.py` -- `BrevSkjema` (5.4) får `fra`: `ChoiceField` med `HiddenInput` og valgene `steg3` og `steg4`.
- `app/templates/analyse/resultat.html` -- kortet fra 5.4 løkker over `skjema.visible_fields`. Det skjulte feltet må rendres (`initial` eller `value="steg3"`).
- `app/analyse/tjenester.py` -- `steg4_kontekst(brev, *, tekst=None, skjema=None, nytt_brev=False)` (linje 159). `skjema` er skjemaet feiloppsummeringen leser (eksporten bruker det). Legg til et eget kontekstnavn, for eksempel `nytt_brev_skjema`, som er `BrevSkjema` med `tone`, `svarform` og `fra=steg4` fra `brev` når ikke noe er gitt. Kalles også fra `eksport/views.py:70`.
- `app/analyse/views.py` -- `_lag_brev` (5.4). Sjekk `fra` først (400). Ved feil fra steg 4: `hent_brev` og `steg4_kontekst(funnet, skjema=skjema, nytt_brev_skjema=skjema)` med `analyse/brev.html`. Fra steg 3 som før.
- `app/templates/analyse/brev.html` -- `<details>` mellom eksportskjemaet og «Start ny søknad»: radioknapper som i `resultat.html` (`fieldset class="valg"`), teksten fra `meldinger.py`, en sekundærknapp med `data-ki` og `aria-describedby` til ventetiden, og `open` når skjemaet har feil.
- `app/static/css/komponenter.css` -- stil for `<details>`/`<summary>` hvis det trengs. Bruk tokenene som finnes.
- `app/analyse/tests/test_lag_soknad.py` -- hjelperen `lag_soknad(client, tone, svarform)` (linje 100) må sende `fra=steg3`.
- `app/conftest.py` -- `FalskKlient.kall` er en liste med `(operasjon, argumenter)`.

## Tasks & Acceptance

**Execution:**
- [x] `app/kjerne/meldinger.py`, `app/analyse/forms.py`, `app/templates/analyse/resultat.html` -- `fra` og teksten over knappen -- AD-20.
- [x] `app/analyse/tjenester.py`, `app/analyse/views.py` -- skjemaet i steg 4 og feilvisningen etter `fra` -- AD-8, NFR-5.
- [x] `app/templates/analyse/brev.html`, `app/static/css/komponenter.css` -- `<details>` -- UX-DR24.
- [x] `app/analyse/tests/test_nytt_brev.py` -- én test per rad i matrisen. `test_lag_soknad.py` sender `fra=steg3`.
- [x] `docs/testplan.md` -- seksjon for 5.6 etter 5.4 (åpne og lukke `<details>`, «Jobber …», tastatur, uten JavaScript, KI-feil). Sprintstatus, KI-logg.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given steg 4 med et brev for eksempel A i testmodus, when Henrik velger «Kun forslag» og trykker «Lag nytt brev», then viser steg 4 «Forslagene er klare».

## Implementation Notes

- Underagenten skrev koden fra spec-en. `BrevSkjema` har `fra` som `ChoiceField` med `HiddenInput` og konstantene `FRA_STEG3` og `FRA_STEG4` i `analyse/forms.py`. `steg3_kontekst` setter `fra=steg3` som `initial`, og `resultat.html` rendrer `skjema.hidden_fields`.
- `_lag_brev` validerer skjemaet og gir 400 (`HttpResponseBadRequest`) når `fra` har feil, før noe KI-kall. Et ugyldig skjema med `fra=steg4` (for eksempel `tone=sint`) viser også steg 4 med meldingen ved feltet og `<details>` åpent, ikke bare en KI-feil.
- `steg4_kontekst` har `nytt_brev_skjema` og `nytt_brev_erstatter` (teksten `NYTT_BREV_ERSTATTER` i `kjerne/meldinger.py`). Eksporten i `eksport/views.py` er ikke endret og får standardskjemaet fra brevet.
- Knappen har `aria-describedby` til både teksten over den og ventetiden. Knapperaden er skrevet i malen i stedet for `felles/knapperad.html`, fordi den maldelen alltid lager en hovedknapp.
- `test_brev.py`: testen som sendte `brevtekst` til `/resultat/brev/` og ventet 200, venter nå 400, fordi `fra` mangler. `test_lag_soknad.py` sender `fra=steg3` i hjelperen og i testene for ugyldige valg.
- Sprintstatusen og KI-logginnlegget er ikke skrevet av underagenten.

- Etter gjennomgangen: ny test for feil fra steg 4 uten `Brev`, testen fra 5.3 skrevet om, og docstringen i `tjenester.py` brutt jevnt (underagenten). Testplanen og KI-loggen er rettet av hovedøkten. `pytest`: 1313 bestått og 2 xfail.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V). Hele samlingen før gjennomgangen: 1311 bestått, 2 xfail.

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| V1/B3 Ingen test av feil fra steg 4 når brukeren ikke har noe `Brev` (grenen til siste steg) | medium | V-funnet er bekreftet allerede: Uten vakten blir det 500 uten at en test feiler. | patch |
| B2 `test_post_med_redigert_tekst_endrer_ikke_brevet` stopper nå på `fra` og viser ikke lenger at teksten ignoreres | low | Stemmer. Testen sender et gyldig skjema med `fra=steg4` og `brevtekst`, og sjekker at teksten ikke lagres. | patch |
| B10 Docstringen til `steg3_kontekst` er ujevnt brutt | low | Stemmer. | patch |
| B9 Oppsettet for raden «KI-feil» i testplanen er uklart | low | Stemmer. Brevet må lages i testmodus før nøkkelen settes. | patch |
| B8 KI-logginnlegget mangler hasher og testresultat | low | Stemmer. Fylles inn etter commit. | patch |
| B4/E1 400 er en tom side, også for en fane som ble åpnet før endringen | low | Appen er ikke satt i drift, og alle sider fra appen sender `fra`. Bare en forespørsel laget for hånd får 400. | avvist |
| B5/E2 Rettelser i tekstfeltet går tapt også når KI feiler | low | Stemmer, men teksten rett over knappen sier at endringene i tekstfeltet går tapt når man trykker. Å sende teksten med krever at skjemaet ligger i eksportskjemaet, og det utelukker spec-en. | avvist |
| B6 Knapperaden og ventetiden er kopiert i stedet for å bruke `felles/knapperad.html` | low | Stemmer, men maldelen har bare hovedknapp, og en ny parameter berører alle stegene. To steder er greit nå. | avvist |
| B7 `<details>` har ingen overskrift | low | `<summary>` leses opp og står i tabulatorrekkefølgen. En `<h2>` inni `<summary>` leses ulikt av skjermleserne. | avvist |
| E3 «Lag nytt brev» vises for egen CV i testmodus med et brev laget i KI-modus | low | Krever at testmodus slås på etter at et brev er laget i KI-modus. Rettingen gir en ny gren. | avvist |
| B10 (spec) Linjenumrene i Code Map er utdaterte | low | Rettingen er å endre spec-en. | avvist |
| B1 Sprintstatusen står på `in-progress` | false | Steg 5 i `bmad-build` setter `review`. | avvist |

## Design Notes

- **Teksten over knappen** (Claudes forslag): «Det nye utkastet erstatter dette, og endringene dine i tekstfeltet går tapt.»
- **400 for ugyldig `fra`:** Kriteriet sier at viewet bare godtar de to verdiene. Et skjema fra appen sender alltid en av dem, så alt annet er en forespørsel laget for hånd.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alt består.

**Manual checks (if no CLI):**
- Steg 4 med eksempel A: åpne «Vil du ha et annet utkast?», velg «Kun forslag» og lag nytt brev.
