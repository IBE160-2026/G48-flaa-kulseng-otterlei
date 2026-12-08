# Personverntekst etter Epic 1 og 2 (#103)

| | |
|---|---|
| **Dato** | 2026-12-09 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Commitene på branchen `fix/personverntekst` |

## Mål

Sjekke personverntekst og testplanen nå som sletting av konto (1.4), opplasting av CV (2.2) og sletting av dokumenter (2.5) er flettet (issue #103).

## Viktigste prompts

- «er personvernteksten noe eg kan sjekke eller trengs det av ole og henrik»
- «lukkes #103 når 2.5 flettes?»
- «ja bruk forslaget ditt og lag PR for #103»

## Hva KI gjorde

- Sammenlignet hver påstand i `app/templates/kontoer/personvern.html` med appen i `main`. En ny CV erstatter den gamle (2.2), navn og kontaktinformasjon kan fjernes når CV-teksten rettes (2.3), og passordet lagres som hash. Annonsen og analysen kommer i Epic 3 og 4, men teksten beskriver den ferdige appen.
- Fant én feil: siste avsnitt sa at både «Slett mine dokumenter» og «Slett konto» sletter alt appen har lagret. «Slett mine dokumenter» (2.5) beholder kontoen med e-post og passord.
- Foreslo et nytt avsnitt, rettet testen av personvernsiden, erstattet merknaden i malen om å sjekke teksten på nytt, og rettet oppsettet for story 1.1 i testplanen, som sa at sletting av konto «kommer i story 1.4».
- Testene for `kontoer`: 87 bestått.

## Våre vurderinger og korrigeringer

- Haakon valgte å la én i gruppa sjekke teksten, og ba om at Claudes forslag til siste avsnitt brukes.
- Claude skrev først i malen at Haakon hadde sjekket teksten mot appen. Det hadde ikke Haakon sagt, så kommentaren ble rettet til at han valgte den nye teksten.
- Overskriften «Slette alt» er beholdt, fordi hele kontoen fortsatt kan slettes, og testene og testplanen viser til den.

## Resultat

- Avsnittet om sletting sier nå hva hver av de to knappene sletter.
- **Gjenstår:** At Ole eller Henrik leser hele personverntekst i gjennomgangen av PR-en, siden resten av teksten fortsatt er Claudes utkast.
