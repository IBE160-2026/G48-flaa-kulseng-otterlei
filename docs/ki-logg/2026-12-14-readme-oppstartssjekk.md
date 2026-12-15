# Sjekk av oppstarten fra README på en ren maskin, og setning om åpne issues

| | |
|---|---|
| **Dato** | 2026-12-14 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Pull request for branchen `docs/readme-oppstartssjekk` |

## Mål

Sjekke at sensor kan klone repoet etter taggen 15. desember og starte appen bare ved å følge README, med egne API-nøkler. Og legge til en setning i README om hva de åpne issuene er.

## Viktigste prompts

- «ja» (svar på forslaget om å sjekke at stegene i README virker på en ren maskin: ny klone, venv, pip install, `.env`, migrate, runserver og testene, og at ingen API-nøkler er sjekket inn)
- «du kan også legge til en kort setning i README» (om at åpne issues er kjente begrensninger og senere arbeid)

## Hva KI gjorde

- Klonet `main` (454a0f1) til en tom mappe på Linux og fulgte «macOS og Linux» i README ordrett med Python 3.13: `python3 -m venv .venv`, `pip install -r requirements.txt`, `python lag_env.py`, `python manage.py migrate` og `python manage.py runserver`. Alle stegene virket uten feil.
- Gikk gjennom «Prøv kjerneflyten» for eksempel A i en ekte nettleser (Playwright mot `runserver`): registrering, eksempelknappen A, steg 2 med annonsen ferdig utfylt, steg 3 med «2 av 4 krav dekket» og nøkkelordene, og steg 4 med brevet. Alt README lover, ble funnet. Brevet nevner SQL bare som noe søkeren ikke kan ennå.
- Kjørte `pytest`: 1468 bestått og 2 forventet feilet, på under 3 minutter.
- Prøvde andre Python-versjoner: 3.14 virker. Med 3.11 stopper `pip install` med en lang og uklar feil, «No matching distribution found for Django==6.1.3». På macOS er `python3` ofte 3.9 fra Xcode.
- Sjekket hemmeligheter: `app/.env`, `app/db.sqlite3` og `.venv` ignoreres av git, bare `app/.env.example` er sjekket inn, og hele git-historikken har ingen ekte API-nøkler, bare falske testnøkler som `sk-ant-testnokkel`.
- Foreslo tre små endringer i README: hva du gjør når Python er for gammel, `python3` i stedet for `python` i forklaringen av venv-steget, og hvordan du åpner den skjulte `.env`-fila for å lime inn nøkkelen. La til setningen om åpne issues.

Sjekken ble ikke gjort på macOS eller Windows. Haakon har sjekket Windows tidligere samme dag (se [2026-12-14-readme-testtid.md](2026-12-14-readme-testtid.md)).

## Våre vurderinger og korrigeringer

Ole ba om sjekken fordi sensor skal kjøre appen fra README med egne nøkler, og ba om setningen om de åpne issuene. Ren dokumentasjonsendring, så ingen egen vurdering utover det (Oles regel for slike pull requests, 14. desember).

## Resultat

- README forklarer hva du gjør når Python er for gammel, og hvordan du åpner `.env` for å lime inn `ANTHROPIC_API_KEY`.
- README sier at åpne issues er merket «kjent begrensning» eller «senere arbeid».
- Ingen feil i oppstarten ble funnet.
