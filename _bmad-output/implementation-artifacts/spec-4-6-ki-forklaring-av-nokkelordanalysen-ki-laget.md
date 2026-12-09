---
title: 'Story 4.6 (del 1): KI-forklaringen av nøkkelordanalysen i KI-laget'
type: 'feature'
created: '2026-12-09'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '20b12183a0188c944a1a5e01a2e6e5f27e46d2a3'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-6-1-ki-operasjonen-for-cv-forbedringsforslag.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `ClaudeKlient.nokkelord_forklaring` kaster `NotImplementedError`, prompten `nokkelord_forklaring.md` er et utkast, det finnes ingen lagrede forklaringer for testmodus, og ingenting måler om forklaringen eller omformuleringene påstår at søkeren har et nøkkelord som mangler.

**Approach:** Bygg operasjonen i KI-laget slik `cv_forbedring` ble bygget i 6.1: `ClaudeKlient.nokkelord_forklaring`, operasjonen `nokkelord_forklaring` i `lag_lagrede_svar` (6 filer for A, B og C) og en forklaringsdel i evalueringsrapporten med svartid, tokens og setningene som nevner noe som mangler. Dette er del 1 av story 4.6. Appdelen (migrering, steg 3, «Prøv forklaringen igjen») kommer i en egen spec (Ole 2026-12-09, `deferred-work.md`). Krav: FR-10, FR-21, NFR-11. Styres av AD-3 – AD-7.

## Boundaries & Constraints

**Always:**
- `ClaudeKlient.nokkelord_forklaring` bygger prompten med `bygg("nokkelord_forklaring", …)` med plassholderne i promptfila (`sprak`, `andel`, `funnet`, `mangler_nokkelord`, `cv_tekst`, `annonse`) og bruker `_spor(prompt, Forklaring)`, så feilene oversettes som for de andre operasjonene.
- Resultatet KI får, er fasitresultatet fra `_nokkelordresultat(par)`. Fasiten er testet mot `nokkelord.match` i `nokkelord/tests/test_fasit.py`, så det er det samme som steg 3 viser for A, B og C uten egne nøkkelord.
- Filene skrives med `svarfil(par, "nokkelord_forklaring", sprak=…)` som `{"meta", "svar"}`, og `meta` har også resultatet KI fikk.
- Rapportdelen per par og språk viser svartid, tokens og kostnad, og lister hver setning i `forklaring` og i `forslag` i `omformuleringer` som nevner et nøkkelord fra `resultat.mangler` eller et krav i fasitens `krav_mangler`. Regelen for påstander (`vurder_setning`, issue #28) brukes, og antallet mulige påstander må være 0. Setningene står under 🔎 med `- [ ]` per par, med `SJEKKES_AV`.
- Par D får ett kall (`nb`) bare til rapporten, uten fil, som for brevene og CV-forslagene.
- Testene kjører uten nettverk.

**Never:**
- Ingen ekte kjøring mot API-et før Ole sier fra. Gruppa avgjør først om 4.6 kuttes (nødplanen, kutt 3, Ole 2026-12-09).
- Ingen endring i `analyse/`, migreringer, maler eller views (appdelen).
- Ingen endring i operasjonene `gap_analyse`, `brev` og `cv_forbedring`, eller i promptene deres.
- Ingen endring i `nokkelord_forklaring.md` etter den ekte kjøringen uten at svarene lages på nytt.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Prompten | `resultat` med andel 0,5, funnet `python`, `git`, mangler `sql` | Meldingen har andelen, begge listene, CV-en og annonsen. Svaret er `Forklaring` | N/A |
| Tidsavbrudd | `ClaudeKlient` får `APITimeoutError` | – | `KITidsavbrudd` |
| `--operasjon nokkelord_forklaring` | Falsk klient | 6 filer for A, B og C og 1 kall for D, rapport med forklaringsdelen | N/A |
| Hele kjøringen | Ingen `--operasjon` | Forklaringen kjøres etter `cv_forbedring` | N/A |
| Påstand | Omformulering: «Skriv at du har brukt SQL i prosjektet.» når SQL mangler | Mulig påstand, telles og får 🔎 | N/A |
| Spørsmål / «vil lære» | «Har du brukt SQL?» / «Jeg vil lære SQL.» | Ikke mulig påstand, men listet under 🔎 | N/A |
| Testmodus | CV og annonse for A, `sprak="en"`, når filene finnes | `Forklaring` fra `nokkelord_forklaring__en.json` | `IkkeITestmodus` når fila mangler |
| KI-feil midt i kjøringen | Falsk klient feiler på par B | Ingen filer og ingen rapport skrives | `CommandError` med kostnaden så langt |

**Beslutninger (Ole, 2026-12-09):**
- Story 4.6 deles i to. Denne spec-en er KI-laget. Appdelen bygges i en egen spec etterpå (`deferred-work.md`).
- Den ekte kjøringen gjøres ikke før Ole sier fra, fordi gruppa først avgjør om 4.6 kuttes.
- KI får fasitresultatet fra `_nokkelordresultat(par)`, som i 6.1.
- Par D får ett kall på norsk bare til rapporten, så den ekte kjøringen blir 7 kall.
- Sjekken for hånd fordeles som før: Ole A og D, Haakon B, Henrik C (`SJEKKES_AV`).
- Spec-en holdes samlet (rundt 2 000 tokens), fordi den har ett mål.

</frozen-after-approval>

## Code Map

- `app/ki/claude_klient.py` -- `nokkelord_forklaring` kaster `NotImplementedError`. Mønster: `cv_forbedring` (linje 149). `andel` skrives som prosent, listene med `punktliste`. Oppdater modulens docstring.
- `app/ki/prompter/nokkelord_forklaring.md` -- utkastet har plassholderne. Gjør det ferdig etter mønsteret i `cv_forbedring.md` (regel 2 er allerede lik). Oppdater «Status» i `ki/prompter/README.md`.
- `app/ki/testmodus_klient.py`, `app/ki/modeller.py` (`Forklaring`, `Omformulering`) -- ferdige. Ikke endre.
- `app/ki/management/commands/lag_lagrede_svar.py` -- ny `lag_nokkelord_forklaring` etter `lag_cv_forbedring` (linje 244), lagt til sist i `OPERASJONER`. Gjenbruk `Resultat`, `_meta`, `_kall`, `_ki_feil`, `_alle_kall`, `_nokkelordresultat`, `eksempelpar.kildetekst`. Trenger ingen gap-analyse. Oppdater docstringen (antall kall).
- `app/ki/evaluering.py` -- ny `ForklaringRad` og `forklaring_del(rader, rad_d)` etter mønsteret i `CVRad` og `cv_del`. Gjenbruk `setninger_om_krav`, `_setningsliste`, `_antall`, `SJEKKES_AV`, `_desimal`, `_tall`, `_usd`. Nøkkelordene i `resultat.mangler` blir `FasitKrav(krav=ord)` sammen med fasitens `krav_mangler`.
- `app/conftest.py` -- `FalskKlient.nokkelord_forklaring` finnes.
- `app/ki/tests/test_claude_klient.py`, `test_lag_lagrede_svar.py`, `test_evaluering_cv.py` (eller tilsvarende), `test_lagrede_svar.py` -- mønstrene for testene.
- `README.md` -- antall kall og kostnad for `lag_lagrede_svar`.

## Tasks & Acceptance

**Execution:**
- [ ] `app/ki/evaluering.py` + test -- `ForklaringRad`, `forklaring_del`, påstand, spørsmål og «vil lære» i både forklaringen og omformuleringene.
- [ ] `app/ki/claude_klient.py` + `test_claude_klient.py` -- operasjonen med falsk anthropic-klient: meldingen har andelen og listene, svaret er `Forklaring`, tidsavbrudd gir `KITidsavbrudd`.
- [ ] `app/ki/prompter/nokkelord_forklaring.md` + `README.md` i `ki/prompter/` -- gjør utkastet ferdig, status oppdatert.
- [ ] `app/ki/management/commands/lag_lagrede_svar.py` + `test_lag_lagrede_svar.py` -- operasjonen med falsk klient: 6 filer, `meta.resultat`, kall for D uten fil, feil midt i kjøringen.
- [ ] `README.md`, `docs/testplan.md`, `sprint-status.yaml` -- oppdater (4.6 `in-progress`, del 2 gjenstår).
- [ ] `docs/ki-logg/2026-12-09-story-4-6.md` + tabellen -- med tomt felt for gruppens vurderinger, som Ole skriver selv.
- [ ] **Venter på Ole:** kjør `lag_lagrede_svar --operasjon nokkelord_forklaring` (7 kall), sjekk inn filene og rapporten, og legg til testen i `test_lagrede_svar.py` for de 6 filene (validerer, riktig prompt-hash, `TestmodusKlient` gir dem).

**Acceptance Criteria:**
- Given hele testsuiten, when `pytest` kjøres fra `app/` uten nettverk, then alle tester passerer, også før den ekte kjøringen.
- Given `ClaudeKlient` og `TestmodusKlient`, when `nokkelord_forklaring(cv_tekst, annonse, sprak, resultat)` kalles, then gir begge `Forklaring` (testmodus når filene finnes).

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `cd app && pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: ingen endringer

**Manual checks:**
- Etter den ekte kjøringen: rapporten i `docs/evaluering/` har en forklaringsdel med 🔎 per par og 0 mulige påstander.
