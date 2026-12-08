---
title: 'Story 4.1: Testmodus-klient med lagrede svar'
type: 'feature'
created: '2026-12-07'
status: 'review'
route: 'dispatch'
baseline_commit: 'f56e7d9'
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `ki.hent_klient()` kaster `NotImplementedError` uten overstyring. Sensor kan derfor ikke få KI-svar uten API-nøkkel, og Epic 4 kan ikke bygges videre (story 4.2 og 4.3).

**Approach:** Lag `eksempel_hash` og `svarfil` i `ki/eksempelpar.py`, `TestmodusKlient` i `ki/testmodus_klient.py`, og la `ki.hent_klient()` velge klient etter AD-3. Krav: FR-9, FR-10, FR-11, NFR-2. Styres av AD-3, AD-6, AD-14, AD-17.

## Boundaries & Constraints

**Always:**
- Hashene for A, B og C regnes ut første gang de trengs, huskes med `functools.cache` og lagres ikke på disk (AD-6).
- Referanseteksten er `les_cv()` på parets CV-fil og `annonse.txt`, begge etter `normaliser()` (AD-6, AD-13).
- Eksemplene leses fra `settings.EKSEMPLER_DIR`, så testene kan bytte mappen (AD-6).
- Testene bruker egne svarfiler i `tmp_path`, ikke ekte svar, og tømmer cachen mellom testene (AD-17).
- Docstringen i hver ny modul og testfil nevner FR-ene eller AD-ene den realiserer (NFR-10).

**Never:**
- Ingen `les_cv`, `hent_eksempelpar`, `Fasit` eller `finn_eksempelpar` her. Det er story 2.1 og 2.4 (Haakon).
- Ingen `ClaudeKlient` (story 4.4) og ingen lagrede svar i `testdata/eksempler/*/svar/` (story 4.5).
- Ingen endring av filer i `dokumenter/`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Treff | CV-tekst og annonse for A, B eller C | Svaret i `svarfil()` validert mot returtypen | N/A |
| Linjeskift | Samme tekst med `\r\n` | Samme treff | N/A |
| Endret CV | CV-teksten for A med en linje til | `IkkeITestmodus` | Story 4.3 viser meldingen |
| Manglende fil | Treff, men ingen svarfil for språket | `IkkeITestmodus` | Som over |
| Ødelagt fil | Svarfil som ikke validerer mot returtypen | `KIUgyldigSvar` | Story 4.2 viser meldingen |
| Klientvalg | Overstyring / testmodus / KI-modus | `falsk_ki` / `TestmodusKlient` / `KIUgyldigNokkel` | `KIUgyldigNokkel` til story 4.4 |

**Beslutninger (Ole, 2026-12-07):**
- `les_cv()` fra story 2.1 finnes ikke ennå. `ki/eksempelpar.py` leser CV-fila gjennom `_les_cv(filnavn, innhold)`, som importerer `dokumenter.pdf_innlesing.les_cv` når den kalles. Testene bytter ut `_les_cv` med en som leser fila som UTF-8, og bruker egne filer, så de virker nå. I appen virker testmodus først når story 2.1 er flettet. Ole valgte dette framfor å vente på 2.1 eller å bruke `cv_kilde.txt` som referansetekst, og avklarer med Haakon at fila lages i 4.1. Story 2.1 legger `hent_eksempelpar` og `Fasit` til i den samme fila.
- En svarfil som ikke validerer, gir `KIUgyldigSvar`. Det står ikke i storyen. Det er Claudes forslag i planen, som Ole godkjente.
- Pull requesten lages når PR #73 (story 0.4) er flettet i `main`.

</frozen-after-approval>

## Code Map

- `app/config/settings.py` -- legg til `EKSEMPLER_DIR = BASE_DIR / "testdata" / "eksempler"`.
- `app/ki/eksempelpar.py` -- ny: `PAR_I_TESTMODUS`, `eksempel_hash`, `svarfil`, `_les_cv`, `_referansetekst`, `_par_hasher` (cachet) og `finn_par`.
- `app/ki/testmodus_klient.py` -- ny: `TestmodusKlient` med de fire operasjonene.
- `app/ki/__init__.py` -- `hent_klient()` velger klient etter AD-3.
- `app/ki/tests/` -- `test_eksempelpar.py`, `test_testmodus_klient.py`, og `test_hent_klient.py` oppdateres. `conftest.py` der lager eksempelmappen og tømmer cachen.

## Tasks & Acceptance

- [x] `eksempel_hash` og `svarfil` slik AD-6 beskriver dem, med filnavn `<operasjon>__<sprak>[__<tone>__<svarform>].json`.
- [x] Hashene for A, B og C regnes ut ved første bruk og huskes med `functools.cache`.
- [x] `TestmodusKlient` gir validerte svar ved treff og `IkkeITestmodus` uten treff eller fil.
- [x] `ki.hent_klient()`: overstyring, så `TestmodusKlient` i testmodus, ellers `KIUgyldigNokkel`.
- [x] Tester: treff for A, B og C, treff med `\r\n`, endret CV gir `IkkeITestmodus`, egne filer i `tmp_path` og tom cache mellom testene.
