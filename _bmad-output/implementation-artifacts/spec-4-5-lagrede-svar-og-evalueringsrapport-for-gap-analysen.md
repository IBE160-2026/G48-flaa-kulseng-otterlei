---
title: 'Story 4.5: Lagrede svar og evalueringsrapport for gap-analysen'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'b858edc2ebcf093a685c3e30ca9f6837d179ffab'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/app/ki/prompter/README.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Testmodus har ingen ekte lagrede svar (`testdata/eksempler/*/svar/` finnes ikke), og ingenting måler gap-analysen mot fasiten. Eksempelparene gir derfor `IkkeITestmodus`, og gruppa kan ikke vise at prompten holder.

**Approach:** Lag `python manage.py lag_lagrede_svar`. I KI-modus lager den `gap_analyse__nb.json` og `gap_analyse__en.json` for A, B og C med `{"meta", "svar"}`, og skriver en evalueringsrapport til `docs/evaluering/<dato>.md`. Kommandoen har en liste over operasjoner, så 4.6, 5.2 og 6.1 kan legge til sine. Krav: FR-5, FR-10, NFR-11, SM-3. Styres av AD-4, AD-6, AD-17.

## Boundaries & Constraints

**Always:**
- Kommandoen nekter å kjøre i testmodus, med en melding om hvorfor. Uten `--operasjon` kjører den alle operasjonene i lista. Med `--operasjon <navn>` kjører den bare den.
- Filnavnene kommer fra `eksempelpar.svarfil()`, og `svar` er `model_dump(mode="json")`. `meta` har `modell` og `prompt_hash` (sha256 av bytene i promptfila).
- Rapporten viser per par og språk: krav som mangler, men er merket som matcher (må være 0), krav som matcher, men er merket som mangler, fasitkrav som ikke står i svaret, svartid, tokens inn og ut, og kostnaden i USD per kall, per operasjon og totalt. Prisene er konstanter med datoen de ble sjekket.
- Et fasitkrav er funnet når `krav` eller et av `alias` står i `krav`-feltet til et av svarets krav, uansett store og små bokstaver. Statusen hentes fra det kravet. Begrunnelsene søkes ikke i.
- Fasiten leses bare gjennom `hent_eksempelpar()` (AD-17).
- Testene kjører uten nettverk. Kommandoen testes med en falsk klient.

**Never:**
- Ingen kall mot det ekte API-et før koden er ferdig og testene består. Da kjøres kommandoen én gang, og en ny kjøring bare etter en rettet prompt.
- Ingen endring av `gap_analyse.md` uten at kommandoen kjøres på nytt og rapporten viser 0.
- Ingen brev, CV-forbedring eller forklaring. Kommandoen gjør dem klare til 4.6, 5.2 og 6.1.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vanlig kjøring | KI-modus | 6 filer og én rapport | N/A |
| Testmodus | `TESTMODUS=true` | Ingenting skrives | `CommandError` med forklaring |
| Ukjent operasjon | `--operasjon foo` | Ingenting skrives | `CommandError` som lister de gyldige |
| KI-feil midt i | `KIFeil` på kall nr. 3 | Filene fra før beholdes, og ingen rapport skrives | `CommandError` med feiltypen, uten CV-tekst |
| Endret prompt | Promptfila endret, svarene ikke laget på nytt | Hash-testen feiler | Meldingen ber om `lag_lagrede_svar` |

**Beslutninger (Ole, 2026-12-07):**
- Det siste akseptansekriteriet (eksempelknapp A, «Analyser», steg 3) testes via `TestmodusKlient` for par A, fordi sidene fra Epic 2 og 3 ikke finnes. Resten føres i `deferred-work.md` og i PR-en.
- Branchen er laget fra 4.4-branchen, som har 4.1 med. PR #80 og #81 må flettes først.
- Til story 2.1 finnes, leser kommandoen CV-teksten fra `cv_kilde.txt` (A, C) og `cv.txt` (B), med `[VENSTRE]` og `[HØYRE]` fjernet. Story 2.1 krever at `les_cv` gir ordene i samme rekkefølge. `meta` får `cv_kilde`. Claudes forslag.
- 4.5 lager `Fasit` og `hent_eksempelpar()` i `ki/eksempelpar.py` etter AD-17. Haakon får beskjed i issue #75, så den delen av 2.1 ikke lages to ganger. Claudes forslag.
- Claude kjører den ekte kjøringen fra økta med nøkkelen i `app/.env` når koden er ferdig og testet (6 kall).
- Specen beholdes hel, på omtrent 2200 tokens.

</frozen-after-approval>

## Code Map

- `app/ki/claude_klient.py` -- `_spor` kaster bort `svar.usage`. Legg til `siste_bruk` (tokens inn og ut) som settes etter hvert kall. Ingen andre endringer.
- `app/ki/eksempelpar.py` -- `svarfil`, `PAR_I_TESTMODUS`, `OPERASJONER`. `Fasit` og `hent_eksempelpar` legges her, og `kildetekst(par)` som leser `cv_kilde.txt` eller `cv.txt` uten kolonnemerkene til 2.1 finnes.
- `app/ki/prompt.py` -- `PROMPTMAPPE` gir stien til promptfila for hashen.
- `app/ki/testmodus_klient.py` -- uendret. Leser filene kommandoen lager.
- `app/ki/management/commands/lag_lagrede_svar.py` -- ny. `OPERASJONER` er en ordbok fra navn til en funksjon som lager svarene og rapportdelen.
- `app/ki/evaluering.py` -- ny: sammenligning med fasiten og rapporten i Markdown, uten I/O, så de kan testes rent.
- `app/config/settings.py` -- `EVALUERING_DIR = BASE_DIR.parent / "docs" / "evaluering"`.
- `app/ki/tests/conftest.py` -- `eksempler` bytter ut `_les_cv`. Det gjenbrukes i kommandotestene.
- `app/testdata/eksempler/<par>/fasit.json` -- `krav_matcher` og `krav_mangler` med `alias`.

## Tasks & Acceptance

**Execution:**
- [x] `app/ki/eksempelpar.py` -- `Fasit`, `hent_eksempelpar`, referanseteksten -- etter beslutningene over.
- [x] `app/ki/claude_klient.py` -- `siste_bruk` -- rapporten trenger tokenbruken.
- [x] `app/ki/evaluering.py` -- `sammenlign_gap`, `kostnad_usd` og `skriv_rapport` -- ren logikk som kan testes.
- [x] `app/ki/management/commands/lag_lagrede_svar.py` -- kommandoen -- en operasjonsliste og `--operasjon`. Skriver filene først når alle kallene har lyktes.
- [x] `app/config/settings.py` -- `EVALUERING_DIR`.
- [x] `app/ki/tests/` -- tester for tabellen, sammenligningen (alias, store og små bokstaver), kostnaden, hash-testen og de ekte svarene for A, B og C, og at `TestmodusKlient` gir det lagrede svaret for par A med «SQL» og «Førerkort klasse B» som mangler.
- [x] `README.md`, `docs/testplan.md`, `deferred-work.md` -- kommandoen, den manuelle kjøringen og det som er utsatt.

**Acceptance Criteria:**
- Gitt den ekte kjøringen, når den er ferdig, så er de 6 filene og rapporten sjekket inn, og rapporten viser 0 krav som mangler, men er merket som matcher, for A, B og C.
- Gitt de lagrede gap-analysene, når testene kjøres, så har alle krav i `krav_mangler` statusen «mangler», og ingen krav i `krav_matcher` har det.

## Implementation Notes

- **Bygget direkte i økta**, uten subagent. Epic 4-konteksten ble også laget direkte.
- **Kommandoen og evalueringen:** `ki/management/commands/lag_lagrede_svar.py` og `ki/evaluering.py`. `OPERASJONER` er en ordbok fra navn til funksjon. En ny kjøring samme dag gir `<dato>-2.md`, så en rapport aldri overskrives. Tokenbruken leses med `getattr(klient, "siste_bruk", None)`, så `falsk_ki` kan brukes i testene uten endring (AD-17).
- **`prompt_hash`** ligger i `ki/prompt.py` og er sha256 av hele fila. `read_text` gjør `\r\n` om til `\n`, så hashen blir den samme på Windows.
- **Prisen** er 4 / 20 USD per million tokens inn / ut for `claude-opus-5-5`. Den er sjekket i Claude API-referansen 2026-12-07 og stemmer med issue #39.
- **Testene** setter `TESTMODUS` med `override_settings`, fordi `tests/test_arkitektur.py` forbyr `settings.TESTMODUS` utenfor `kjerne/testmodus.py`.
- **Den ekte kjøringen** 2026-12-07 (`--operasjon gap_analyse`): 6 kall, 23 sekunder og 0,0914 USD. 0 manglende krav var merket som matcher, og alle statusene var riktige. Rapporten er `docs/evaluering/2026-12-07.md`.
- **Overraskelse:** Tre fasitkrav ble ikke funnet, fordi fasiten manglet alias: «Driver's licence» (A og D, `en`), «Engelsk» (C, `nb`) og «Accounting» (B, `en`). Testen for A (`en`) feilet. Claude la til `driver's licence`, `engelsk` og `accounting` som alias, etter AD-17 («andre ord for kravet, også på andre språk»). Gruppa må bekrefte det i PR-en. Rapporten er ikke laget på nytt, så den viser hva første kjøring ga.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-07): Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V).

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| E1, E13, B3b: bare første treff sjekkes, så et manglende krav som også står som «matcher», blir ikke fanget | medium | `finn_krav` gir det første treffet, og `sammenlign_gap` ser bare på det | patch: `alle_treff`, og et krav fra `krav_mangler` flagges hvis ett treff er «matcher» |
| E2, B3a: delstreng uten ordgrenser («Git» i «GitHub», «SQL» i «NoSQL») | medium | `o in navn` i `finn_krav` | patch: hele ord med `(?<!\w)…(?!\w)` |
| E4: typografisk apostrof gir ikke treff | medium | «Driver’s licence» med U+2019 traff ikke `driver's licence` | patch: ’ og ‘ regnes som ' |
| E3: et tomt alias treffer alt | low, avvist | Fasiten er gruppas egne data, og ingen alias er tomme. Det er lite sannsynlig, og en sjekk ville gitt mer kode | – |
| E5, B6: oppdiktede krav og sitater måles ikke | medium | `GapResultat` måler bare fasitkravene | defer (ny måling, ført i deferred-work) |
| E6, B9a: kostnaden for betalte kall forsvinner når et kall feiler | low | `CommandError` sa ingenting om kall som var betalt | patch: `oppsummer_kostnad` i feilmeldingen |
| E7, V-annet 2, B9b: `siste_bruk` er `None` når `parse` kaster, selv om kommentaren sier noe annet | low | Kommentaren i `_spor` lovet for mye. Ved `ValidationError` finnes ikke svaret | patch: kommentaren og docstringen er rettet |
| E8: fullt minne eller full disk midt i skrivingen | low, avvist | Lite sannsynlig. Atomisk skriving ville gitt mer kode | – |
| E9: `kildetekst` uten fil eller med ukjent par | low, avvist | Bare for utviklere. Tracebacken sier hvilken fil som mangler | – |
| E10: kolonnemerke med mellomrom først eller BOM | false | Ingen av `cv_kilde.txt`-filene har det, og fila er gruppas egen | – |
| E11: linjeskift eller Markdown i kravnavnet ødelegger lista | low, avvist | Kravnavnene er korte (se rapporten), så det er lite sannsynlig | – |
| E12, B13b: specen sier `skriv_rapport`, men funksjonen heter `rapport` | avvist | Retting krever endring i specen | – |
| E14, V-annet 1, B7: den innsjekkede rapporten er utdatert etter aliasene | low | Tre rader «ikke funnet» stemmer ikke med dagens fasit | patch: merknad nederst i rapporten. Tallene er urørt |
| V1: tokenbruken gjennom kommandoen er ikke testet | medium (sjekket av V) | `FalskKlient` har ikke `siste_bruk` | patch: `test_tokenbruken_fra_klienten_havner_i_rapporten` |
| V2: radene i tabellen er ikke testet | medium (sjekket av V) | Bare overskriften var sjekket | patch: tester for hele radene, med alle tre feiltypene |
| B1: KI-logg mangler | low | Den skrives før PR-en, etter CLAUDE.md | patch: KI-logg i PR-en |
| B2: `epic-4-context.md` og epics.md (story 2.1) stemmer ikke med koden | low | `Fasit` og `hent_eksempelpar` ble laget i 4.5 | patch: begge er oppdatert |
| B4: overskriften sier «OK» selv om et manglende krav er utelatt | medium | `feil` telte bare `mangler_merket_matcher` | patch: `mangler_utelatt` telles og gir «IKKE OK» |
| B5: testen godtar at et krav som matcher, mangler i svaret | low | `treff is None or …` | patch: testen bruker `sammenlign_gap` og krever at alt er funnet |
| B8: prisen gjelder bare én modell | low | En annen `KI_MODELL` hadde gitt feil kostnad uten varsel | patch: `PRISER_USD_PER_MTOK` per modell. Ukjent modell gir «–» |
| B10: CV-kilden i rapporten er hardkodet | low | Teksten ble skrevet inn for hånd i `handle()` | patch: bygges fra `kildetekst()` per par |
| B11: den ekte veien i testmodus er ikke testet | low, avvist | Står allerede i docstringen til testfila og i deferred-work | – |
| B12: aliasene er skjeve, og `accounting` er for bredt | medium | `accounting` kunne truffet «Accounting software (Tripletex)» | patch: smalere alias for Regnskapsforståelse, nye alias for Tripletex og SQL på engelsk, og `bachelorgrad` for C (trengs med regelen om hele ord) |
| B13a: specen og sprint-status har ulik status | false | Sprint-status oppdateres i steg 5, når storyen settes til «review» | – |
| B14: desimalpunktum i rapporten | low | Resten av dokumentasjonen bruker komma | patch: `_desimal` med komma |
| B15: hash-testen kan bestå uten svarfiler | low, avvist | Gap-testen krever at alle seks filene finnes. Nye operasjoner får egne tester i 4.6, 5.2 og 6.1 | – |

## Design Notes

Kommandoen samler alle svarene i minnet og skriver dem bare når alle kallene har lyktes. Da blir de lagrede svarene aldri en blanding av gamle og nye.

## Verification

**Commands:**
- `cd app && pytest` -- forventet: alle testene består, uten nettverk.
- `cd app && TESTMODUS=true python manage.py lag_lagrede_svar` -- forventet: nektes med en melding.
