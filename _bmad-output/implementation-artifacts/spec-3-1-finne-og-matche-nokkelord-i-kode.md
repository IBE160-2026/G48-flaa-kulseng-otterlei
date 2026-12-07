---
title: 'Story 3.1: Finne og matche nøkkelord i kode'
type: 'feature'
created: '2026-12-07'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `nokkelord/` har bare typene fra story 0.4. Det finnes ingen kode som finner nøkkelordene i en annonse eller sjekker dem mot CV-en, så story 3.3 (og dermed 4.2, 4.3 og 6.2) kan ikke starte.

**Approach:** Bygg de to rene funksjonene fra AD-7, `finn_nokkelord(annonse, onskede)` og `match(cv_tekst, nokkelord)`, i `nokkelord/` uten Django, med enhetstester for hver regel i AD-7. Krav: FR-19, FR-20, NFR-2, SM-6. Styres av AD-2, AD-7, AD-16, AD-17.

## Boundaries & Constraints

**Always:**
- Funksjonene tas i bruk som `nokkelord.finn_nokkelord` og `nokkelord.match` (re-eksportert fra `nokkelord/__init__.py`).
- Hele ord er `(?<!\w)` før og `(?!\w)` etter skrivemåten. Mellomrom i en skrivemåte matcher `\s+`. Skrivemåtene settes inn med `re.escape`.
- Lengste treff vinner bare i `finn_nokkelord`. `match` ignorerer alltid store og små bokstaver, og det holder at én skrivemåte finnes.
- `skiller_store_og_sma` gjelder bare grunnformen og bare i annonsen.
- Utdata sorteres med `key=str.casefold`, og samme inndata gir alltid samme utdata.
- Ordlisten leses fra `nokkelord/ordliste.json` (UTF-8) én gang og valideres som `Nokkelord`.
- Testene bruker ikke databasen og ikke nettverket. Docstringen i testfila nevner FR-19, FR-20 og SM-6.

**Never:**
- Ingen import av Django eller `kjerne` i `nokkelord/`.
- Ingen endring i `ordliste.json`, i `nokkelord/modeller.py` eller i fasiten.
- Ingen lesing av `fasit.json` direkte i testene (AD-17).
- Ingen endring i `lag_lagrede_svar` eller `samle_mangler` (issue #88 hører til 4.5/5.2-branchene og 5.4).
- Ingen modellfelt, skjema eller view (story 3.2 og 3.3).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Tegn i ordet | Annonse med «C#, C++ og .NET» | C#, C++ og .NET funnet | N/A |
| Del av ord | «Javascript-rammeverk», «pythonic» | JavaScript, men ikke Java og ikke Python | N/A |
| Linjeskift | «førerkort\nklasse B» | førerkort klasse B | N/A |
| Lengste treff | «Krav: førerkort klasse B» / «Vi krever førerkort» | Bare klasse B / bare førerkort | N/A |
| Store og små bokstaver i annonsen | «react quickly», «excel at», «a word of advice» / «React», «regneark», «microsoft word» | Ingen treff / React, Excel og Word | N/A |
| Store og små bokstaver i CV-en | Annonsen har Excel, CV-en sier «kan excel» | Excel funnet | N/A |
| Førerkort i CV-en | Annonsen krever førerkort, CV-en har «Førerkort klasse B» | førerkort funnet | N/A |
| Ønsket nøkkelord utenfor ordlisten | `onskede=["Jira"]`, «Jira» står ikke i annonsen | `Nokkelord(grunnform="Jira")` er med | N/A |
| Ønsket nøkkelord i ordlisten | `onskede=["python", "Regneark"]`, annonsen har Python | Python og Excel, hver én gang | N/A |
| Ingen nøkkelord | `match(cv, [])` | `funnet=[]`, `mangler=[]`, `andel=0.0` | N/A |

**Beslutninger (Ole, 2026-12-07):**
- Ole tar story 3.1 fra Haakon (issue #59 og #98). Branchen `feature/story-3-1-nokkelord` er laget fra `main`, og PR-en går mot `main`.
- Testen mot fasiten for A, B og C (AC-en med `hent_eksempelpar()` og `les_cv()`) lages når story 4.5 (PR #84) med `Fasit` og `hent_eksempelpar` er flettet. Den føres i `deferred-work.md` og i issue #98. En prototype av reglene ga fasiten for A, B, C og D med `les_cv()`.

</frozen-after-approval>

## Code Map

- `app/nokkelord/modeller.py` -- `Nokkelord(grunnform, synonymer, skiller_store_og_sma)` og `Nokkelordresultat(funnet, mangler, andel)`. Ikke endre.
- `app/nokkelord/ordliste.json` -- 64 nøkkelord. Viktige tilfeller: React/Excel/Word har flagget, «førerkort» og klasse B/BE/C er egne, «ASP.NET» er synonym for .NET, «Visma eAccounting» skal ikke gi `accounting` (stoppes av `(?<!\w)`).
- `app/nokkelord/__init__.py` -- docstringen sier at funksjonene kommer i Epic 3. Oppdater den og re-eksporter.
- `app/nokkelord/tests/test_modeller.py` -- mønster for testene (ingen database, `ORDLISTE`-stien).
- `app/tests/test_arkitektur.py:105` -- `test_nokkelord_importerer_ikke_django` sjekker alle filer i `nokkelord/`. Må fortsatt bestå.
- `app/dokumenter/pdf_innlesing.py` -- `les_cv` normaliserer ikke Unicode, derfor NFC i `nokkelord/`.
- `_bmad-output/implementation-artifacts/sprint-status.yaml` -- nøkkelen `3-1-finne-og-matche-nøkkelord-i-kode`.
- `README.md:116` -- linjen om `nokkelord/` i mappeoversikten.

## Tasks & Acceptance

**Execution:**
- [ ] `app/nokkelord/treff.py` -- ny modul med `finn_nokkelord`, `match` og innlesingen av ordlisten -- AD-7.
- [ ] `app/nokkelord/__init__.py` -- re-eksporter de to funksjonene og oppdater docstringen.
- [ ] `app/nokkelord/tests/test_treff.py` -- én test per rad i matrisen, pluss: samme inndata gir like utdata og sortert rekkefølge, ingen skrivemåte står under to nøkkelord, NFC (sammensatt og dekomponert «ø»), typografisk apostrof («driver’s licence»), duplikater i `match`.
- [ ] `_bmad-output/implementation-artifacts/deferred-work.md` og issue #98 -- testen mot fasiten venter på #84.
- [ ] `README.md` -- nevn `treff.py` i linjen om `nokkelord/`.

**Acceptance Criteria:**
- Given `nokkelord/`, when `test_arkitektur.py` kjører, then importerer ingen fil Django.
- Given hele testsamlingen, when `pytest` kjører fra `app/`, then består alt uten nettverk.

## Design Notes

Valg Claude tok, som Ole kan endre ved godkjenningen:
- **Ønskede nøkkelord er alltid med,** også når de ikke står i annonsen («tar med de ønskede nøkkelordene»). De konkurrerer ikke i regelen om lengste treff, så et ønsket «SQL Server» fjerner ikke SQL fra ordlisten.
- Ønskede nøkkelord får mellomrom først og sist fjernet, og tomme og duplikater fjernes uansett store og små bokstaver, selv om skjemaet i 3.2 også gjør det.
- `match` hopper over et nøkkelord med samme grunnform som et tidligere (casefold), så `andel` ikke telles dobbelt.
- Tekst og skrivemåter NFC-normaliseres, og `’` og `‘` leses som `'`. Tegnene byttes ett for ett, så posisjonene i teksten endres ikke.
- `andel` avrundes ikke. Testene bruker `pytest.approx(..., abs=0.001)`.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest nokkelord tests/test_arkitektur.py` -- expected: alle består.
- `cd app && .venv/bin/pytest` -- expected: hele samlingen består uten nettverk.

## Implementation Notes

## Spec Change Log

## Review Triage Log
