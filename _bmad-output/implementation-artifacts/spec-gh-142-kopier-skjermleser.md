---
title: 'Issue #142: skjermleseren i «Kopier teksten»'
type: 'bugfix'
created: '2026-12-09'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '5252d3aab42ceef35e5402224cc3c677972c8dba'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-7-1-kopiere-teksten.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Henrik prøvde «Kopier teksten» i steg 4 med VoiceOver i Chrome på macOS 9. desember (issue #142). Det ga to feil:
- VoiceOver leste «Kopiert!» ved første trykk, men ikke ved andre trykk rett etter.
- Når utklippstavlen er nektet, flytter `markerTeksten()` fokus til tekstfeltet, og VoiceOver leste hele brevet i stedet for «Teksten er markert. Kopier den med Ctrl+C (Cmd+C på Mac).».

Kravet i UX-DR22 og raden «Skjermleser» i testplanen er derfor ikke oppfylt.

**Approach:** Rettes bare i `static/js/kopier.js`:
- Teksten i statusområdet blir litt ulik hver gang, så skjermleseren oppfatter den som ny.
- Meldingen om Ctrl+C skrives etter at fokus er flyttet, slik at skjermleseren leser den, selv om den leser feltet først.

Synlig tekst, knapp og oppførsel uten skjermleser er som før.

**Beslutninger (Henrik, 2026-12-09):**
- **Meldingen om Ctrl+C avbryter:** Statusområdet settes til `aria-live="assertive"` rett før meldingen om Ctrl+C skrives, og tilbake til `polite` før «Kopiert!» skrives. Skjermleseren avbryter opplesningen av brevet og leser meldingen. Malen har fortsatt `aria-live="polite"` fra start.
- **Testplanen endres ikke i denne PR-en:** Raden «Skjermleser» er endret i PR #143. Den nye VoiceOver-prøven føres i PR-beskrivelsen og KI-loggen, og raden oppdateres når #143 er flettet.

## Boundaries & Constraints

**Always:**
- Tekstene kommer fortsatt fra `kjerne/meldinger.py` gjennom `data-`-attributtene (AD-20). Skriptet har ingen egen synlig tekst.
- Vanlig JavaScript uten byggesteg og CDN (AD-15). Det som synes, er det samme som før: «Kopiert!» i 3 sekunder, meldingen om Ctrl+C til neste trykk, og teksten markert i feltet.
- En eldre melding skriver aldri over en nyere (`skrivTidtaker` og `tidtaker` stoppes som før).

**Never:**
- Ingen endring i `meldinger.py`, i kopieringen eller i hva som markeres.
- Ingen nye avhengigheter eller testløper for JavaScript.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Første trykk | Utklippstavlen virker | «Kopiert!» synes i 3 sekunder, og skjermleseren leser det | N/A |
| Andre trykk rett etter | Trykk to ganger innen 3 sekunder | Skjermleseren leser «Kopiert!» begge gangene | N/A |
| Nektet | `writeText` avvises | Teksten er markert, fokus står i feltet, og skjermleseren leser meldingen om Ctrl+C | N/A |
| Nektet, så lykkes | Nektet, deretter tilgang og nytt trykk | «Kopiert!» erstatter meldingen om Ctrl+C og leses | N/A |

</frozen-after-approval>

## Code Map

- `app/static/js/kopier.js` -- hele rettingen:
  - `skriv(tekst)` tømmer området og skriver teksten etter 50 ms. Her legges et vekslende ` ` til på slutten, slik at teksten er ulik ved hvert trykk. ` ` brukes også i `tegnteller.js`.
  - `markerTeksten()` flytter fokus og kaller `skriv`. Her settes `aria-live="assertive"` før meldingen skrives.
  - `kopiert()` setter tidtakeren på 3 sekunder.
- `app/templates/analyse/brev.html:80` -- `<p class="kopier-status" id="kopier-status" aria-live="polite">`. Endres ikke. Testen `test_brev.py:396` sjekker denne linjen.
- `app/analyse/tests/test_brev.py:419-465` -- tester som leser skriptet som tekst (`test_kopier_js_har_ingen_egen_tekst_og_ingen_cdn`, `test_kopieringsknappen_sender_ikke_skjemaet`). Mønsteret brukes til nye tester.
- `app/kjerne/meldinger.py:84-86` -- `KOPIER_KNAPP`, `KOPIERT`, `KOPIER_MARKERT`. Endres ikke.

## Tasks & Acceptance

**Execution:**
- [ ] `app/static/js/kopier.js` -- et vekslende ` ` i `skriv`, og `aria-live="assertive"` for meldingen om Ctrl+C, med `polite` tilbake for «Kopiert!». Kommentaren øverst oppdateres -- issue #142, UX-DR22.
- [ ] `app/analyse/tests/test_brev.py` -- tester som leser skriptet som tekst: det vekslende ` `, at `"assertive"` settes for meldingen om Ctrl+C, og at `"polite"` settes tilbake -- vakt mot at rettingen fjernes uten at noen merker det.
- [ ] `docs/ki-logg/` og `docs/ki-logg/README.md` -- innlegg for økten -- CLAUDE.md.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given steg 4 med VoiceOver i Chrome på macOS, when Henrik prøver raden «Skjermleser» på nytt, then leses «Kopiert!» ved to trykk rett etter hverandre, og meldingen om Ctrl+C leses ved nektet tilgang. Resultatet føres i PR-beskrivelsen og KI-loggen.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

- **Hvorfor ` `:** VoiceOver ser ut til å hoppe over en melding som er lik den forrige, selv om området ble tømt i mellomtiden. Et hardt mellomrom på slutten synes ikke, men gjør teksten ulik. Det veksler mellom med og uten, så teksten aldri vokser.
- **Hvorfor bare skriptet:** Malen og CSS-en fungerer. Feilen ligger i hvordan og når teksten skrives inn i området.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alt består.

**Manual checks (if no CLI):**
- Raden «Skjermleser» og «Nektet utklippstavle» for story 7.1, med VoiceOver i Chrome. Utklippstavlen nektes fra konsollen, slik PR #143 beskriver.
