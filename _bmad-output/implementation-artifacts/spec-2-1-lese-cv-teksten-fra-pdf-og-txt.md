---
title: 'Story 2.1: Lese CV-teksten fra PDF og TXT'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
baseline_commit: '72447df444c2519ae89432c170a5033cd976854b'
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
- [x] `app/dokumenter/pdf_innlesing.py` -- `les_cv`, feiltypene og kolonnelesingen (se Design Notes) -- FR-1, AD-13
- [x] `app/kjerne/meldinger.py` -- de tre meldingene -- AD-20
- [x] `app/dokumenter/models.py` + `migrations/0002_*.py` -- `filnavn` og `tekst` (`KryptertTekstFelt`), `fil` (`KryptertBinaerFelt`) -- FR-1, AD-9
- [x] `app/dokumenter/tests/test_pdf_innlesing.py` -- matrisen, ordrekkefølgen for A, C og D, venstre og høyre kolonne i C som sammenhengende blokker, og B mot fila -- SM-2
- [x] `app/ki/tests/test_eksempelpar.py` -- `finn_par` gir A, B og C for de ekte filene uten å bytte ut `_les_cv`, og `cv_kilde.txt` for D er lik A -- issue #75, AD-6
- [x] `docs/testplan.md` -- seksjon for `fakta_i_cv` mot `les_cv` for A, B og C, «ikke kjørt» til Haakon har sjekket -- AD-17, SM-2
- [x] `deferred-work.md`, `README.md` -- D-testen for `fakta_i_cv` venter på #84, sjekken av `CONTENT_LENGTH` gjøres i 2.2 (#74), og mappestrukturen

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` gir ingen endringer
- Given `TestmodusKlient` i appen, when `ki.eksempelpar.finn_par` kalles med teksten fra `les_cv` og annonsen for A, B eller C, then gir den paret uten `ModuleNotFoundError`

## Implementation Notes

- **`fil` og de andre feltene er påkrevd.** Migreringen `0002` er skrevet for hånd med `preserve_default=False`, fordi `makemigrations` ikke kan spørre om standardverdi uten terminal. Fiksturen `kjede` i `analyse/tests/test_models.py` fyller inn feltene.
- **cp1252:** De fem bytene som ikke finnes i cp1252, blir `�` (`errors="replace"`) i stedet for en feil. Spec-en sier ikke hva som skal skje, og en TXT som ikke er UTF-8, er nesten alltid laget på Windows.
- **Ødelagt PDF:** Alle unntak fra `pdfplumber` og kolonnelesingen blir `TomPDF() from None`, så ingen del av fila følger med i unntaket (AD-9).
- **`tests/test_arkitektur.py`** sjekket ikke at `dokumenter` ikke importerer `ki`, slik Code Map sa. Testen er lagt til.
- **`ki/eksempelpar.py`** er ikke endret. Docstringen sier fortsatt at `les_cv` kommer i story 2.1, og at `hent_eksempelpar` og `Fasit` legges til her. #84 endrer den samme fila.
- Verifisert: 284 bestått og 1 hoppet over. `makemigrations --check` med `config.settings_test` gir «No changes detected».
- **Gjennomgang 1, E5:** `_finn_kolonner` teller bare ord med bokstaver og uten sifre mot `LANG_LINJE_MIN_ORD` (`_er_ord`), og docstringen i modulen sier det samme. Ny test: A uten FERDIGHETER med «2024 – 2027» leses som én kolonne. Testen feiler med den gamle tellingen.
- **Gjennomgang 1, B1:** `TomPDF` kastes etter `except`-blokken, så `__context__` er `None`. `test_odelagt_pdf_gir_tom_pdf` sjekker `__context__ is None`.
- **Gjennomgang 1, V1:** Ny test med to referanser side om side nederst (4 linjer) under et avsnitt over hele bredden. Siden leses som én kolonne, og testen feiler med `KOLONNE_MIN_LINJER = 0`.
- **Gjennomgang 1, B6:** Ny test med to kolonner fra toppen av siden (`forste == 0`, ingen topp). Venstre kolonne kommer før høyre, og testen feiler når grenen `skille = y0` endres.
- **Gjennomgang 1, B8:** Krypteringstesten sjekker at hver kolonne starter med `gAAAAA` og dekrypteres med `kjerne.kryptering.dekrypter` til verdien som ble lagret. Den misvisende kommentaren er fjernet.
- **Gjennomgang 1, V-a:** Docstringen i `0002` sier at kolonnene er NOT NULL, og at standardverdiene bare fyller rader som finnes fra før.
- **Gjennomgang 1, B12:** Tom linje mellom de to nye punktene i `deferred-work.md`.

## Spec Change Log

- **Gjennomgang 1 (2026-12-07), bad_spec. Bare kolonneregelen ble endret. Resten av koden ble ikke rullet tilbake.**
  - **Funn:** E5 (Edge Case Hunter). Regelen «minst to linjer med tre eller flere ord til venstre» teller «2024 – 2027» som tre ord. Prøvd med A uten FERDIGHETER og mellomrom rundt tankestreken: alle datoene kom før teksten.
  - **Endret:** Design Notes. Bare ord med bokstaver og uten sifre teller.
  - **Unngår:** at en vanlig CV med datokolonne og «år – år» blir lest i feil rekkefølge.
  - **KEEP:** All annen kode og alle tester beholdes. Endringen gjelder én telling i `_finn_kolonner` og en ny test. Å rulle tilbake og lage rundt 600 linjer på nytt ville gitt samme kode. Dette avviker fra bmad-build, som ellers ruller tilbake all kode ved bad_spec, på samme måte som i story 0.4.

## Review Triage Log

Gjennomgang 1 (2026-12-07), tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V).

| Funn | Påstand | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| E5 | Datoer med flere ord deler en datokolonne-CV i to kolonner | medium | Prøvd: A uten FERDIGHETER med «2024 – 2027» gir alle datoene før teksten | bad_spec |
| V1 | Regelen om minst 5 linjer er ikke dekket av noen test | medium | Bekreftet av laget med mutasjon: alle testene passerer med regelen fjernet | patch: test med kort hale i to deler |
| B1 | `raise TomPDF() from None` beholder det opprinnelige unntaket i `__context__` | low | Riktig, Python setter `__context__` også med `from None`. Docstringen og testen lover mer enn koden gjør | patch: kast utenfor `except`, test `__context__ is None` |
| B8 | Krypteringstesten beviser ikke kryptering | medium | Et Fernet-token er base64url og kan aldri inneholde `%`, `.` eller mellomrom, så testen ville passert også uten kryptering (FR-15) | patch: kolonnene starter med `gAAAAA` og dekrypteres til verdien |
| B6 | Kolonner fra toppen av siden (`forste == 0`) er ikke testet | low | Riktig, grenen `skille = y0` kjøres ikke av noen test | patch: test med to kolonner fra toppen |
| V-a | «Feltene er påkrevd» stemmer ikke | low | `get_default()` gir `''`, så `CV.objects.create(bruker=…)` virker. Feltene er bare `NOT NULL` | patch: rett ordlyden i docstringen til migreringen |
| B12 | `deferred-work.md` mangler tom linje mellom de nye punktene | low | Riktig | patch |
| B2, E1, E2 | Den brede `except` gjør en feil i kolonnekoden om til `TomPDF`, og `crop` kan få en boks utenfor siden | low | Riktig at en feil ville vist meldingen om skannet PDF, men ingen slik feil er vist. Retting krever ekstra greiner | avvist |
| B3 | Passordbeskyttet PDF gir meldingen om skannet PDF | low | Riktig, men sjelden for en CV. Ny melding krever en beslutning | avvist |
| B4, E6, E7 | TXT med binært innhold eller UTF-16 gir uleselig tekst | low | Riktig. Brukeren ser teksten i 2.2 og kan laste opp på nytt. UTF-16 er ikke med i AD-13 | avvist, nevnt for gruppa |
| B5, E4 | En linje over hele bredden under kolonnene gjør at kolonnene ikke finnes | low | Riktig, siden leses da som før. Sentrerte sidetall når ikke stripen i C. Retting krever mer logikk | avvist |
| B7, E9 | Ingen grense for antall sider | low | Appen kjøres lokalt av én bruker, og fila er høyst 5 MB | avvist |
| B9 | Utdaterte docstringer i `ki/eksempelpar.py` | low | Riktig, men spec-en sier at fila ikke endres, og #84 skriver den om | avvist |
| B10 | Testen går ikke gjennom den late importen i `_les_cv` | false | `finn_par` kaller `_par_hasher` → `_referansetekst` → `_les_cv`, som importerer `les_cv` | avvist |
| B11 | KI-logg og sprintstatus mangler | false | Lages i steg 5, før pull requesten | avvist |
| B13 | Ingen test av 5 MB PDF, «.txt» uten navn eller mellomrom etter endelsen | low | Koden gir `FeilFiltype` for de to siste. Sjeldent | avvist |
| E3 | `crop` uten `strict` kan ta med tegn i begge deler | low | Bare når linjer overlapper i høyden. Ikke sett i testdataene | avvist |
| E8 | TXT med BOM og `%PDF-` slipper gjennom | low | Konstruert tilfelle | avvist |
| E10 | Arkitekturtesten ser ikke relative importer | low | Ingen relative importer i koden, og mønsteret er fra før | avvist |
| V-b | `finn_par`-testen bruker samme `les_cv` som referansen | false | Testen skal bare vise at koblingen virker (#75). Teksten testes i `test_pdf_innlesing.py` | avvist |

## Design Notes

Kolonnestripen (prøvd på A, C og D 2026-12-07 med en prototype): Del hver side i linjer etter `top` fra `extract_words()`. Gå nedenfra og opp, og hold snittet av de ledige x-intervallene mellom 15 % og 85 % av sidebredden. Stopp når ingen stripe er minst 12 pt bred. Linjene fra der og ned er kolonnene, og det over er toppen. Godta stripen bare når det er minst 5 linjer, og venstre side har minst to linjer med tre eller flere ord som har bokstaver og ingen sifre. Årstall, tankestreker og kulepunkt teller altså ikke. Uten den siste regelen blir en CV med datokolonne delt feil, både med «2024–2027» (A uten FERDIGHETER) og med «2024 – 2027», der tankestreken og årstallene ellers blir tre ord (gjennomgang 1). Resultat: C har stripen ved x ≈ 204–244 med fire lange linjer til venstre, og A og D får ingen. A uten FERDIGHETER har null lange linjer, både med og uten mellomrom rundt tankestreken. Ordene kommer i samme rekkefølge som i `cv_kilde.txt` for alle tre (170, 133 og 170 ord).

## Verification

**Commands:**
- `cd app && python -m pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»
