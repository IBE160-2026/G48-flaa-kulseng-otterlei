# Manuelle sjekker for Haakons stories

## 2026-12-11 kl. 18:05 — HaakonRO

### Oppgave
Ole sa at Haakon hadde manuelle sjekker igjen for sine egne stories. Haakon ville kjøre dem i nettleseren, og Claude skulle føre inn resultatene i `docs/testplan.md`.

### Plan
- Lage branchen `docs/manuelle-sjekker-haakon` fra `main`, og starte appen etter README (`pip install`, `migrate`, `check`, `runserver`).
- Kjøre de 62 radene som stod som «ikke kjørt» for story 1.1–1.3, 2.2–2.5, 3.2 og 3.3 (issue #122, #127, #130, #133, #145, #148 og #161), og i tillegg «Fokus til feiloppsummeringen» under 0.3.
- Fire runder. KI-modus og krypteringsnøkkelen tas til slutt, fordi Claude da må bytte `.env` og starte serveren på nytt.
- Fortsettelse av [988-2026-12-08-01-26-35-manuelle-sjekker-epic-1.md](988-2026-12-08-01-26-35-manuelle-sjekker-epic-1.md) og [975-2026-12-09-16-37-21-issue-106-valg-etter-epic-1.md](975-2026-12-09-16-37-21-issue-106-valg-etter-epic-1.md).

### Resultat
- Alle 62 radene og raden under 0.3 er ok og ført inn med «Haakon (Chrome, Windows 11)». Commitene er `587ebe0`, `ac2b1b0`, `9434bcf` og `5dda5bc`. KI-logginnlegget heter `docs/ki-logg/2026-12-11-manuelle-sjekker-haakon.md`.
- Funn: h3 har ingen egen stil i `komponenter.css` og blir like stor som h2 (ca. 18 px). Nivåene er riktige. Det ble laget issue #196.
- Claude laget oppdiktede testfiler i scratchpad (en TXT på 6,6 MB, en i UTF-16, en PDF uten tekst, en falsk `.docx` og 31 000 tegn). De ligger ikke i repoet.
- `.env` ble byttet to ganger: KI-modus med `sk-ant-oppdiktet`, og en ny `KRYPTERINGSNOKKEL`. Den opprinnelige fila ble lagt tilbake, og CV-en som var igjen, kan leses. Databasen og serverloggen ble sjekket for slettingene i 2.5.
- PR #197: https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/197. Den lukker de sju issuene når den flettes.
- Det er ikke notert hvilken skjermleser som ble brukt for 3.3.

### Åpne punkter
- Issue #196: h3 har ingen egen stil og blir like stor som h2.
