---
title: 'Story 7.3: Laste ned som PDF'
type: 'feature'
created: '2026-12-08'
status: 'in-review'
baseline_commit: 'bd81f848dd3273d66b3d14686b11a801031fed11'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan kopiere brevet (7.1) og laste det ned som Markdown (7.2), men får ikke en ferdig fil å lese gjennom eller skrive ut (FR-23, SM-7).

**Approach:** Ny modul `eksport/pdf.py` lager PDF-en med `fpdf2` og DejaVu Sans fra `eksport/fonter/` (AD-13). Kortet «Last ned» i steg 4 får «Last ned PDF» (`name="format" value="pdf"`) foran «Last ned Markdown», i samme skjema. Viewet `eksport:brev` fra 7.2 velger format etter knappen. Oppdelingen (`eksport.tekst.del_opp`), skjemaet og feilhåndteringen er de samme som for Markdown.

**Beslutning (Henrik 2026-12-08):** Planen beholdes samlet (omtrent 1 900 tokens). Godkjent med PDF-knappen først og metadataene (`lang` og tittel) slik de står under.

## Boundaries & Constraints

**Always:**
- **Det samme som i 7.2:** viewet, skjemaet (`EksportSkjema`), `del_opp`, `\r\n`-normaliseringen, `BREV_MAKS` og feilsiden brukes uendret. Det kommer bare en ny gren for `format="pdf"`, uten kopiert kode (AD-22).
- **PDF-en:** A4, DejaVu Sans fra `eksport/fonter/DejaVuSans.ttf`, ingen systembiblioteker (NFR-1). Ved fullt utkast blir avsnittene skilt med luft, og et linjeskift inne i et avsnitt beholdes. Ved kun forslag blir punktene en punktliste med «•» og hengende innrykk. Ingen overskrift, avsender eller dato (7.4 er kuttet).
- **Metadata:** `lang` er `Analyse.sprak`, og tittelen er «Søknadsbrev» eller «Brevforslag». Ingen navn, e-post eller ID.
- **Svaret:** `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="soknadsbrev.pdf"`, eller `brevforslag.pdf` ved kun forslag.
- **Loggeren `fpdf.output` dempes** i `eksport/pdf.py`, fordi den logger tegn som mangler i fonten, og de tegnene er brevtekst (AD-10).
- **Tegn som mangler i fonten** (for eksempel «🦊» og «中») faller bort uten krasj, og resten av teksten er med.

**Never:**
- Teksten lagres ikke i `Brev`, økten, Django-meldinger eller logger. Ingen KI-kall (NFR-4).
- Ingen avsender eller dato, og ingen andre formater (DOCX).
- `analyse` importerer ikke `eksport`.
- Ingen endring i `eksport/fonter/` og ingen nye avhengigheter (`fpdf2` og `pdfplumber` står allerede i `requirements.txt`).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Fullt utkast | `format=pdf`, `"Hei – «sitat» “quote” ’ • æøå\r\n\r\nHilsen\nÆrlig Øystein Ås"` | 200, `soknadsbrev.pdf`, starter med `%PDF-`. `pdfplumber` finner hele teksten med riktige tegn, «Hilsen» og navnet på hver sin linje | N/A |
| Kun forslag | `"– Nevn Python.\n- Nevn Git."` | `brevforslag.pdf` med «• Nevn Python.» og «• Nevn Git.», uten doble punkttegn | N/A |
| Nær grensen | `BREV_MAKS` tegn med ord og avsnitt | flere sider, og hele teksten er med | N/A |
| Tegn som mangler | tekst med «🦊» eller «中» | 200-PDF, resten av teksten er med | ingenting logges |
| Tom, for lang, bare punkttegn | som i 7.2, med `format=pdf` | 200, steg 4 med feilen fra 7.2 | feiloppsummering |
| Ukjent format | `format="docx"`, `""` eller mangler | 200, steg 4 med `FORMAT_UKJENT` | feiloppsummering |

</frozen-after-approval>

## Code Map

- `app/eksport/views.py` -- `brev` lager i dag alltid Markdown. Grenen på `skjema.cleaned_data["format"]` kommer her. `funnet` er `Brev`, og språket er `funnet.analyse.sprak`.
- `app/eksport/skjemaer.py` -- `format` får valget `("pdf", "PDF")`. Docstringen sier at 7.3 legger det til.
- `app/eksport/markdown.py` -- mønsteret: `FILNAVN` per `Svarform` og en ren funksjon som tar `deler`. Endres ikke.
- `app/eksport/tekst.py` -- `del_opp` brukes uendret.
- `app/templates/analyse/brev.html:77-82` -- kortet `#format` med `.knapperad`. PDF-knappen legges foran Markdown-knappen. Kommentaren i malen (linje 39-43) oppdateres.
- `app/testdata/lag_cv_pdf.py` -- eksempel på `FPDF`, `add_font` og fontstien. Ikke importer den.
- `app/eksport/tests/test_markdown_view.py:187` -- `"pdf"` regnes som ukjent format i dag. Bytt til `"docx"`. Hjelperne `lag_bruker`, `lag_brev`, `send`, `feiloppsummering` og fiksturene `falsk_ki` og `caplog` brukes som mønster.
- `app/eksport/tests/test_avhengigheter.py` -- dekker allerede at `eksport` ikke importerer `ki` eller `anthropic`.
- `app/analyse/tests/test_brev.py` -- sjekker knappene i steg 4. Legg til PDF-knappen.
- Prøvd med fpdf2 2.9.0: DejaVu har «😀», «✓», «–», «“», «’», «•», ««», men ikke «🦊» eller «中». Manglende tegn gir `WARNING` på `fpdf.output` med tegnene. `fpdf.fpdf` logger sideskift på `DEBUG` uten tekst. `multi_cell` deler et langt ord uten mellomrom over flere linjer.

## Tasks & Acceptance

**Execution:**
- [x] `app/eksport/pdf.py` -- `lag_pdf(deler, svarform, sprak) -> bytes` og `FILNAVN`, demping av `fpdf.output` -- AD-13, AD-10
- [x] `app/eksport/skjemaer.py` -- valget `pdf`
- [x] `app/eksport/views.py` -- grenen for PDF, med `Content-Type` og filnavn. Docstringen oppdateres.
- [x] `app/templates/analyse/brev.html` -- «Last ned PDF» foran «Last ned Markdown», og kommentaren
- [x] `app/eksport/tests/test_pdf.py` -- `lag_pdf` lest med `pdfplumber`: tegnene i matrisen, avsnitt, punkter, flere sider nær `BREV_MAKS`, manglende tegn og `lang`
- [x] `app/eksport/tests/test_pdf_view.py` -- matrisen gjennom viewet, at ingenting havner i `Brev`, økten eller loggene (`caplog` på `DEBUG`, med et tegn som mangler i fonten), og at ingen KI kalles
- [x] `app/eksport/tests/test_markdown_view.py`, `app/analyse/tests/test_brev.py` -- `"docx"` som ukjent format, og PDF-knappen i skjemaet
- [x] `docs/testplan.md`, `README.md`, `sprint-status.yaml` -- manuell PDF-nedlasting i Chrome og Firefox, og 7.3 til `review`

**Acceptance Criteria:**
- Gitt steg 4, når siden vises, så står «Last ned PDF» ved siden av «Last ned Markdown» i det samme `POST`-skjemaet, begge med `type="submit"` og `name="format"`.
- Gitt en vellykket PDF-eksport, når den er ferdig, så er `Brev` uendret, teksten finnes verken i økten eller i loggene, og ingen KI er kalt.

## Implementation Notes

Valg som ikke står i spec-en (Claude, gruppa må bekrefte):

- **Hjelperne i testene:** `test_pdf_view.py` importerer hjelperne fra `test_markdown_view.py` i stedet for å kopiere dem.
- **Layout:** marg 25 mm, skrift 11 pt, linjehøyde 5,5 mm, 4 mm luft mellom avsnitt og 6 mm innrykk for punktene.
- **Demping av logging:** `fpdf.output` står på `ERROR`. Etter gjennomgangen står også `fontTools.subset` på `WARNING`, fordi den logger glyfnavnene i brevet på `INFO`.
- **Tabulator, vertikal tabulator og sideskift** blir mellomrom i PDF-en. Ellers slås ordene sammen. Markdown beholder dem.
- **Visning i PDF-leseren:** `DisplayDocTitle` er satt, så leseren viser tittelen i stedet for filnavnet.
- **Ikke gjort:** PDF-en er ikke tagget for skjermlesere (`MarkInfo`), og ingenting hindrer at «Hilsen» og navnet havner på hver sin side.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V). Etter sammenslåing 15 funn: 6 rettet, 1 utsatt og 8 avvist.

| # | Funn | Kilde | Vurdering | Begrunnelse | Rute |
|---|------|-------|-----------|-------------|------|
| 1 | `fontTools.subset` logger glyfnavnene i brevet på `INFO` | B, E | medium | Bekreftet med en kjøring («Glyph names: ['H', 'd', 'e', …]»). Bryter AD-10 når logging står på `INFO`. | patch: demp `fontTools.subset` og test det |
| 2 | Tabulator og vertikal tabulator forsvinner uten mellomrom («Hei\tdu» blir «Heidu») | E | medium | Bekreftet med `pdfplumber`. Innlimt tekst kan ha tabulatorer. | patch: mellomrom i `pdf.py` |
| 3 | `will_page_break` i `_skriv_punkter` gjør ingenting, og kommentaren villeder | V, B | low | `cell` bryter siden selv. V prøvde 11 sider med og uten blokken, og resultatet var likt. | patch: slett |
| 4 | Tittelen vises ikke i vinduet uten `DisplayDocTitle` | B | low | Katalogen mangler `ViewerPreferences`, og testplanen forventer tittelen. Rettingen er direkte. | patch |
| 5 | Løs påstand (`or`) i testen for hengende innrykk | B | low | Rettingen er direkte | patch |
| 6 | Testplanen mangler utskrift, flere sider og tegn som mangler | B | low | Storyen lover en fil man kan skrive ut. Rettingen er direkte. | patch |
| 7 | UX-DR23 i `epics.md` viser fortsatt avsenderfeltene som ble kuttet | B | low | Fantes før denne storyen (kuttet 2026-12-02) | defer |
| 8 | Dempingen ved import er skjør | B | false | `lag_pdf` kan ikke kjøres uten at modulen er importert. `dictConfig` endrer ikke nivået på loggere som ikke er barn av en konfigurert logger, og `fpdf.output` logger ingenting på `ERROR` i 2.9.0. | avvist |
| 9 | KI-logg mangler | B | false | Skrives i PR-steget | avvist |
| 10 | Implementation Notes og Review Triage Log er tomme | B | false | Rettingen er å endre spec-en, og den fylles ut i dette steget | avvist |
| 11 | `else` i viewet gir Markdown for et nytt format | B | low | Skjemaet tillater bare `pdf` og `markdown`. Et nytt format ville blitt oppdaget i testene. | avvist |
| 12 | `TITTEL[svarform]` gir `KeyError` for en ukjent svarform, og `sprak` sjekkes ikke | B, E | false | `svarform` og `sprak` settes bare av koden med `TextChoices`. Markdown-grenen har det samme oppslaget i `FILNAVN`. Ingen vei dit er vist. | avvist |
| 13 | Et avsnitt kan deles over sideskift («Hilsen» og navnet) | B | low | Vanlig i tekstbehandlere. Rettingen krever en ny gren. | avvist |
| 14 | Testene importerer hjelpere fra en annen testmodul | B | low | Virker og unngår kopiert kode. Å flytte dem til `conftest.py` er ikke nødvendig nå. | avvist |
| 15 | Beslutningene om rekkefølgen og metadataene står ikke i `epics.md` | B | low | «Foran» er også «ved siden av», så kriteriet holder. Metadataene står i spec-en. | avvist |

## Verification

**Commands:**
- `cd app && .venv/bin/python -m pytest -q` -- alle tester grønne
- `cd app && .venv/bin/python manage.py check` -- ingen feil

**Manual checks:**
- Last ned begge svarformene som PDF i Chrome og Firefox, åpne filene og sjekk æ, ø, å, tankestrek, anførselstegn, avsnittene og punktene.
