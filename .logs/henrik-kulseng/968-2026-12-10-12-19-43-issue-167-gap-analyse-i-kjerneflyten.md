# Issue #167: Gap-analysen i kjerneflyten

## 2026-12-10 kl. 12:19 — Henrik Kulseng

### Oppgave
Henrik ba om å starte på issue #167: det story 5.8 utsatte til gap-analysen (4.2, #154) var flettet. Det gjelder testene for kjerneflyten, README og testplanen. SM-1 i KI-modus kjører Henrik selv.

### Plan
- `bmad-build` på branchen `test/167-gap-analyse-i-kjerneflyten` fra `main` (`8d768b1`).
- Spec: [spec-gh-167-gap-analyse-i-kjerneflyten.md](../../_bmad-output/implementation-artifacts/spec-gh-167-gap-analyse-i-kjerneflyten.md). Henrik bestemte at README også nevner KI-forklaringen og CV-forslagene, og at underagenter kan brukes.
- En underagent implementerte, og tre gikk gjennom diffen.

### Resultat
- `32667f9`: begge flyttestene i `app/analyse/tests/test_kjerneflyt.py` sjekker gap-analysen i steg 3 mot `gap_analyse__nb.json` og fasiten, og «Prøv kjerneflyten» i README er oppdatert.
- `53b3ea4`: spec-en, testplanen, `deferred-work.md` (delvis løst) og KI-logginnlegget `docs/ki-logg/2026-12-10-issue-167-gap-analyse-i-kjerneflyten.md`.
- Gjennomgangen ga 12 funn. 6 er rettet, og 6 er avvist med begrunnelse i spec-en.
- Når gap-kortet ble skjult i malen, feilet begge flyttestene. `pytest` fra `app/`: 1468 bestått og 2 xfail.
- Pushet, og PR-en er #179: https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/179

### Åpne punkter
- Issue #167: SM-1 i KI-modus med API-nøkkelen og raden «Flyten i nettleseren etter README» i testplanen. Issuen holdes åpen til de er kjørt.

## 2026-12-10 kl. 12:32 — Henrik Kulseng

### Oppgave
Henrik ba om en prøvekjøring etter README på en ren klone, og om å gå gjennom «Prøv kjerneflyten» i nettleseren (raden i testplanen i #167).

### Plan
- Klone repoet fra GitHub til en ny mappe i scratchpad, bytte til branchen for #179, og følge bare «Installere og starte».
- Henrik går gjennom flyten i nettleseren, og Claude sjekker serverloggen og databasen i klonen.

### Resultat
- Alle kommandoene i README virket i den rene klonen (`df9c279`, macOS, Python 3.12.5): `venv`, `pip install`, `lag_env.py` (tom nøkkel, testmodus), `migrate` og `runserver`. `/` sendte videre til Logg inn.
- Etter den første gjennomgangen sa Henrik at alt stemte. Serverloggen og databasen i klonen var likevel tomme, så Claude førte ikke inn noe og spurte hvor flyten var kjørt. Henrik startet så serveren selv i et eget terminalvindu og gikk gjennom flyten på nytt. Etterpå hadde databasen 1 bruker, 1 analyse (`ok`, med gap-analyse og forklaring) og 1 brev.
- `1a8f166`: Raden «Flyten i nettleseren etter README» i `docs/testplan.md` er ført inn som ok, og KI-logginnlegget for #167 er oppdatert.

### Åpne punkter
- Issue #167: SM-1 i KI-modus med API-nøkkelen. Den finnes fra før.

## 2026-12-10 kl. 12:42 — Henrik Kulseng

### Oppgave
Henrik skulle kjøre SM-1 i KI-modus, men har ingen API-nøkkel. API-kontoen er Oles (`docs/ki-logg/2026-11-20-api-konto.md`). Henrik ba om en kommentar til Ole i #167.

### Plan
- Avbryte endringen i `.env` i klonen. Linja hadde eksempelteksten `sk-ant-...`, ikke en ekte nøkkel.
- Spørre Ole i #167 om han kjører SM-1 selv eller sender Henrik invitasjonen til Claude Console på nytt.

### Resultat
- Kommentaren er skrevet i #167: https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/167#issuecomment-7584795750
- SM-1 i KI-modus står fortsatt som «ikke kjørt» i testplanen.

### Åpne punkter
- Issue #167: SM-1 i KI-modus venter på Ole. Den finnes fra før.
