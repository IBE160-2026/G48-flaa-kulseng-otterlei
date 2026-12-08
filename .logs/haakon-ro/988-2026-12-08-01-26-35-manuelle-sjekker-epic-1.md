# Manuelle sjekker for Epic 1

## 2026-12-08 kl. 01:26 — HaakonRO

### Oppgave
Haakon ville kjøre de manuelle sjekkene i `docs/testplan.md` for story 1.1–1.4 (issue #105), etter at Epic 1 var flettet (#100–#104).

### Plan
- Branchen `docs/manuelle-sjekker-epic-1` er laget fra `main` (`08f6707`).
- Start appen etter README: `lag_env.py`, `migrate`, `check` og `runserver`.
- Tre runder med sjekker (1.1, 1.2 og 1.3–1.4). Haakon tester i nettleseren, og Claude fører inn resultatene.
- Fortsettelse av [989-2026-12-07-20-49-38-epic-1-story-1-1.md](989-2026-12-07-20-49-38-epic-1-story-1-1.md).

### Resultat
- Alle 22 sjekkene er ok og ført inn med dato og «Haakon» i `docs/testplan.md`.
- Appen startet uten problemer etter README.
- Commits: `9211918` (testplan) og `db40fc3` (KI-logg).
- «kj�rer» fra `lag_env.py` kom bare i Claudes Git Bash. I PowerShell vises teksten riktig, så det ble ikke laget en issue.
- Serveren er stoppet. `app/.env` og `app/db.sqlite3` finnes nå lokalt, og git ignorerer dem.

### Åpne punkter
- Issue #105 lukkes når PR-en er flettet («Closes #105»).
- Issue #106: valg for gruppa (E6, lenketeksten, B7 og B9).
- Issue #103: personverntekst.
