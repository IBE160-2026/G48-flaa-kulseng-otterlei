# Manuelle sjekker for story 4.2 og 4.3

| | |
|---|---|
| **Dato** | 2026-12-14 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `test/manuelle-sjekker-4-2-og-4-3` |

## Mål

Føre inn resultatet av de fem manuelle sjekkene for story 4.2 og 4.3 som gjensto i `docs/testplan.md` (issue #76).

## Viktigste prompts

Ole skrev: «Jeg har gjort de fem sjekkene for hånd som gjenstår og alle besto #76».

## Hva KI gjorde

- Førte inn dato, Ole og «bestått» i de fem radene Ole kjørte: «Jobber …», «Prøv eksempel A», «Eksempel-CV med en annen annonse», «README-lenken» og «Skjermleser».
- Lot først de to radene Claude kjørte 9. desember («Kravlista» og «Egen CV i testmodus») stå som før. Ole sjekket dem og raden «Gap-analyse for par A i steg 3» under story 4.4 i nettleseren etterpå, og alle tre besto. De ble ført inn som bestått av Ole, med en merknad om at Claude kjørte de to første først.
- Fjernet #164 fra kommentaren for Epic 4 i sprintstatusen, fordi issuen er lukket.

## Våre vurderinger og korrigeringer

Vurdering av #205: Jeg kjørte sjekkene selv i nettleseren, i testmodus, med appen lokalt. Safari 17.6, macOs 14.6.1 (23G93).
Jeg gjennomførte også 5 sjekker for #76, pluss «Kravlista», «Egen CV i testmodus» og «Gap-analyse for par A i steg 3». Alle besto.
KI førte bare resultatene inn i testplanen etter det jeg sa. KI kjørte ingen sjekker for meg.
To av radene var kjørt av Claude før. Nå er de også sjekket av et menneske.
PR-en lukker #76.

## Resultat

- Alle radene for story 4.2 og 4.3 i testplanen har et resultat.
