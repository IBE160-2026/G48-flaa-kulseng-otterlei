# Manuelle sjekker for steg 4

| | |
|---|---|
| **Dato** | 2026-12-08 – 2026-12-09 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `ac72b5c`, `6ff986a`, `f8f0c35` og `dab30eb` (én per runde) og resten på branchen `docs/manuelle-sjekker-steg-4` |

## Mål

Kjøre de manuelle sjekkene for steg 4 i `docs/testplan.md` som ikke var kjørt (issue #112): story 5.3, 5.5, 5.7, 7.1, 7.2 og 7.3.

## Viktigste prompts

1. «kjør de manuelle sjekkene for steg 4»
2. Svarene etter hver runde, for eksempel «punkt 1 og 2 ok» og «punkt 8 ok med A4 og 100 %»

## Hva KI gjorde

- **Oppsett:** Claude startet appen, satte et nytt passord på den lokale testbrukeren og laget et lite skript som bytter brevet mellom fullt utkast og kun forslag i den lokale databasen. Ingen del av appen setter engangsflagget `nytt_brev` før story 5.4, så Claude satte det i økten fra `manage.py shell` når animasjonen av ✓-merket skulle sjekkes.
- **Rundene:** Claude delte sjekkene i fem runder: utseende, tastatur og 320 px, så feil og eksport, kun forslag og bevegelse, «Start ny søknad» og til slutt skjermleser. For hver sjekk forklarte Claude hva som skulle gjøres i Chrome og hva som var forventet. Der Henrik ikke fant fram, forklarte Claude hvordan det gjøres i utviklerverktøyene, for eksempel lys modus og redusert bevegelse i fanen Rendering, og lavere fart i fanen Animations.
- **Kontroll:** Etter slettingene sjekket Claude i databasen at `CV` fantes og `Analyse` ikke fantes. Ved dobbeltklikket viste serverloggen én `POST /ny-soknad/`.
- **Nektet utklippstavle:** Fremgangsmåten i testplanen virket ikke. Med «Utklippstavle» satt til «Blokker» kopierte knappen likevel. Claude leste `static/js/kopier.js` og foreslo å la `navigator.clipboard.writeText` feile fra konsollen i stedet. Raden i testplanen er rettet.
- **Funn:** VoiceOver leste ikke «Kopiert!» ved andre trykk, og leste hele brevet i stedet for meldingen om Cmd+C da utklippstavlen var nektet. Claude laget issue #142 med to forslag til retting.
- **Testplanen:** Claude førte inn dato, hvem og resultat etter hver runde, og la til en seksjon for story 5.5 (høyden på tekstfeltet, typografi og redigert tekst etter ny lasting).

## Våre vurderinger og korrigeringer

- **Sjekkene:** Henrik kjørte alle sjekkene selv i Chrome på macOS og vurderte resultatet. Claude førte bare inn det Henrik svarte.
- **Utskrift:** Utskriftsvinduet i Forhåndsvisning foreslo 90 %. Henrik godtok sjekken med A4 og 100 %.
- **Cmd+R etter en feil i eksporten:** Siden står da på `/resultat/brev/eksport/`, og Cmd+R sender det tomme skjemaet på nytt. Henrik spurte om det var riktig. Claude forklarte at det følger planen for 7.2, og skrev det som en merknad i testplanen. Det er ikke laget en issue.
- **Firefox:** Firefox er ikke installert på maskinen, så radene for Firefox er ikke kjørt.

## Resultat

- 30 sjekker for steg 4 ble kjørt i Chrome på macOS i denne økten, i tillegg til de 7 Henrik kjørte 8. desember. Alle er ok, bortsett fra skjermleseren (issue #142). Raden «Avbryt» under 5.7 er fullført.
- Gjenstår: 6 rader for Firefox, og skjermleser med NVDA.
