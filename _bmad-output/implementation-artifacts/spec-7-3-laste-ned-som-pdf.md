---
title: 'Story 7.3: Laste ned som PDF'
type: 'feature'
created: '2026-12-08'
status: 'in-progress'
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

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `cd app && .venv/bin/python -m pytest -q` -- alle tester grønne
- `cd app && .venv/bin/python manage.py check` -- ingen feil

**Manual checks:**
- Last ned begge svarformene som PDF i Chrome og Firefox, åpne filene og sjekk æ, ø, å, tankestrek, anførselstegn, avsnittene og punktene.
