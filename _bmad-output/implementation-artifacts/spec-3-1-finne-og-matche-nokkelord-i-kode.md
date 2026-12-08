---
title: 'Story 3.1: Finne og matche nøkkelord i kode'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '6aa602ff51da536e4e71d89253a8b7b6b39ebc09'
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
- [x] `app/nokkelord/treff.py` -- ny modul med `finn_nokkelord`, `match` og innlesingen av ordlisten -- AD-7.
- [x] `app/nokkelord/__init__.py` -- re-eksporter de to funksjonene og oppdater docstringen.
- [x] `app/nokkelord/tests/test_treff.py` -- én test per rad i matrisen, pluss: samme inndata gir like utdata og sortert rekkefølge, ingen skrivemåte står under to nøkkelord, NFC (sammensatt og dekomponert «ø»), typografisk apostrof («driver’s licence»), duplikater i `match`.
- [x] `_bmad-output/implementation-artifacts/deferred-work.md` og issue #98 -- testen mot fasiten venter på #84.
- [x] `README.md` -- nevn `treff.py` i linjen om `nokkelord/`.

**Acceptance Criteria:**
- Given `nokkelord/`, when `test_arkitektur.py` kjører, then importerer ingen fil Django.
- Given hele testsamlingen, when `pytest` kjører fra `app/`, then består alt uten nettverk.

## Design Notes

Valg Claude tok, som Ole kan endre ved godkjenningen:
- **Ønskede nøkkelord er alltid med,** også når de ikke står i annonsen («tar med de ønskede nøkkelordene»). De konkurrerer ikke i regelen om lengste treff, så et ønsket «SQL Server» fjerner ikke SQL fra ordlisten.
- Ønskede nøkkelord får mellomrom først og sist fjernet, og tomme og duplikater fjernes uansett store og små bokstaver, selv om skjemaet i 3.2 også gjør det.
- `match` hopper over et nøkkelord med samme grunnform som et tidligere (casefold), så `andel` ikke telles dobbelt.
- Tekst og skrivemåter NFKC-normaliseres (ligaturer som «ﬁ» fra PDF blir vanlige bokstaver), og `’`, `‘`, `ʼ`, `´` og `` ` `` leses som `'`. Endret fra NFC etter gjennomgang 1 (E1, E2).
- `andel` avrundes ikke. Testene bruker `pytest.approx(..., abs=0.001)`.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest nokkelord tests/test_arkitektur.py` -- expected: alle består.
- `cd app && .venv/bin/pytest` -- expected: hele samlingen består uten nettverk.

## Implementation Notes

- Bygget direkte i økten fra spec-en (ingen underagent), fordi all konteksten allerede var lastet.
- `nokkelord/treff.py`: `ordliste()` med `functools.cache`, `_monster` med `lru_cache(maxsize=1024)`, siden ønskede nøkkelord kommer fra brukeren. `finn_nokkelord` gir kopier (`model_copy(deep=True)`), så den bufrede ordlisten ikke kan endres av den som kaller.
- `match` hopper også over et nøkkelord med tom grunnform.
- `test_treff.py` hadde 31 testfunksjoner (33 tester med parametriseringen) før gjennomgangen. Tre mutasjoner (`\b` i stedet for oppslagene, ingen regel om lengste treff, ingen `skiller_store_og_sma`) ga hver 2–3 feilende tester.
- `pytest` fra `app/`: 321 består. `manage.py check` og `makemigrations --check` gir ingen funn.
- Issue #98 har fått en kommentar om fasit-testen som venter på #84.
- Etter gjennomgang 1: NFKC i stedet for NFC i `_rens`, og apostrofene byttes før NFKC, fordi NFKC gjør `´` om til mellomrom og aksent. Grunnformen til et ønsket nøkkelord får ett mellomrom mellom ordene. Nye og rettede tester (NFD med «å», ligaturer, fem apostrofer, tom grunnform og tomme synonymer, casefold i `funnet`, to synonymer for samme ønskede ord). `test_treff.py` har nå 42 tester med parametriseringen.
- Den ferdige koden er kjørt mot A, B, C og D med `les_cv()` (et skript i økten, ikke sjekket inn): alle fire stemmer med `nokkelord` i fasiten.
- `pytest` fra `app/` etter gjennomgangen: 330 består.
- 2026-12-08, etter at #84 ble flettet: testen mot fasiten for A, B og C ligger i `nokkelord/tests/test_fasit.py`, med `hent_eksempelpar()` og `les_cv()` og uten ønskede nøkkelord. Den ligger i en egen fil fordi `hent_eksempelpar` trenger Django-innstillingene, så `test_treff.py` fortsatt er ren Python. `pytest` fra `app/`: 614 består.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-07): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V).

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| B1 Sprintstatusen sier `in-progress` mens spec-en sier `in-review` | false | Steg 5 i bmad-build setter storyen til `review` før commit. | avvist |
| B2 KI-logginnlegget er ikke fylt ut | false | KI-loggen fylles ut etter bygget og før PR-en, som CLAUDE.md sier. Vurderingene skal komme fra Ole. | avvist |
| B3 Ønsket «C» gir treff på «C#» og «C++» i CV-en | low | Stemmer, fordi `(?!\w)` slipper `#` og `+` gjennom. Men grensen er bestemt i AD-7 og i den låste delen av spec-en, og «C» står ikke i ordlisten. | avvist (etter kravet) |
| B4/E6 Grunnformen til et ønsket nøkkelord beholder mellomrom og linjeskift inni | low | `["Machine   learning"]` ga tre mellomrom i grunnformen som vises. Rettet direkte. | patch |
| B5/E9/E10 Ordlistetesten bruker en annen nøkkel enn `oppslag` | low | En dublett som bare skilte seg på NFC eller apostrof, ville bestått testen. Testen bruker nå `_nokkel`. | patch |
| B6/V3 Tom grunnform, tomme synonymer og to synonymer for samme ønskede ord er ikke testet | low | V viste at begge vaktene kan fjernes uten at en test feiler. Tester lagt til. | patch |
| B7 Påstanden om prototypen kan ikke spores | low | Den ferdige koden er nå kjørt mot A–D med `les_cv()`, og resultatet står i Implementation Notes. | patch |
| B8 «EXCEL» og «WORD» med bare store bokstaver gir ikke treff i annonsen | low | Følger av `skiller_store_og_sma` i AD-7 og den låste delen. Å rette det betyr å endre kravet. | avvist (etter kravet) |
| B9/E7 `oppslag` bygges hver gang, og regelen om lengste treff er O(n²) | low | E målte 0,8 s for en annonse på 15 000 tegn med bare «SQL». Vanlige annonser har noen titalls treff, og en raskere sveip gir mer kode. | avvist |
| B10 Testen av samme inndata beviser lite | false | Rekkefølgen kommer fra ordlisten, lister og `sorted`. Ingen mengde avgjør rekkefølgen, så hash-verdier påvirker ikke utdata. | avvist |
| V1 NFC-testen bruker «ø», som ikke har noen dekomponert form | medium | Stemmer (`NFD("ø") == "ø"`). V fjernet NFC uten at en test feilet. Byttet til «legemiddelhåndtering» og «Sjåfør», med en sjekk av at teksten faktisk er dekomponert. | patch |
| V2 Casefold-sorteringen av `funnet` er ikke testet | low | `sorted(funnet)` ga samme resultat i testene. `engelsk` er lagt til i `test_andel_og_sortering`. | patch |
| V-annet Vakten `annen != indeks` endrer ingenting | low | Stemmer, men vakten gjør regelen lettere å lese, og testen beskriver fortsatt riktig oppførsel. | avvist |
| E1 Ligaturer fra PDF («ﬁrst aid») gir ikke treff | medium | Bekreftet. PDF-er laget med LaTeX bruker ofte ligaturer. `_rens` bruker nå NFKC, med test. | patch |
| E2 `ʼ` og `´` leses ikke som apostrof | low | «Bachelor´s» er lett å skrive på norsk tastatur. Lagt til i tabellen, med test. | patch |
| E3 «VB.NET» gir ikke .NET | low | `(?<!\w)` stopper treffet, slik AD-7 sier. | avvist (etter kravet) |
| E4 «Straße» og «STRASSE» slås sammen, men matches ikke | low | Ingen ord i ordlisten har «ß», og det er lite sannsynlig i et ønsket nøkkelord. | avvist |
| E5 Ønsket «-» gir treff i «2019 - 2021» | low | Ingen vil skrive en strek som nøkkelord, og en vakt gir mer kode. Skjemaet i 3.2 kan avvise det. | avvist |
| E8 `ordliste()` gir bufrede objekter som kan endres | low | Ingen kode endrer dem, `ordliste()` er ikke eksportert fra pakken, og `finn_nokkelord` gir kopier. | avvist |
