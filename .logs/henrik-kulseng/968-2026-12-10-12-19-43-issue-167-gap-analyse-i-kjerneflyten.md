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
