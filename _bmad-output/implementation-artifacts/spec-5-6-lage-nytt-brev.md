---
title: 'Story 5.6: Lage nytt brev med annen tone eller svarform'
type: 'feature'
created: '2026-12-09'
status: 'in-progress'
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
- [ ] `app/kjerne/meldinger.py`, `app/analyse/forms.py`, `app/templates/analyse/resultat.html` -- `fra` og teksten over knappen -- AD-20.
- [ ] `app/analyse/tjenester.py`, `app/analyse/views.py` -- skjemaet i steg 4 og feilvisningen etter `fra` -- AD-8, NFR-5.
- [ ] `app/templates/analyse/brev.html`, `app/static/css/komponenter.css` -- `<details>` -- UX-DR24.
- [ ] `app/analyse/tests/test_nytt_brev.py` -- én test per rad i matrisen. `test_lag_soknad.py` sender `fra=steg3`.
- [ ] `docs/testplan.md` -- seksjon for 5.6 etter 5.4 (åpne og lukke `<details>`, «Jobber …», tastatur, uten JavaScript, KI-feil). Sprintstatus, KI-logg.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given steg 4 med et brev for eksempel A i testmodus, when Henrik velger «Kun forslag» og trykker «Lag nytt brev», then viser steg 4 «Forslagene er klare».

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

- **Teksten over knappen** (Claudes forslag): «Det nye utkastet erstatter dette, og endringene dine i tekstfeltet går tapt.»
- **400 for ugyldig `fra`:** Kriteriet sier at viewet bare godtar de to verdiene. Et skjema fra appen sender alltid en av dem, så alt annet er en forespørsel laget for hånd.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alt består.

**Manual checks (if no CLI):**
- Steg 4 med eksempel A: åpne «Vil du ha et annet utkast?», velg «Kun forslag» og lag nytt brev.
