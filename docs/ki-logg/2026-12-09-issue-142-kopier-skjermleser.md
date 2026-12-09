# Issue #142: skjermleseren i «Kopier teksten»

| | |
|---|---|
| **Dato** | 2026-12-09 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5), BMAD-skillen `bmad-build` med underagent |
| **Commits / PR** | `ea2fda5` (spec) og commiten med rettingen og dette innlegget, på branchen `fix/142-kopier-skjermleser` |

## Mål

Rette de to feilene Henrik fant med VoiceOver i Chrome på macOS i steg 4 (issue #142, UX-DR22):

- «Kopiert!» ble lest ved første trykk, men ikke ved andre trykk rett etter.
- Ved nektet utklippstavle leste VoiceOver hele brevet i stedet for meldingen om Ctrl+C.

## Viktigste prompts

1. Issue #142, med Henriks beskrivelse av prøven med VoiceOver.
2. Henriks to beslutninger i [spec-en](../../_bmad-output/implementation-artifacts/spec-gh-142-kopier-skjermleser.md): meldingen om Ctrl+C skal avbryte (`aria-live="assertive"`), og testplanen endres ikke i denne PR-en.

## Hva KI gjorde

- **Spec:** Claude skrev spec-en ut fra issuen og forslagene i den.
- **Hvem gjorde hva:** En underagent i Claude Code skrev koden og testene og kjørte sjekken i Node, ut fra spec-en.
- **Retting i `app/static/js/kopier.js`:**
  - `skriv` legger et hardt mellomrom (`\u00a0`) på slutten av teksten annenhver gang. Det synes ikke, men teksten blir ulik den forrige, så skjermleseren oppfatter den som ny. Flagget byttes først når teksten faktisk skrives, så en skriving som stoppes av et nytt trykk innen 50 ms, ikke gjør to tekster like. Dette ble rettet etter en gjennomgang av den første versjonen.
  - `skriv` setter `aria-live` før teksten endres. `markerTeksten()` skriver meldingen om Ctrl+C med `assertive` etter at fokus er flyttet til feltet. `kopiert()` skriver «Kopiert!» med `polite`.
  - Kommentaren øverst i skriptet forklarer rettingen.
- **Tester i `app/analyse/tests/test_brev.py`:** to tester leser skriptet som tekst og sjekker det harde mellomrommet, at meldingen om Ctrl+C skrives med `assertive` etter `felt.focus()`, og at «Kopiert!» skrives med `polite`. De vakter mot at rettingen fjernes uten at noen merker det.
- **Sjekk uten nettleser:** Underagenten kjørte skriptet i Node med en enkel etterligning av DOM-en, og så at teksten veksler mellom med og uten hardt mellomrom, og at `aria-live` er `polite` for «Kopiert!» og `assertive` for meldingen om Ctrl+C. Det sier ingenting om hva VoiceOver faktisk leser.

## Prøven med VoiceOver

Henrik prøvde rettingen med VoiceOver i Chrome på macOS 9. desember, mens Claude endret koden mellom prøvene:

1. **To trykk rett etter hverandre:** VoiceOver leste «Kopiert!» begge gangene. Det harde mellomrommet virker.
2. **Nektet utklippstavle, 50 ms:** VoiceOver leste hele brevet og ikke meldingen om Ctrl+C, som før rettingen.
3. **Et sekunds pause:** VoiceOver leste meldingen først etter at hele brevet var lest. `assertive` avbryter altså ikke.
4. **Eget område med `role="alert"`:** Claude foreslo det, og Henrik valgte å prøve. Det avbrøt heller ikke brevet, og forsøket ble fjernet igjen.

Henrik la også merke til at meldingen ble lest når han holdt inne knappen. Etter at siden var lastet på nytt med et sekunds pause, skjedde ingenting når han holdt inne.

## Våre vurderinger og korrigeringer

- **Henrik bestemte først** at meldingen om Ctrl+C skulle avbryte opplesningen (`assertive`), og at raden «Skjermleser» i testplanen oppdateres etter at PR #143 er flettet.
- **Etter prøven godtok Henrik** at meldingen leses etter brevet, fordi verken `assertive` eller `role="alert"` avbrøt VoiceOver. Meldingen skrives nå et sekund etter at fokus er flyttet (`VENT_ETTER_FOKUS_MS`). `assertive` er beholdt for skjermlesere som avbryter.
- Disse valgene er Claudes, og gruppa bør se på dem:
  - Det harde mellomrommet veksler mellom med og uten, så teksten aldri vokser.
  - `aria-live` settes i `skriv`, ikke i hver funksjon for seg.
  - Malen har fortsatt `aria-live="polite"` fra start.
  - Pausen er ett sekund. Den er ikke prøvd med andre verdier.

## Resultat

- `kopier.js` er rettet, og to nye tester er lagt til. `pytest` fra `app/`: 1178 passed, 2 xfailed.
- «Kopiert!» leses nå ved andre trykk. Meldingen om Ctrl+C leses, men i VoiceOver først etter brevet.
- Gjenstår:
  - Raden «Skjermleser» i `docs/testplan.md` oppdateres med resultatet når PR #143 er flettet.
  - NVDA og Firefox er ikke prøvd (issue #112).
