---
title: 'Story 7.1: Kopiere teksten'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '56e3b80444d28b579a414876dd922c9fa59fb070'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan bare kopiere brevet i steg 4 ved å markere teksten selv. Det er tungvint, særlig på mobil (FR-22, UX-DR22).

**Approach:** Et nytt skript, `static/js/kopier.js` (vanlig JavaScript, uten byggesteg og CDN, AD-15), legger inn knappen «Kopier teksten» under hvert tekstfelt med `data-kopier`.

- **Kopiering:** knappen kopierer `textarea.value`, altså teksten med endringene, med `navigator.clipboard.writeText`.
- **Når kopieringen lykkes:** «Kopiert!» står i 3 sekunder i et synlig `aria-live="polite"`-område under knappen. Området finnes i HTML-en fra start.
- **Når nettleseren nekter, eller API-et mangler:** teksten i feltet markeres, og området viser «Teksten er markert. Kopier den med Ctrl+C (Cmd+C på Mac).» til neste trykk.
- **Tekstene** står i `kjerne/meldinger.py` (`KOPIER_KNAPP`, `KOPIERT`, `KOPIER_MARKERT`). Viewet sender dem til malen, og malen gir dem til skriptet som `data-`-attributter på tekstfeltet. `data-kopier` er id-en til statusområdet.
- **Skriptet** lastes med `defer` gjennom en ny blokk, `{% block skript %}`, i `base.html`, og bare i steg 4.
- **Uten JavaScript** finnes ingen knapp, og teksten kan markeres som vanlig.

**Beslutning (Henrik 2026-12-08):** «Kopier teksten» er hovedknappen i steg 4 (`knapp knapp--hoved`), som i mockupen. Nedlasting (7.2 og 7.3) og «Lag nytt brev» (5.6) blir sekundærknapper.

**Tester:**
- **Pytest:** steg 4 har `data-kopier` og de tre tekstene fra `meldinger.py`, statusområdet med `aria-live` og `kopier.js`. Andre sider laster ikke `kopier.js`.
- **For hånd i Chrome og Firefox:** kopiering, at endringene blir med, «Kopiert!» i 3 sekunder, nektet utklippstavle og JavaScript av. Radene står i `docs/testplan.md` som «ikke kjørt» (AD-17).

</frozen-after-approval>

## Implementation Notes

- **Valg Claude tok:**
  - Et eget synlig statusområde, `#kopier-status`, og ikke det skjulte `#statusmelding` fra `base.html`. UX-en og mockupen viser «Kopiert!» under knappen.
  - Teksten for nektet utklippstavle er Claudes forslag. Planen sier bare hva den skal formidle.
  - `navigator.clipboard.writeText` uten det utdaterte `document.execCommand("copy")` som reserve. Storyen sier at teksten skal markeres når nettleseren nekter.
  - Statusen tømmes før den skrives på nytt, så skjermlesere leser «Kopiert!» også ved trykk nummer to.
  - Statusområdet har en fast minstehøyde, så siden ikke hopper.
  - Knappen fyller bredden, som i mockupen.
- **Filer:** `static/js/kopier.js` (ny), `templates/base.html` (blokken `skript`), `templates/analyse/brev.html`, `analyse/views.py`, `kjerne/meldinger.py`, `static/css/komponenter.css`, `analyse/tests/test_brev.py` og `docs/testplan.md`.

## Review Triage Log

Ett lag (Blind Hunter, kortveien i BMAD). 12 funn: 8 rettet og 4 avvist.

| # | Funn | Vurdering | Begrunnelse | Rute |
|---|------|-----------|-------------|------|
| 1 | KI-logg mangler | false | Skrives i PR-steget | avvist |
| 2 | Raden for nektet utklippstavle i testplanen kan ikke følges, fordi `127.0.0.1` er sikker og ikke kan nås fra en annen maskin | low | Påstanden stemmer | patch: blokker utklippstavlen i nettstedsinnstillingene i Chrome. Oppsettet nevner `127.0.0.1` |
| 3 | Mobil: `select()` på iOS, tastaturet og Ctrl+C-teksten, og ingen mobilrad | low | `setSelectionRange` er en direkte retting. Teksten om Ctrl+C er bestemt i storyen. | patch: `setSelectionRange` og en rad for enhetsmodus |
| 4 | Statusområdet har høyde til én linje, mens meldingen om Ctrl+C brytes over flere linjer på 320 px | low | Gjelder bare reserveveien, og rettingen ville gitt tom plass under knappen hele tiden | avvist |
| 5 | `"<button" not in html` knekker når 5.6, 5.7 og 7.2 legger til knapper | low | Testen ville feilet uten at noe er galt | patch: sjekker `kopier-rad` og knappeteksten |
| 6 | Testen sammenligner meldingene uten escaping | low | Rettingen er direkte | patch: `htmlmodul.escape` |
| 7 | Testplanen sjekker ikke avsnittene, punktene eller innliming i Windows | low | Påstanden stemmer | patch: lagt til i raden for Chrome |
| 8 | Oppsettet viser til PR #111 for oppskriften | low | Sensor må kunne følge repoet | patch: oppskriften står i testplanen |
| 9 | EXPERIENCE.md sier at området «finnes fra før», og teksten om Ctrl+C står ikke i UX-en | false | `#kopier-status` finnes i HTML-en fra start, slik UX-en krever. Teksten om Ctrl+C kommer fra akseptansekriteriet i storyen. Valgene legges fram i PR-en. | avvist |
| 10 | Fokus til feltet ved nektet tilgang kan overdøve meldingen | low | Storyen krever at teksten markeres, og det krever fokus | patch: raden for skjermleser sjekker også nektet tilgang |
| 11 | Skriveforsinkelsen på 50 ms stoppes ikke, så en eldre melding kan skrive over en nyere | low | Påstanden stemmer, og rettingen er direkte | patch: `skrivTidtaker` stoppes |
| 12 | Bare Min konto sjekkes for at `kopier.js` ikke lastes | false | Det finnes ingen andre stegsider ennå. Blokken `skript` er tom som standard. | avvist |
