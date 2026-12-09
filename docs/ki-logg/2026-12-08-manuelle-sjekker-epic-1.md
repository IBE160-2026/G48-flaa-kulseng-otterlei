# Manuelle sjekker for Epic 1

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Commitene på branchen `docs/manuelle-sjekker-epic-1` |

## Mål

Kjøre de 22 manuelle sjekkene i `docs/testplan.md` for story 1.1–1.4 i en ekte nettleser, og føre inn resultatene (issue #105).

## Viktigste prompts

1. «så issue #105 skal ikkje lukkes ?»
2. «okey la oss ta en test da»
3. Svarene på hver runde, for eksempel «1: bra, 2: bra, … 7: bra (men ctrl+shift+m funker ikkje)»

## Hva KI gjorde

- **Startet appen:** Claude startet appen på samme måte som README beskriver: `python lag_env.py`, `python manage.py migrate`, `python manage.py check` og `python manage.py runserver`. Alle stegene virket.
- **Sjekkene:** Claude delte sjekkene i tre runder (1.1, 1.2 og 1.3–1.4) og forklarte hver sjekk med hva som skal gjøres og hva som er forventet. Der testplanen var kort, forklarte Claude hvordan man gjør det i DevTools, for eksempel 320 px, mørk modus og å bytte `sessionid`.
- **Ctrl+Shift+M:** Snarveien virket ikke for Haakon. Claude forklarte at DevTools må ha fokus, eller at man kan bruke knappen «Toggle device toolbar». 320 px for registreringen ble derfor testet i runde 2.
- **Resultatene:** Claude førte dato, «Haakon» og resultatet inn i tabellene.
- **Tegnkoding:** Claude så at `lag_env.py` skrev «kj�rer» i sin egen terminal (Git Bash). I PowerShell vises «kjører» riktig, så det er ingen feil i appen, og det ble ikke laget en issue.

## Våre vurderinger og korrigeringer

- **Sjekkene:** Haakon kjørte alle 22 sjekkene selv i nettleseren og vurderte resultatet. Claude førte bare inn det Haakon svarte.
- **Funn:** Alle sjekkene var ok, og ingen feil ble funnet.

## Resultat

- Alle 22 manuelle sjekker for Epic 1 er kjørt og ok.
- Appen kan startes ut fra README.
- Issue #105 lukkes når denne PR-en er flettet.
