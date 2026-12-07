---
title: 'Story 6.1: KI-operasjonen for CV-forbedringsforslag med lagrede svar'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '33a467013da01eda05f01ac370312d87a2aa1aff'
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
- [x] `app/ki/evaluering.py` -- spørsmål i regelen, `CVRad`, `cv_del` -- AC for rapporten og issue #28.
- [x] `app/ki/tests/test_evaluering_brev.py` (eller ny `test_evaluering_cv.py`) -- spørsmålene på nb og en, påstand, oppdiktet sitat, tellingene i `cv_del`.
- [x] `app/ki/claude_klient.py` + `app/ki/tests/test_claude_klient.py` -- `cv_forbedring` med falsk anthropic-klient: prompten har `mangler`, svaret er `CVForbedringer`, tidsavbrudd gir `KITidsavbrudd`.
- [x] `app/ki/management/commands/lag_lagrede_svar.py` + `app/ki/tests/test_lag_lagrede_svar.py` -- operasjonen, med falsk klient: 6 filer, `meta.mangler`, manglende gap-fil.
- [x] Kjør `lag_lagrede_svar --operasjon cv_forbedring` (8 kall med par D) og sjekk inn filene og rapporten.
- [x] `app/ki/tests/test_lagrede_svar.py` -- de 6 filene finnes, validerer, har riktig prompt-hash, og `TestmodusKlient` gir dem for alle par og språk.
- [x] `_bmad-output/planning-artifacts/epics/.../epics.md`, `deferred-work.md` -- flytt `analyse`-kriteriet og `falsk_ki`-testen for `lag_cv_forbedring` fra 6.1 til 6.2, med begrunnelsen.
- [x] `docs/testplan.md`, `ki/prompter/README.md`, sprintstatus -- oppdater.

**Acceptance Criteria:**
- Given `CVForbedringer`, when `ClaudeKlient` og `TestmodusKlient` kalles med `cv_forbedring(cv_tekst, annonse, sprak, mangler)`, then begge gir `CVForbedringer`.
- Given evalueringsrapporten, when den skrives, then har den en CV-del per par med de to tellingene, og spørsmål telles ikke som påstander, verken for CV-forslagene eller brevene.

## Verification

**Commands:**
- `cd app && pytest` -- expected: alle testene består uten nettverk.
- `cd app && ruff check .` -- expected: ingen funn (hvis ruff er satt opp, som i 5.2).

**Manual checks (if no CLI):**
- Rapporten i `docs/evaluering/` har en CV-del med 🔎 per par, og begge tellingene er 0.

## Review Triage Log

Gjennomgang 1 (2026-12-07): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V, ingen hull i testene).

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| B1 Ingen KI-logg | false | KI-loggen skrives før PR-en, etter bygget, som CLAUDE.md sier. Den hører ikke til diffen fra bmad-build. | avvist |
| B2/E8 Par D får to gap-kall i en full kjøring | low | Testen låser `["gap_analyse", "brev"] + … + ["gap_analyse", "cv_forbedring"]`. Kallet betales to ganger, og D-delene i brev og CV kan vise ulike gap-analyser. | patch |
| B3/E4 Et spørsmål som forutsetter kravet («Du kan jo SQL, ikke sant?») telles ikke som påstand, heller ikke for SQL i D | low | Det skjer, men regelen er bestemt i akseptansekriteriet («en setning som slutter med «?», er et spørsmål … Det gjelder også brevene»). Spørsmålene står fortsatt under 🔎 og sjekkes for hånd. | avvist (etter kravet) |
| B4/E1/E2/V1 Tom `del_av_cv` regnes som sitat fra CV-en | medium | `normaliser("") in …` er alltid sann (V sjekket det). Modellen tillater tom streng, så målingen og testen av filene kan bli lurt. | patch |
| B5 Ingenting sjekker sitatet når forslagene vises i 6.2 | medium | Er ikke en feil i 6.1, men 6.2 må avgjøre hva som vises når `del_av_cv` ikke står i CV-en. | defer |
| B6/E5/E6 Tabellene viser ikke alle klassene (brev mangler «Spørsmål», CV mangler «Vil lære») | low | Radene summerer ikke til setningene som er listet. Rettes ved å legge til én kolonne i hver tabell. | patch |
| B7 `er_sporsmal` kjenner ikke `’`, `‘` og `“` etter «?» | low | «‘Do you know SQL?’» blir en mulig påstand. Rettes ved å legge tegnene til i `_ETTER_SPORSMAL`. | patch |
| B8 Første rapport (`-4.md`) er ikke merket som erstattet | low | Rapportene er laget av kommandoen og redigeres ikke for hånd, og eldre rapporter fra samme dag er heller ikke merket. Testplanen og prompt-README lenker til riktig rapport. | avvist |
| B9 Setningen om oppsett i testplanen er uklar | low | «fra fasiten til story 3.1 finnes» mangler komma. | patch |
| B10 Flyttingen av kriteriene står ikke i `docs/endringer/` | false | CLAUDE.md krever det for større endringer etter tilbakemelding. Denne flyttingen står i `epics.md`, `deferred-work.md` og spec-en. | avvist |
| B11a `CVRad` er frosset, men har en liste, så `hash()` feiler | false | Ingen kode hasher radene, og `BrevRad` har samme mønster. | avvist |
| B11b Egenskapene i `CVRad` regnes ut på nytt hver gang | low | Det er 7 rader med under 10 forslag hver, så det merkes ikke. | avvist |
| B11c Importrekkefølgen i `test_lagrede_svar.py` og overflødige parenteser i `test_lag_lagrede_svar.py` | low | Rettes rett i koden. | patch |
| B12 Testene sjekker ikke språket i filene eller at `meta.mangler` stemmer med `samle_mangler` | low | Testene blir sterkere, men da kommer det nye tester. Hash-testen fanger at prompten er endret. | avvist |
| E3 Sitat over linjeskift, NBSP eller «» gir en falsk IKKE OK | low | Det feiler høylytt i rapporten og i testen av filene, og prompten ber om ordrett utdrag. Dagens filer består. | avvist |
| E7 En tom forslagsliste gir OK | low | `test_cv_forslagene_finnes_validerer_og_siterer_cv_en` krever minst ett forslag i de sjekkede filene, så det oppdages. | avvist |
