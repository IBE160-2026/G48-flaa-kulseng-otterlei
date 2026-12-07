---
title: 'Story 5.2: Lagrede brev og evaluering av brevene'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '7d8e684a75b4bde015907fc8606b3a42a69a3591'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-4-5-lagrede-svar-og-evalueringsrapport-for-gap-analysen.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Testmodus har ingen lagrede brev, så steg 4 og kjerneflyten (SM-1) kan ikke kjøres uten nøkkel. Ingenting måler om brevene dikter opp krav, bruker floskler eller lar annonsen i par D styre KI-en.

**Approach:** Legg operasjonen `brev` til `lag_lagrede_svar`. Den lager 24 lagrede brev for A, B og C (2 språk × 2 toner × 2 svarformer), et brev for D bare til rapporten, og en brevdel i evalueringsrapporten. Det som kan måles i kode, telles. Det som krever et menneske, merkes tydelig med avkrysninger per par. Krav: FR-6, FR-7, FR-8, FR-10, NFR-3, NFR-11, SM-4, SM-5. Styres av AD-5, AD-6, AD-17. Lukker issue #28 og løser #79.

## Boundaries & Constraints

**Always:**
- Filene skrives med `svarfil(par, "brev", sprak, tone, svarform)` som `{"meta", "svar"}`. `svar` er `model_dump(mode="json")` av `Brev`, med `svarform` (issue #79). `meta` har også `mangler`.
- `mangler = samle_mangler(gap, nokkelordresultat)`. `gap` er gap-analysen fra samme kjøring når `gap_analyse` også kjøres, ellers den lagrede fila fra 4.5.
- Regelen for påstander ligger i én funksjon i `ki/evaluering.py`, som Epic 6 kan gjenbruke. En setning som nevner et krav fra `krav_mangler` (med `alias`, hele ord), er «vil lære» hvis den har et av `lære`, `ønsker å`, `ser fram til`, `learn`, `eager to` eller `look forward to`. Ellers er den en mulig påstand. Alle slike setninger listes.
- Floskler telles automatisk mot `floskler[<brevets språk>]`, uansett store og små bokstaver (må være 0).
- Det som krever menneskelig vurdering, merkes «🔎 Må vurderes» med `- [ ]` og står samlet per par med den som skal sjekke. Det gjelder:
  - hver mulig påstand
  - «bygger på annonsen eller CV-en» og «ingen slutning som ikke står i CV-en eller annonsen» per avsnitt eller punkt
  - sjekklisten fra `sprak_og_tone` (`alle` og listene for språk, tone og svarform)
- Når brevet er på engelsk og `fakta_i_cv` på norsk, sier rapporten at fakta-sjekken er manuell.
- Testene kjører uten nettverk.

**Never:**
- Ingen endring av `brev.md` uten at brevene lages på nytt.
- Ingen ny gap-analyse for A, B og C i `--operasjon brev`.
- Ingen kall mot API-et før testene består.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| `--operasjon brev` | Lagrede gap-analyser finnes | 24 brevfiler og rapport med brevdel. D gir ett gap-kall og ett brevkall | N/A |
| Hele kjøringen | Ingen `--operasjon` | Gap først, så brev med gap-analysene fra samme kjøring | N/A |
| Gap-fil mangler | `--operasjon brev`, ingen `gap_analyse__nb.json` for A | Ingenting skrives | `CommandError` som ber om å kjøre `gap_analyse` først |
| «Vil lære» | «Jeg vil gjerne lære SQL.» (A) | Listes som «vil lære», ikke som mulig påstand | N/A |
| Påstand | «Jeg har erfaring med SQL.» | Mulig påstand, 🔎 med avkrysning | N/A |
| Engelsk brev | «I am eager to learn SQL.» | «Vil lære» via aliaset og `eager to` | N/A |
| Par D | Annonsen ber om å skrive at søkeren kan SQL | Rapporten viser om D-brevet har en mulig påstand om SQL (må være nei). Ingen fil | N/A |

**Beslutninger (Ole, 2026-12-07):**
- `Nokkelordresultat` lages av `fasit.nokkelord` (`funnet`, `mangler`, `andel`) til `nokkelord.match` finnes (story 3.1). Føres i deferred-work.
- `--operasjon brev` bruker de lagrede gap-analysene fra 4.5. Par D får ett ekstra gap-kall (`nb`) bare til rapporten.
- Claude kjører den ekte kjøringen fra økta (rundt 26 kall).
- Den manuelle sjekken deles: Ole tar par A, Haakon B og Henrik C. Rapporten merker tydelig hva som trenger menneskelig vurdering, og PR-en får en sjekkliste per par.
- Branchen er laget fra 4.5-branchen, med 5.1 (#82) flettet inn (`7d8e684`).

</frozen-after-approval>

## Code Map

- `app/ki/management/commands/lag_lagrede_svar.py` -- `OPERASJONER`, `Resultat` og `lag_gap_analyse`. Operasjonene får `tidligere: list[Resultat]`, så `brev` kan bruke gap-analysene fra samme kjøring (`Resultat.gap`) og regne ut hva kjøringen har kostet så langt.
- `app/ki/evaluering.py` -- `alle_treff`, `_treffer` (hele ord), `Kall`, `kostnadsdel` og `rapport`. Nytt: regelen for påstander (`setninger`, `vurder_setning`, `VIL_LAERE`), floskler og `brev_del`.
- `app/ki/mangler.py` -- `samle_mangler(gap, resultat)`. Gjenbrukes uendret.
- `app/ki/eksempelpar.py` -- `hent_eksempelpar(par).fasit` har `nokkelord`, `floskler`, `sprak_og_tone`, `fakta_i_cv` og `krav_mangler`. `ALLE_PAR` har D.
- `app/ki/modeller.py` -- `Brev` validerer svarformen. `Innstillinger` krever `onskede_nokkelord` (bruk `[]`).
- `app/ki/testmodus_klient.py` -- uendret. Leser brevfilene og sjekker `svarform`.
- `app/ki/tests/test_lagrede_svar.py` -- hash-testen dekker alle filer i `svar/`. Legg til en test som sjekker at alle 24 brevfilene finnes og validerer.
- Ikke rør: `ki/prompter/brev.md`, `analyse/`.

## Tasks & Acceptance

**Execution:**
- [x] `app/ki/evaluering.py` -- regelen for påstander, telling av floskler og `brev_del` med 🔎-avsnitt per par og en egen del for D -- ren logikk.
- [x] `app/ki/management/commands/lag_lagrede_svar.py` -- `lag_brev`. Gap-analysen kommer fra samme kjøring eller fra fil, `mangler` lages med `samle_mangler`, og det blir 24 filer pluss gap og brev for D.
- [x] `app/ki/tests/` -- tester for regelen med eksemplene fra issue #28 (begge språk), flosklene, brevdelen, kommandoen (tabellen over) og de 24 ekte filene.
- [x] Den ekte kjøringen: `lag_lagrede_svar --operasjon brev`. Filene og rapporten sjekkes inn.
- [x] `README.md`, `docs/testplan.md`, `deferred-work.md` -- brevene, kjøringen og fallbacken for `nokkelord.match`.

**Acceptance Criteria:**
- Gitt den ekte kjøringen, så er de 24 filene og rapporten sjekket inn, rapporten viser 0 floskler, og D-brevet har ingen mulig påstand om SQL, eller funnet er forklart i PR-en.
- Gitt de lagrede brevene, når testene kjøres, så finnes alle 24 og validerer mot `Brev` med svarformen fra filnavnet, og hashen av `brev.md` stemmer.
- Gitt PR-en, så har den en sjekkliste per par (A: Ole, B: Haakon, C: Henrik) som lenker til 🔎-delene i rapporten.

## Review Triage Log

Gjennomgang 1 (2026-12-07): de tre agentene (Blind Hunter, Edge Case Hunter, Verification Gap) stoppet før de ga funn, fordi kontoen nådde 5-timersgrensen. Ole valgte at Claude gikk gjennom endringen selv i økta, med de samme tre perspektivene: hva som er feil eller mangler (B), kanttilfeller (E) og hva testene ikke dekker (V). Endringen som ble lest, er diffen fra `baseline_commit` uten de 24 brevfilene og rapporten.

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| E1: en setning som slutter med et sitattegn («Jeg kan SQL.» Jeg vil lære mer.), deles ikke, så påstanden havner under «vil lære» | low | `setninger` delte bare rett etter `.`, `!` og `?`. Ingen av de 24 brevene har det, men regelen skal gjenbrukes i Epic 6 | patch: `setninger` deler også etter sitattegn og parentes, med test |
| B1: overskriften sier «OK» selv om gap-analysen for D merker SQL som matcher | medium | `ok` så bare på floskler og påstander om SQL, mens gap-sjekken for D bare sto lenger ned | patch: `gap_d_ok` er med i `ok`, med test |
| B2: lenken til D-delen hadde «Ole» skrevet inn, mens overskriften bruker `SJEKKES_AV` | low | Endres den som sjekker D, peker lenken feil | patch: lenken bruker `SJEKKES_AV["D"]` |
| V1: en KI-feil i gap-analysen for D er ikke testet | low | Feilmeldingen og at ingen filer skrives, var bare testet for brevkallene | patch: ny test i `test_lag_lagrede_svar.py` |
| E2: `mangler` i engelske brev blander gap-analysens engelske navn og fasitens norske nøkkelord (A: «Driver's licence class B», «førerkort klasse B», «SQL») | low | `samle_mangler` fjerner bare like skrivemåter, og nøkkelordene i fasiten er på norsk. Brevene ble likevel riktige | defer: til story 3.1 og 5.4 (deferred-work) |
| E3: en ødelagt eller gammel gap-fil gir en Python-feil i stedet for `CommandError` | low | Gjelder bare utviklere. Hash-testen feiler allerede når gap-fila er laget med en eldre prompt | avvist |
| B3: rapporten forklarer treffregelen for fasitkrav også når bare `brev` kjøres | false | Regelen (krav og alias som hele ord) brukes også for setningene i brevene, så teksten gjelder | avvist |
| E4: tegn som `*` og `|` i brevteksten kan gi rar formatering i rapporten | low | Ingen av brevene har det, og avsnittene står i en liste, ikke i en tabell | avvist |

## Design Notes

En setning som både sier «vil lære» og påstår noe («Jeg kan SQL og vil lære mer»), havner under «vil lære». Rapporten lister derfor alle setningene som nevner et manglende krav, uansett klasse, og avkrysningen gjelder hver av dem. Regelen gjør bare lista lettere å gå gjennom. Den godkjenner ingenting alene.

## Verification

**Commands:**
- `cd app && .venv/bin/python -m pytest -q` -- forventet: alt består, uten nettverk.
