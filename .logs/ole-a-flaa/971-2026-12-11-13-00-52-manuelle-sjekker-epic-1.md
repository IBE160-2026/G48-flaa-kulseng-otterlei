# Manuelle sjekker for Epic 0 og 1 (issue #161)

## 2026-12-11 kl. 13:00 — Ole A. Flaa

### Oppgave
Kjøre de fem radene i `docs/testplan.md` som sto som «ikke kjørt» uten eier (0.3: 1, 1.1: 1, 1.2: 1, 1.3: 2), én om gangen sammen med Ole. Ingenting skulle føres som bestått uten Oles bekreftelse, og appkoden skulle ikke endres. Til slutt KI-logg, testene og en PR som lukker #161.

### Plan
- Worktree `/Users/oleandreflaa/Documents/g48-epic1-sjekker` på branchen `test/manuelle-sjekker-epic1` fra `main` (`2253b42`), med egen `.env` fra `lag_env.py` (testmodus) og en ny database. Serveren ble startet fra worktreen.
- Rekkefølge: 0.3 → 1.1 → 1.3 Min konto → 1.3 overskrifter → 1.2 to faner.

### Resultat
- Alle fem radene er bestått, i Safari 17.6 på macOS 14.6.1. Overskriftene er sjekket med rotoren i VoiceOver. Commits `008f5fa`, `babefd2` og `f368892`.
- 0.3: Ole så ingen lenke i «Noe må rettes». Feilen for filtype er en feil for hele skjemaet (`add_error(None, …)`, AD-20), og den har derfor ingen lenke. Appen gjør det den skal, så det er «Forventet» i raden som er rettet. Første kjøring var i visningsfeltet i VS Code og ble gjentatt i Safari.
- I svaret om overskriftene manglet «Hvor lenge det lagres». Ole bekreftet etterpå at den står der som nivå 3.
- KI-logg: `docs/ki-logg/2026-12-11-manuelle-sjekker-epic-1.md` og en rad i tabellen (`a3cf357`, `46328d9`). «Våre vurderinger og korrigeringer» står tom til Ole fyller den inn.
- `pytest` fra `app/`: 1468 passed og 2 xfailed (13 minutter).
- [PR #195](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/195) lukker #161 når den er flettet.

### Åpne punkter
Ingen nye. Issue #161 lukkes av PR #195.
