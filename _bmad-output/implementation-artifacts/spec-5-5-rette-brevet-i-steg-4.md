---
title: 'Story 5.5: Rette brevet i steg 4'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '243c51839ae3d8b6f78fe40c2a1ebe8ffb1ff7a1'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Steg 4 (story 5.3) viser brevet som avsnitt og punkter som ikke kan endres, så brukeren kan ikke rette brevet før det kopieres eller lastes ned (FR-6, FR-7, UX-DR21).

**Approach:** Brevet vises i en `<textarea>` med fast `name="brevtekst"` (og `id="brevtekst"`), `lang` fra `Analyse.sprak`, `letter`-typografi (16 px, linjeavstand 1,65), `rows="16"` og `maxlength` lik `kjerne.grenser.BREV_MAKS` (AD-15). Den synlige etiketten er «Søknadsbrevet» ved fullt utkast og «Brevforslagene» ved kun forslag, som `<label>` inne i kortets `h2`. Over feltet står «Endringene dine lagres ikke. Kopier eller last ned når du er ferdig.».

- Teksten lages av en ny tjeneste, `analyse.tjenester.brevtekst(brev)`:
  - **Fullt utkast:** avsnittene skilles med én tom linje. Tomme linjer inne i et avsnitt blir til ett linjeskift, så eksporten i Epic 7 kan dele på tomme linjer.
  - **Kun forslag:** ett punkt per linje med «– » foran. Linjeskift inne i et punkt blir mellomrom.
  - Tomme avsnitt og punkter er allerede fjernet av `hent_brev`.
- Det finnes ingen `POST` og ingen lagring. Den redigerte teksten havner aldri i `Brev`, økten eller loggene (AD-10, AD-22).
- Testene fra 5.3 som sjekker avsnitt og punkter, skrives om til å sjekke innholdet i tekstfeltet. Reglene for avsnitt, punkter og linjeskift testes i `test_tjenester.py`.
- CSS-reglene for `<p>`, `<ul>` og `<li>` i `.brev` erstattes med stil for tekstfeltet.

</frozen-after-approval>

## Implementation Notes

- **Valg Claude tok** (brukeren ville ikke merke forskjell, så de ble ikke lagt fram):
  - `name` og `id` er `brevtekst`. Ingen plandokumenter bestemmer navnet, og Epic 7 bygger på det.
  - Etiketten er `<label>` inne i kortets `h2`, så siden både har en overskrift og en synlig etikett uten å gjenta teksten. Tekstene «Søknadsbrevet» og «Brevforslagene» er fra storyen, ikke fra mockupen («Søknadsbrev»).
  - 16 px fra `DESIGN.md`, ikke 15 px fra mockupen, fordi skjemafelt aldri skal være under 16 px.
  - `maxlength` følger AD-15 (grenser også i HTML). En tekst fra `Brev` som er lengre, vises likevel i sin helhet, men kan ikke bli lengre.
  - Malen har et linjeskift rett etter `<textarea>`. Nettleseren tar bort det første linjeskiftet, så et linjeskift først i brevet ville ellers forsvinne.
  - Hjelpeteksten står i malen og ikke i `kjerne/meldinger.py`, fordi den ikke er en feilmelding (AD-20 gjelder feiltekster). Den er koblet til feltet med `aria-describedby`.
- **Filer:**
  - `analyse/tjenester.py`: `brevtekst()`, `PUNKTTEGN`
  - `analyse/views.py`: `brevtekst` og `brev_maks` i konteksten. `brev` er fjernet derfra, fordi malen ikke lenger bruker den.
  - `templates/analyse/brev.html`
  - `static/css/komponenter.css`: reglene for `.brev p/ul/li` er erstattet med `textarea.felt.brev`
  - `analyse/tests/test_brev.py`: testene for avsnitt og punkter er skrevet om til å sjekke tekstfeltet, og det er lagt til tester for etikett, attributter, hjelpetekst, at siden ikke har noe skjema, linjeskift først og `</textarea>` i teksten
  - `analyse/tests/test_tjenester.py`: regelen for `brevtekst`

## Review Triage Log

Ett lag (Blind Hunter, kortveien i BMAD). 12 funn: 8 rettet, 1 utsatt og 3 avvist.

| # | Funn | Vurdering | Begrunnelse | Rute |
|---|------|-----------|-------------|------|
| 1 | `resize: vertical` og `min-height: 8rem` lar feltet bli lavere enn 16 linjer | medium | Akseptansekriteriet sier «minst 16 linjer». `rows` gir bare starthøyden. | patch: `min-height` på 26,4em pluss polstring |
| 2 | `.kort .hjelpetekst` gjelder alle hjelpetekster i kort | low | Skjemaer i kort (5.6) får feil marg. Rettingen er direkte. | patch: egen klasse `.brev-hjelp` |
| 3 | Navnet `brevtekst` står ikke i konteksten, og gruppa har ikke bekreftet det | false (som kodefeil) | Det er et valg som er notert i spec-en. Det legges fram for gruppa i PR-en under «Hva bør sjekkes». | avvist |
| 4 | `\r\n` ved innsending, `maxlength` og deling i Epic 7 | medium, Epic 7 | Gjelder eksporten, ikke denne endringen | defer |
| 5 | Ingen test viser at teksten kan deles tilbake | low | Rettingen er bare en test, og den låser regelen før Epic 7 | patch |
| 6 | Punkter som starter med «– », får to punkttegn | maybe-false, low | Det er ikke vist at KI gir punkttegn, siden 5.1 ikke er flettet. Ville bare vært `low`. | avvist |
| 7 | Testnavnet `test_linjeskift_forst_i_teksten_beholdes` sier noe annet enn testen sjekker | low | Rettingen er direkte | patch: nytt navn |
| 8 | Malkommentaren snur årsak og virkning | low | Rettingen er direkte | patch |
| 9 | `"<form" not in html` knekker når 5.6 og 5.7 legger til skjemaer | low | Testen ville feile uten at noe er galt | patch: tekstfeltet ligger ikke i noe skjema og har ikke `form=` |
| 10 | Firefox fyller inn den redigerte teksten igjen ved oppdatering | medium | Brukeren ser endringene etter oppdatering, men teksten sier at de ikke lagres | patch: `autocomplete="off"` og test |
| 11 | Ingen test sender redigert tekst med `POST` | low | Rettingen er direkte | patch: `POST` med `brevtekst` gir 405, og `Brev` og økten er uendret |
| 12 | KI-logg og verifisering mangler | false | KI-loggen skrives i PR-steget. Kortveien har ingen del for verifisering. | avvist |
