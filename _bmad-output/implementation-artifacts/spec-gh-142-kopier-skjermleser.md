---
title: 'Issue #142: skjermleseren i «Kopier teksten»'
type: 'bugfix'
created: '2026-12-09'
status: 'done'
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
- **Endret av Henrik etter prøven med VoiceOver (2026-12-09):** Med 50 ms leste VoiceOver bare brevet. Med et sekunds pause leste VoiceOver meldingen først når brevet var lest ferdig, så `assertive` avbryter ikke. Et eget område med `role="alert"` avbrøt heller ikke. Henrik godtok at meldingen leses etter brevet: den skrives med `assertive` et sekund etter at fokus er flyttet, og det egne området er ikke med.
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
| Nektet | `writeText` avvises | Teksten er markert, fokus står i feltet, og skjermleseren leser meldingen om Ctrl+C (i VoiceOver etter brevet) | N/A |
| Nektet, så lykkes | Nektet, deretter tilgang og nytt trykk | «Kopiert!» erstatter meldingen om Ctrl+C og leses | N/A |

</frozen-after-approval>

## Code Map

- `app/static/js/kopier.js` -- hele rettingen:
  - `skriv(tekst)` tømmer området og skriver teksten etter 50 ms. Her legges et vekslende `\u00a0` til på slutten, slik at teksten er ulik ved hvert trykk. `\u00a0` brukes også i `tegnteller.js`.
  - `markerTeksten()` flytter fokus og kaller `skriv`. Her settes `aria-live="assertive"` før meldingen skrives.
  - `kopiert()` setter tidtakeren på 3 sekunder.
- `app/templates/analyse/brev.html:80` -- `<p class="kopier-status" id="kopier-status" aria-live="polite">`. Endres ikke. Testen `test_brev.py:396` sjekker denne linjen.
- `app/analyse/tests/test_brev.py:419-465` -- tester som leser skriptet som tekst (`test_kopier_js_har_ingen_egen_tekst_og_ingen_cdn`, `test_kopieringsknappen_sender_ikke_skjemaet`). Mønsteret brukes til nye tester.
- `app/kjerne/meldinger.py:84-86` -- `KOPIER_KNAPP`, `KOPIERT`, `KOPIER_MARKERT`. Endres ikke.

## Tasks & Acceptance

**Execution:**
- [x] `app/static/js/kopier.js` -- et vekslende `\u00a0` i `skriv`, og `aria-live="assertive"` for meldingen om Ctrl+C, med `polite` tilbake for «Kopiert!». Kommentaren øverst oppdateres -- issue #142, UX-DR22.
- [x] `app/analyse/tests/test_brev.py` -- tester som leser skriptet som tekst: det vekslende `\u00a0`, at `"assertive"` settes for meldingen om Ctrl+C, og at `"polite"` settes tilbake -- vakt mot at rettingen fjernes uten at noen merker det.
- [x] `docs/ki-logg/` og `docs/ki-logg/README.md` -- innlegg for økten -- CLAUDE.md.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given steg 4 med VoiceOver i Chrome på macOS, when Henrik prøver raden «Skjermleser» på nytt, then leses «Kopiert!» ved to trykk rett etter hverandre, og meldingen om Ctrl+C leses ved nektet tilgang. Resultatet føres i PR-beskrivelsen og KI-loggen.

## Implementation Notes

- Underagenten skrev koden fra spec-en. `skriv(tekst, aria)` setter `aria-live` og veksler `hardtMellomrom` ved hvert kall. `kopiert()` sender `"polite"`, og `markerTeksten()` sender `"assertive"` etter `felt.focus()`.
- Testene leser `kopier.js` som tekst. Hjelperen `funksjon()` finner en funksjon ut fra innrykket, så de kan feile hvis fila formateres om.
- Radene i matrisen kan ikke testes automatisk, fordi det ikke finnes noen testløper for JavaScript (Never). Testene vakter mot at rettingen fjernes, og selve opplesningen prøves for hånd med VoiceOver (Acceptance Criteria). Underagenten kjørte skriptet i Node med en enkel etterligning av DOM-en og så at teksten veksler og at `aria-live` settes riktig.
- `tegnteller.js`, som Code Map viser til for `\u00a0`, finnes bare på branchen til #144. Det påvirker ikke rettingen.
- Claude rettet et bokstavelig hardt mellomrom i KI-logginnlegget og i spec-en til teksten `\u00a0`.

## Spec Change Log

- **2026-12-09, prøven med VoiceOver:** Henrik prøvde rettingen i Chrome. «Kopiert!» ved to trykk virket. Meldingen om Ctrl+C ble ikke lest med 50 ms (B2 bekreftet). Claude prøvde så et sekunds pause, der meldingen kom etter brevet (B1/E3 bekreftet: `assertive` avbryter ikke). Deretter prøvde Claude et eget område med `role="alert"`, som heller ikke avbrøt. Henrik endret beslutningen i den låste delen til å godta at meldingen kommer etter brevet. Endringen: `VENT_ETTER_FOKUS_MS = 1000` i `kopier.js` og testen av pausen. Forsøket med `role="alert"` er fjernet. KEEP: det vekslende `\u00a0`, at flagget byttes når teksten skrives, og at `aria-live` settes før området tømmes.
- **2026-12-10, ny prøve på `main`:** Henrik prøvde med VoiceOver i Chrome på `main` med et brev laget i appen (5 avsnitt). Prøven 2026-12-09 brukte et kort testbrev laget i Django-skallet. «Kopiert!» ved to trykk virket. Ved nektet tilgang leste VoiceOver bare første avsnitt og aldri meldingen om Cmd+C, selv om den sto under knappen. Henrik godtok det som et kjent avvik. Raden i matrisen over («i VoiceOver etter brevet») gjelder derfor bare korte brev. Koden er ikke endret, bare kommentaren i `kopier.js`.

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V).

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| B1/E3 Skjermlesere leser kanskje `aria-live` bare én gang, så `assertive` kan bli ignorert | maybe-false | Avgjøres av prøven med VoiceOver. Virker det ikke, er alternativet et eget område med `assertive` fra start. Det endrer beslutningen i den låste delen, så Henrik må velge. | defer (medium, ikke bekreftet) |
| B2 50 ms er kanskje for kort mot opplesningen av feltet | maybe-false | Avgjøres av den samme prøven med VoiceOver | defer (medium, ikke bekreftet) |
| E2 Skjermleseren fjerner kanskje ` ` på slutten når den sammenligner | maybe-false | Avgjøres av prøven med VoiceOver (to trykk rett etter hverandre) | defer (medium, ikke bekreftet) |
| E1 To kall innen 50 ms snur `hardtMellomrom` to ganger, så teksten som skrives, kan bli lik den forrige | low | Stemmer: flagget snus i `skriv`, selv når skrivingen stoppes av neste kall. Det er en direkte retting å snu det når teksten faktisk skrives. | patch |
| B4/E4 `funksjon()` gir `AttributeError` når den ikke finner noe, og docstringen beskriver ikke regexen riktig | low | Stemmer. `assert` med en lesbar melding, og en docstring som sier at slutten finnes ut fra innrykket. | patch |
| B3 Lesingen av fila og regexen står to ganger i `test_brev.py` | low | Stemmer. Testen som finnes, bruker den nye hjelperen. | patch |
| B5/V `skriv`-testen sjekker ikke rekkefølgen, og fanger ikke at `hardtMellomrom` flyttes inn i `skriv` | low | Stemmer. Begge regresjonene V viser, gir grønne tester. Billige kontroller med `index()` og at deklarasjonen står utenfor `skriv`, tettes nå. At testene bare leser kildekoden, utsettes som V foreslår. | patch, resten defer |
| B7 KI-loggen sier at Claude kjørte skriptet i Node, ikke at en underagent skrev koden | low | Stemmer delvis, og bør være presist (CLAUDE.md) | patch |
| B8 KI-loggen mangler hash og antall tester | low | Antall tester legges til nå, og hashene i commit-steget | patch |
| B10 Uklart om PR-en lukker #142 før VoiceOver-prøven | low | Ordnes i PR-beskrivelsen: PR-en viser til #142 uten «Closes» før prøven er ok | ordnes i PR-en |
| B6 Code Map viser til `tegnteller.js` og linjenumre som er endret | low | Rettingen er å endre spec-en | avvist |
| B11 Verification viser til konsollmetoden i PR #143 | low | Rettingen er å endre spec-en | avvist |
| E5 Approach gir inntrykk av at det å skrive etter fokus er nytt | low | Stemmer for spec-teksten (baseline skrev også etter `felt.focus()`), men kommentaren i koden er riktig, og rettingen er å endre spec-en | avvist |
| B9 Den mislykkede prøven 9. desember står ikke noe varig sted | false | Den står i issue #142, i sesjonsloggen og i testplanen i PR #143 | avvist |
| B12 Ingen eier eller tid for NVDA og Firefox | false | Følges opp i issue #112 | avvist |
| V (annet) Raden i testplanen trenger bare resultatet, ikke ny tekst | false | Ingen skade: spec-en sier at raden oppdateres med resultatet | avvist |

## Design Notes

- **Hvorfor `\u00a0`:** VoiceOver ser ut til å hoppe over en melding som er lik den forrige, selv om området ble tømt i mellomtiden. Et hardt mellomrom på slutten synes ikke, men gjør teksten ulik. Det veksler mellom med og uten, så teksten aldri vokser.
- **Hvorfor bare skriptet:** Malen og CSS-en fungerer. Feilen ligger i hvordan og når teksten skrives inn i området.

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alt består.

**Manual checks (if no CLI):**
- Raden «Skjermleser» og «Nektet utklippstavle» for story 7.1, med VoiceOver i Chrome. Utklippstavlen nektes fra konsollen, slik PR #143 beskriver.
