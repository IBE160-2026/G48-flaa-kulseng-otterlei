---
title: 'Story 5.3: Vise søknaden i steg 4'
type: 'feature'
created: '2026-12-08'
status: 'in-progress'
baseline_commit: '719cf5e919058f3d63750fca4b5b000dfca9f414'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Steg 4 finnes ikke, så brukeren har ingen side der søknadsbrevet eller brevforslagene kan leses (FR-6, FR-7). Story 5.4 trenger siden for å sende brukeren dit etter «Lag søknad».

**Approach:** `analyse.models.Brev` får feltene `svarform`, `tone`, `avsnitt` og `punkter`, med migrering. `GET /resultat/brev/` (`analyse:brev`) viser brevet til `request.user` med fremdriftslinjen på steg 4, KI-varselet, ✓-merket og brevkortet med «Laget av KI». Fullt utkast vises som avsnitt og kun forslag som punktliste. Uten `Brev` sendes brukeren til det siste steget som kan nås.

**Beslutninger (Henrik 2026-12-08):**
- **1A:** 5.3 lager `analyse/tjenester.py: siste_steg(bruker)` etter regelen i story 2.2: 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`. Stien hentes fra `kjerne.fremdrift.STEG`. Story 2.2 bruker funksjonen, og Haakon får beskjed. Til Epic 2 og 3 er bygget, gir viderekoblingen 404.
- **2A:** 5.3 legger `sprak` (`CharField` med `Sprak`, standard `nb`) på `Analyse` i samme migrering. Story 3.2 bruker feltet, og Haakon får beskjed. `lang` i steg 4 kommer fra `Brev.analyse.sprak`.
- **3A (issue #108):** `hent_brev` hopper over avsnitt og punkter som er tomme etter `strip()`. At et helt tomt brev aldri lagres, sørger valideringen i `ki.modeller.Brev` for (Ole, kommentar på #108).
- Planen beholdes samlet (omtrent 1 700 tokens).

## Boundaries & Constraints

**Always:**
- `login_required`, `never_cache` og `require_safe`. Ingen ID i adressen, og brevet hentes bare med `request.user` (FR-14, AD-10).
- Viewet kaller bare `analyse/tjenester.py`. Bare `analyse` skriver til `Brev` (AD-2).
- `avsnitt` og `punkter` ligger i `KryptertJSONFelt` (AD-9). `svarform` og `tone` er `CharField` med valgene fra `kjerne/valg.py` (AD-16).
- Visningen leser `Brev.svarform` (AD-8). All tekst går gjennom Djangos escaping, aldri `|safe` (AD-15).
- Tekstene står ordrett: «Utkastet er klart» / «Les gjennom og tilpass det før du sender. Lykke til!» og «Forslagene er klare» / «Bruk dem når du skriver brevet ditt. Lykke til!» (UX-DR20).
- KI-varselet og «Laget av KI» kommer fra `felles/ki_varsel.html` og `felles/ki_merke.html` (NFR-4, UX-DR15).
- ✓-merket er en sirkel på 64 px i aksentfargen. Det skaleres inn én gang (cirka 300 ms) bare når `nytt_brev` er sann, og står stille ved `prefers-reduced-motion` (UX-DR20).

**Never:**
- Ikke skjema, `POST`, tekstfelt, kopiering eller nedlasting. Det kommer i 5.4, 5.5 og Epic 7.
- Ingen KI-kall, og ingen endringer i `ki/`.
- Ingen brevtekst i økten, meldinger eller logger.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Fullt utkast | `Brev(svarform=fullt_utkast, avsnitt=[a, b])` | 200, «Utkastet er klart», ett `<p>` per avsnitt med `lang` | N/A |
| Kun forslag | `Brev(svarform=kun_forslag, punkter=[p, q])` | 200, «Forslagene er klare», `<ul>` med ett `<li>` per punkt | N/A |
| Uten brev | CV/Analyse, men ingen `Brev` | 302 til stien for `siste_steg(bruker)` | N/A |
| Ikke innlogget | anonym | 302 til Logg inn med `next` | N/A |
| HTML i teksten | avsnitt `<script>x</script>` | vises escapet | N/A |
| To brukere | bruker 1 og 2 har hvert sitt brev | bruker 1 ser bare sitt eget | N/A |
| `POST` | `POST /resultat/brev/` | 405 (til 5.4) | N/A |

</frozen-after-approval>

## Code Map

- `app/analyse/models.py` -- `Brev` og `Analyse` er skjeletter fra story 0.4. Legg til feltene her. Docstringen sier at hver story legger til sine felt med egen migrering.
- `app/analyse/migrations/0001_initial.py` -- den nye migreringen blir 0002. Ingen åpne PR-er rører `app/analyse/`.
- `app/kjerne/felt.py` -- `KryptertJSONFelt` (lister av str).
- `app/kjerne/valg.py` -- `Sprak`, `Tone`, `Svarform` (TextChoices).
- `app/kjerne/fremdrift.py` -- `STEG` har stien per steg. `siste_steg` slår opp stien her i stedet for å skrive den på nytt.
- `app/templates/base.html` -- `aktivt_steg=4` og `siste_steg=4` gir fremdriftslinjen og `data-steg`.
- `app/templates/felles/ki_varsel.html`, `ki_merke.html` -- tas inn, endres ikke.
- `app/kontoer/views.py`, `app/kontoer/urls.py` -- mønsteret for dekoratorer, docstrings og `app_name`.
- `app/config/urls.py` -- legg til `include("analyse.urls")`.
- `app/static/css/komponenter.css` -- `.kort`, `.kort-topp`, blokken `prefers-reduced-motion` (linje 611). Legg til ✓-merket og brevtypografien (`letter`: 16 px, linjeavstand 1,65).
- `app/kontoer/tests/test_min_konto.py` -- teststilen (`tekst()`, `main()`, brukerfixturer).
- `app/dokumenter/models.py` -- `CV(bruker, filnavn, fil, tekst)`. Testene lager `CV` → `Analyse` → `Brev` direkte.

## Tasks & Acceptance

**Execution:**
- [ ] `app/analyse/models.py` + `migrations/0002_*.py` -- felt på `Brev` og `Analyse.sprak` -- datamodellen (AD-8, AD-9)
- [ ] `app/analyse/tjenester.py` -- ny: `siste_steg(bruker)` og `hent_brev(bruker)`, som gir brevet med tomme oppføringer fjernet, eller `None` -- views kaller bare tjenester (AD-2)
- [ ] `app/analyse/views.py`, `app/analyse/urls.py`, `app/config/urls.py` -- `brev`-viewet og `analyse:brev` -- steg 4
- [ ] `app/templates/analyse/brev.html` -- siden -- UX-DR20, UX-DR36
- [ ] `app/static/css/komponenter.css` -- ✓-merket, animasjonen og brevtypografien -- DESIGN.md
- [ ] `app/analyse/tests/test_brev.py`, `test_tjenester.py` -- matrisen over og `siste_steg` 1–4 -- AD-17, AD-22
- [ ] `_bmad-output/implementation-artifacts/sprint-status.yaml` -- 5-3 til `review` når ferdig

**Acceptance Criteria:**
- Gitt `nytt_brev` i konteksten, når steg 4 vises, så har ✓-merket animasjonsklassen, og ellers ikke. 5.4 setter flagget.
- Gitt `python manage.py makemigrations --check`, når den kjøres, så finnes ingen manglende migreringer.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

`nytt_brev` er et engangsflagg i økten (`request.session.pop("nytt_brev", False)`), som 5.4 setter etter at brevet er lagret. Det er ikke brevtekst, så AD-10 brytes ikke. 5.3 leser bare flagget.

## Verification

**Commands:**
- `cd app && python -m pytest` -- alle tester grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- «No changes detected»

**Manual checks:**
- Lag et `Brev` i `manage.py shell`, åpne `/resultat/brev/` i lys og mørk modus og med redusert bevegelse.
