# Skjermbilder av appen til refleksjonsrapporten

| | |
|---|---|
| **Dato** | 2026-12-14 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `docs/skjermbilder-refleksjon` |

## Mål

Legge skjermbildene av appen inn i repoet, så refleksjonsrapporten kan vise til dem i vedlegget.

## Viktigste prompts

Ole tok 13 skjermbilder av appen i testmodus og skrev: «ok her er skjermbildene fra nettsiden. Legg de inn i repoet slik du anbefalte».

## Hva KI gjorde

- Så gjennom de 13 skjermbildene. De viser hele flyten med eksempel A i testmodus: logg inn, registrering, personvernsiden, steg 1–4 og Min konto. Det står bare oppdiktede data i dem: CV-en og annonsen til eksempel A og en oppdiktet e-post på `eksempel.no`.
- La dem i `docs/refleksjon/bilder/` med navn i rekkefølgen i flyten, fra `01-logg-inn.png` til `13-min-konto-slett.png`. Bildene er ikke endret.
- Oppdaterte mappeoversikten i README.

## Våre vurderinger og korrigeringer

KI la inn de 13 skjermbildene jeg tok inn i docs/refleksjon/bilder/, ga dem navn i rekkefølge (01–13) og laget PR-en. KI tok ikke bildene, det gjorde jeg. Jeg valgte disse bildene fordi de viser hele flyten i testmodus, fra innlogging og registrering via CV, annonse og analyse til søknadsbrev, nedlasting og Min konto med personvern og sletting.
Jeg sjekket at appen kjørte i testmodus (ingen API-nøkkel), at eksempel-CV-en er oppdiktet, og at kontoen bruker en oppdiktet e-post.
Bildene er i repoet fordi de da vises i rapporten via GitHub-lenker og lagres i taggen 15. desember.

## Resultat

- 13 skjermbilder i `docs/refleksjon/bilder/`.
