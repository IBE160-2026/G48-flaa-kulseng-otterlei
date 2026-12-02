---
title: 'Story 0.2: Testene kjører automatisk på GitHub'
type: 'chore'
created: '2026-12-02'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '4cb0c754a1639c533e9d8809b40b700720dabc60'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-0-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Testene kjøres bare når noen husker det på sin egen maskin. En feil kan derfor flettes inn i `main` uten at noen ser den, slik Windows-feilen i PR #57 nesten gjorde.

**Approach:** En GitHub Actions-jobb i `.github/workflows/` kjører de samme stegene som README (`pip install -r requirements.txt`, `python lag_env.py`, `pytest`) fra `app/` med Python 3.12 for hver pull request, uten hemmeligheter. README forklarer sjekken kort. Krav: NFR-2. AD-18.

## Boundaries & Constraints

**Always:**
- Ingen hemmeligheter, ingen API-nøkkel og ingen `secrets.*` i jobben. `permissions: contents: read`.
- Jobben følger stegene i README, i samme rekkefølge, fra `app/` (`working-directory: app`).
- Python 3.12, fordi det er laveste versjon README lover.

**Never:**
- Ingen utrulling, ingen publisering og ingen jobber som skriver til repoet.
- Ingen endring i appkoden eller testene. Feiler en test i CI, er det en egen sak.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Ny PR eller nye commits | PR mot `main` opprettes eller får push | Jobben kjører `pip install`, `lag_env.py` og `pytest` fra `app/` | N/A |
| Test feiler | `pytest` gir minst én feil | Jobben feiler, og PR-en får rød sjekk | N/A |
| Ingen nøkkel | Ingen `.env` i repoet | `lag_env.py` lager en midlertidig `.env`, og appen kjører i testmodus | N/A |
| Windows | Samme PR | Jobben kjører også på Windows, og begge må være grønne | N/A |

**Beslutninger (Henrik, 2026-12-02):**
- Jobben kjører i en matrise på `ubuntu-latest` og `windows-latest`, begge med Python 3.12, og med `fail-fast: false`, så begge resultatene vises. Det går lenger enn storyen, fordi Windows-feilen i #57 bare ble funnet for hånd, og sensor kan bruke Windows (NFR-1).
- Jobben kjører på alle pull requests, uansett base-branch, så PR-er som bygger på en annen PR (som #62 på #57) også får sjekk. Den kjører også ved push til `main`.

</frozen-after-approval>

## Code Map

- `.github/` -- har bare `pull_request_template.md`. Ny mappe `.github/workflows/` med én fil, `tester.yml`.
- `app/requirements.txt`, `app/lag_env.py` og `app/pytest.ini` -- finnes fra story 0.1 og brukes uendret. `pytest.ini` har `--ds=config.settings_test` og `--disable-socket`.
- `app/tests/test_lag_env.py::test_env_har_rettighetene_0600` -- hoppes over på Windows, og det er riktig.
- `README.md` -- «Kjøre testene» (rundt linje 70) får et kort avsnitt om sjekken. «Arbeidsflyt» (rundt linje 164) nevner at PR-er får en rød eller grønn sjekk. Mappestrukturen (`.github/`) oppdateres.

## Tasks & Acceptance

**Execution:**
- [ ] `.github/workflows/tester.yml` -- jobben «Tester» med `actions/checkout` og `actions/setup-python` (Python 3.12, pip-hurtigbuffer fra `app/requirements.txt`), og deretter `pip install -r requirements.txt`, `python lag_env.py` og `pytest` med `working-directory: app`. Utløsere og operativsystemer som i beslutningene, med jobbnavnet «Tester (ubuntu-latest)» og «Tester (windows-latest)». `permissions: contents: read`, og `concurrency` som avbryter eldre kjøringer på samme branch -- NFR-2, AD-18
- [ ] `README.md` -- se Code Map. Forklar kort at sjekken kjører testene i testmodus uten nøkkel, og hva en rød sjekk betyr -- NFR-1
- [ ] Sjekk YAML-en lokalt (gyldig YAML, riktige nøkler). Kjør `pytest` fra `app/` som før -- NFR-2

**Acceptance Criteria:**
- Given at branchen er pushet og PR-en er laget, when jobben er ferdig, then har PR-en to grønne sjekker, «Tester (ubuntu-latest)» og «Tester (windows-latest)»
- Given workflow-fila, when den leses, then inneholder den ingen `secrets.` og ingen API-nøkkel

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `python3 -c "import yaml"` finnes ikke i `requirements.txt`, så YAML-en sjekkes med `ruby -ryaml -e 'YAML.load_file(".github/workflows/tester.yml")'` eller tilsvarende -- expected: ingen feil
- `grep -n "secrets" .github/workflows/tester.yml` -- expected: ingen treff
- `cd app && .venv/bin/pytest` -- expected: alle grønne

**Manual checks:**
- Etter push: PR-en viser sjekken «Tester», og den er grønn (sjekkes med `gh pr checks`).
