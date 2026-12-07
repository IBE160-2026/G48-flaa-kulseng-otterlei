---
title: 'Story 2.1: Lese CV-teksten fra PDF og TXT'
type: 'feature'
created: '2026-12-07'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Appen kan ikke lese CV-filer. Uten `les_cv` kan ikke opplastingen (2.2) og eksempelknappen (2.4) bygges, og `TestmodusKlient` fra 4.1 gir `ModuleNotFoundError` i appen (issue #75). `pdfplumber` blander kolonnene i to-kolonne-CV-en C.

**Approach:** Lag `dokumenter/pdf_innlesing.py: les_cv(filnavn, innhold: bytes) -> str` med feiltypene i AD-13, og les PDF-er side for side: finn en loddrett stripe uten tekst, og les toppen, venstre og høyre kolonne hver for seg med `page.crop()`. Legg feltene `filnavn`, `fil` og `tekst` til `CV` med egen migrering, slik docstringen fra 0.4 sier. Krav: FR-1, NFR-2, SM-2. Styres av AD-6, AD-9, AD-13, AD-17.

## Boundaries & Constraints

**Always:**
- `les_cv` er den eneste som leser CV-filer og sjekker type og størrelse. Endelsen (`.pdf`/`.txt`, uansett store og små bokstaver) avgjør typen, og en PDF må starte med `%PDF-` (AD-13).
- Størrelsen sjekkes først: over `CV_FIL_MAKS_BYTE` gir `ForStorFil`. Nøyaktig 5 MB er lov.
- TXT: UTF-8 med eller uten BOM, ellers cp1252. Teksten returneres som den er. Normalisering skjer hos den som sammenligner (`normaliser()`).
- `FeilFiltype`, `ForStorFil` og `TomPDF` arver fra `InnlesingFeil` og ligger i `pdf_innlesing.py`. Meldingene til 2.2 legges i `kjerne/meldinger.py` med ordlyden fra EXPERIENCE.md.
- `dokumenter` importerer aldri `ki` eller `analyse` (AD-2). Feltene er `KryptertTekstFelt`/`KryptertBinaerFelt` (AD-9).
- Docstringen i hver ny modul og testfil nevner FR-ene eller AD-ene (NFR-10).

**Never:**
- Ikke `Fasit` eller `hent_eksempelpar`: de lages i story 4.5 (#84), avtalt i #75. Testen av at `fakta_i_cv` for D er lik A venter på #84 (føres i `deferred-work.md`).
- Ingen view, skjema eller tjeneste (2.2), ingen OCR, ingen `pypdf`, og ingen endring av `ki/eksempelpar.py` utover det testene trenger.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| PDF, én kolonne | `cv.pdf` for A og D | Alle ordene i `cv_kilde.txt` i samme rekkefølge | N/A |
| PDF, to kolonner | `cv.pdf` for C | Topp, så hele venstre kolonne, så hele høyre | N/A |
| Datokolonne | Én kolonne med dato til venstre og tekst til høyre | Leses linje for linje, ikke som to kolonner | N/A |
| TXT | `cv.txt` for B, også med BOM og som cp1252 | Samme tekst som fila etter `normaliser()` | N/A |
| Feil type | `.docx`, ingen endelse, `.pdf` uten `%PDF-`, `.txt` som starter med `%PDF-` | — | `FeilFiltype` |
| For stor | 5 MB + 1 byte | — | `ForStorFil` |
| PDF uten tekst | Side uten tekst | — | `TomPDF` |
| Ødelagt PDF | Starter med `%PDF-`, men `pdfplumber` kan ikke åpne den | — | `TomPDF` |
| Tom TXT | `.txt` med bare mellomrom eller ingenting | Tom tekst (2.2/2.3 avviser den) | N/A |

**Beslutninger (Haakon, 2026-12-07):**
- Issue #74: 2.1 legger meldingen «Filen er større enn 5 MB.» i `meldinger.py`. Sjekken av `CONTENT_LENGTH` og testen lages i opplastingsviewet i 2.2, og #74 får en kommentar om det.
- En tom TXT gir tom tekst, og 2.2/2.3 avviser den med meldingen for tom CV-tekst. En ødelagt PDF gir `TomPDF`. Ingen ny feiltype.
- Spec-en beholdes samlet (omtrent 2 300 tokens), også med feltene i `CV`.

</frozen-after-approval>

## Code Map

- `app/kjerne/grenser.py` -- `CV_FIL_MAKS_BYTE` (5 MB). Gjenbruk.
- `app/kjerne/felt.py` -- `KryptertTekstFelt` og `KryptertBinaerFelt` til de nye feltene.
- `app/kjerne/meldinger.py` -- legg til `FIL_FEIL_TYPE`, `FIL_FOR_STOR` og `PDF_UTEN_TEKST` (EXPERIENCE.md, rad «Ugyldig fil» og «PDF uten tekst»).
- `app/dokumenter/models.py` + `migrations/0001_initial.py` -- `CV` har bare `bruker`. 0001 er flettet og endres ikke. Lag `0002`.
- `app/ki/eksempelpar.py` -- `_les_cv(filnavn, innhold)` importerer `dokumenter.pdf_innlesing.les_cv` når den kalles. `_cv_fil(par)` og `finn_par` finnes. `ki/tests/conftest.py` tømmer hash-cachen automatisk.
- `app/testdata/eksempler/{A,C,D}/cv.pdf` + `cv_kilde.txt`, `B/cv.txt` -- referansene. `[VENSTRE]`/`[HØYRE]` i C markerer kolonnene. Kulepunkt er `- ` i kilden og `•` i PDF-en.
- `app/testdata/lag_cv_pdf.py` -- `lag_pdf(kilde, ut)` kan lage test-PDF-er i `tmp_path` (for eksempel A uten FERDIGHETER, som gir datokolonnen alene).
- `app/tests/test_arkitektur.py` -- sjekker at `dokumenter` ikke importerer `ki`.
- `docs/testplan.md` -- ny seksjon for 2.1.

## Tasks & Acceptance

**Execution:**
- [ ] `app/dokumenter/pdf_innlesing.py` -- `les_cv`, feiltypene og kolonnelesingen (se Design Notes) -- FR-1, AD-13
- [ ] `app/kjerne/meldinger.py` -- de tre meldingene -- AD-20
- [ ] `app/dokumenter/models.py` + `migrations/0002_*.py` -- `filnavn` og `tekst` (`KryptertTekstFelt`), `fil` (`KryptertBinaerFelt`) -- FR-1, AD-9
- [ ] `app/dokumenter/tests/test_pdf_innlesing.py` -- matrisen, ordrekkefølgen for A, C og D, venstre og høyre kolonne i C som sammenhengende blokker, og B mot fila -- SM-2
- [ ] `app/ki/tests/test_eksempelpar.py` -- `finn_par` gir A, B og C for de ekte filene uten å bytte ut `_les_cv`, og `cv_kilde.txt` for D er lik A -- issue #75, AD-6
- [ ] `docs/testplan.md` -- seksjon for `fakta_i_cv` mot `les_cv` for A, B og C, «ikke kjørt» til Haakon har sjekket -- AD-17, SM-2
- [ ] `deferred-work.md`, `README.md` -- D-testen for `fakta_i_cv` venter på #84, sjekken av `CONTENT_LENGTH` gjøres i 2.2 (#74), og mappestrukturen

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` gir ingen endringer
- Given `TestmodusKlient` i appen, when `ki.eksempelpar.finn_par` kalles med teksten fra `les_cv` og annonsen for A, B eller C, then gir den paret uten `ModuleNotFoundError`

## Design Notes

Kolonnestripen (prøvd på A, C og D 2026-12-07 med en prototype): Del hver side i linjer etter `top` fra `extract_words()`. Gå nedenfra og opp, og hold snittet av de ledige x-intervallene mellom 15 % og 85 % av sidebredden. Stopp når ingen stripe er minst 12 pt bred. Linjene fra der og ned er kolonnene, og det over er toppen. Godta stripen bare når det er minst 5 linjer, og venstre side har minst to linjer med tre eller flere ord. Uten den siste regelen blir en CV med datokolonne (A uten FERDIGHETER) delt feil. Resultat: C har stripen ved x ≈ 204–244, og A og D får ingen. Ordene kommer i samme rekkefølge som i `cv_kilde.txt` for alle tre (170, 133 og 170 ord).

## Verification

**Commands:**
- `cd app && python -m pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»
