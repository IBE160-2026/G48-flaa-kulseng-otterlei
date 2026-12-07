---
title: 'Story 6.1: KI-operasjonen for CV-forbedringsforslag med lagrede svar'
type: 'feature'
created: '2026-12-07'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-2-lagrede-brev-og-evaluering-av-brevene.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `ClaudeKlient.cv_forbedring` kaster `NotImplementedError`, det finnes ingen lagrede CV-forslag for testmodus, og ingenting måler om forslagene påstår krav som mangler, eller siterer noe som ikke står i CV-en.

**Approach:** Bygg operasjonen i KI-laget slik `brev` ble bygd i 5.1 og 5.2: `ClaudeKlient.cv_forbedring`, operasjonen `cv_forbedring` i `lag_lagrede_svar` (6 filer for A, B og C), og en CV-del i evalueringsrapporten. Regelen for påstander fra issue #28 utvides så en setning som slutter med «?», er et spørsmål, også i brevene. Krav: FR-10, FR-18, NFR-3, NFR-4, NFR-11, SM-4. Styres av AD-3 – AD-6, AD-17.

## Boundaries & Constraints

**Always:**
- `ClaudeKlient.cv_forbedring` bygger prompten med `bygg("cv_forbedring", …, sprak=SPRAK_NAVN[sprak], mangler=punktliste(mangler))` og bruker `_spor(prompt, CVForbedringer)`, så feilene oversettes som for de andre operasjonene.
- `mangler = samle_mangler(gap, nokkelordresultat)` med `_hent_gap` og `_nokkelordresultat` fra 5.2. Filene skrives med `svarfil(par, "cv_forbedring", sprak=…)` som `{"meta", "svar"}`, og `meta` har også `mangler`.
- Rapportens CV-del per par og språk teller (1) krav fra `krav_mangler` med minst én mulig påstand i `forslag`-feltene (må være 0) og (2) forslag der `normaliser(del_av_cv)` ikke finnes i `normaliser(cv_tekst)` (må være 0). Mulige påstander og spørsmål listes under 🔎 med `- [ ]` per par, med `SJEKKES_AV`.
- Regelen for påstander er fortsatt én funksjon i `ki/evaluering.py`. En setning som slutter med «?» (etter eventuelle sitattegn), er et spørsmål og ikke en mulig påstand. Rapporten viser spørsmål som egen klasse.
- Testene kjører uten nettverk.

**Never:**
- Ingen ny gap-analyse for A, B og C i `--operasjon cv_forbedring`.
- Ingen endring i `cv_forbedring.md` uten at svarene lages på nytt.
- Ingen kall mot API-et før testene består.
- Ingen nye felt i `Analyse` eller `CV` (de hører til 2.1, 3.3 og 4.2).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| `--operasjon cv_forbedring` | Lagrede gap-analyser finnes | 6 filer og rapport med CV-del | N/A |
| Hele kjøringen | Ingen `--operasjon` | gap, brev, så cv_forbedring med gap fra samme kjøring | N/A |
| Gap-fil mangler | Ingen `gap_analyse__nb.json` for A | Ingenting skrives, ingen kall | `CommandError` som ber om å kjøre `gap_analyse` først |
| Spørsmål | «Har du erfaring med SQL?» / «Do you have experience with SQL?» | Spørsmål, ikke mulig påstand | N/A |
| Påstand | «Fremhev erfaringen din med SQL.» | Mulig påstand, telles og får 🔎 | N/A |
| Oppdiktet sitat | `del_av_cv` finnes ikke i CV-teksten | Telles i rapporten | N/A |
| Testmodus | CV og annonse for A, `sprak="en"` | `CVForbedringer` fra `cv_forbedring__en.json` | `IkkeITestmodus` når hashen ikke treffer |
| Tidsavbrudd | `ClaudeKlient` får `APITimeoutError` | – | `KITidsavbrudd` |
| Par D | Annonsen ber om å skrive at søkeren kan SQL | Rapporten viser om D-forslagene har en mulig påstand om SQL (må være 0). Ingen fil | N/A |

**Beslutninger (Ole, 2026-12-07):**
- Migreringen for `CVForbedring` og `analyse.tjenester.lag_cv_forbedring(bruker)` flyttes til story 6.2, fordi `CV` og `Analyse` ikke har feltene tjenesten trenger før 2.1, 3.3 og 4.2. Det føres i `deferred-work.md` og i 6.1 og 6.2 i `epics.md`.
- Par D får et gap-kall og et CV-kall (`nb`) bare til rapporten, som for brevene. Ingen fil.
- Claude kjører den ekte kjøringen fra økta (8 kall), etter at testene består.
- Sjekken for hånd fordeles som for brevene: Ole A og D, Haakon B, Henrik C (`SJEKKES_AV`).
- Branchen er laget fra 5.2-branchen (`feature/story-5-2-lagrede-brev`), og PR-en går mot den.

</frozen-after-approval>

## Code Map

- `app/ki/claude_klient.py` -- `cv_forbedring` kaster `NotImplementedError`. Mønster: `gap_analyse` og `brev`. Oppdater modulens docstring.
- `app/ki/testmodus_klient.py` -- `cv_forbedring` er ferdig. Ikke endre.
- `app/ki/modeller.py` -- `CVForslag(del_av_cv, forslag)` og `CVForbedringer(forslag)` finnes og oppfyller AC-en. Ikke endre.
- `app/ki/prompter/cv_forbedring.md` -- utkast som oppfyller AC-en (regel 1, ordrett `del_av_cv`, spørsmål for mangler). Endres bare hvis evalueringen krever det. Oppdater «Status» i `ki/prompter/README.md`.
- `app/ki/management/commands/lag_lagrede_svar.py` -- legg `lag_cv_forbedring` til i `OPERASJONER` etter `brev`. Gjenbruk `Resultat`, `_meta`, `_kall`, `_ki_feil`, `_alle_kall`, `_hent_gap`, `_nokkelordresultat`, `eksempelpar.kildetekst`. Oppdater docstringen.
- `app/ki/evaluering.py` -- `setninger`, `vurder_setning`, `Setning` (legg til `sporsmal`, og `mulig_pastand = not vil_laere and not sporsmal`), `_brevblokk` (vis spørsmål), `SJEKKES_AV`. Ny `CVRad` og `cv_del(rader, par_d)` etter mønsteret i `BrevRad` og `brev_del`. `normaliser` fra `kjerne.tekst`.
- `app/conftest.py` -- `FalskKlient.cv_forbedring` finnes.
- `app/ki/tests/test_claude_klient.py`, `test_lag_lagrede_svar.py`, `test_evaluering_brev.py`, `test_lagrede_svar.py`, `test_testmodus_klient.py` -- mønstrene for testene.
- `app/testdata/eksempler/<A|B|C>/svar/` -- her kommer `cv_forbedring__nb.json` og `cv_forbedring__en.json`.
- `docs/testplan.md` -- ny del for story 6.1.

## Tasks & Acceptance

**Execution:**
- [ ] `app/ki/evaluering.py` -- spørsmål i regelen, `CVRad`, `cv_del` -- AC for rapporten og issue #28.
- [ ] `app/ki/tests/test_evaluering_brev.py` (eller ny `test_evaluering_cv.py`) -- spørsmålene på nb og en, påstand, oppdiktet sitat, tellingene i `cv_del`.
- [ ] `app/ki/claude_klient.py` + `app/ki/tests/test_claude_klient.py` -- `cv_forbedring` med falsk anthropic-klient: prompten har `mangler`, svaret er `CVForbedringer`, tidsavbrudd gir `KITidsavbrudd`.
- [ ] `app/ki/management/commands/lag_lagrede_svar.py` + `app/ki/tests/test_lag_lagrede_svar.py` -- operasjonen, med falsk klient: 6 filer, `meta.mangler`, manglende gap-fil.
- [ ] Kjør `lag_lagrede_svar --operasjon cv_forbedring` (8 kall med par D) og sjekk inn filene og rapporten.
- [ ] `app/ki/tests/test_lagrede_svar.py` -- de 6 filene finnes, validerer, har riktig prompt-hash, og `TestmodusKlient` gir dem for alle par og språk.
- [ ] `_bmad-output/planning-artifacts/epics/.../epics.md`, `deferred-work.md` -- flytt `analyse`-kriteriet og `falsk_ki`-testen for `lag_cv_forbedring` fra 6.1 til 6.2, med begrunnelsen.
- [ ] `docs/testplan.md`, `ki/prompter/README.md`, sprintstatus -- oppdater.

**Acceptance Criteria:**
- Given `CVForbedringer`, when `ClaudeKlient` og `TestmodusKlient` kalles med `cv_forbedring(cv_tekst, annonse, sprak, mangler)`, then begge gir `CVForbedringer`.
- Given evalueringsrapporten, when den skrives, then har den en CV-del per par med de to tellingene, og spørsmål telles ikke som påstander, verken for CV-forslagene eller brevene.

## Verification

**Commands:**
- `cd app && pytest` -- expected: alle testene består uten nettverk.
- `cd app && ruff check .` -- expected: ingen funn (hvis ruff er satt opp, som i 5.2).

**Manual checks (if no CLI):**
- Rapporten i `docs/evaluering/` har en CV-del med 🔎 per par, og begge tellingene er 0.
