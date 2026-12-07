# Story 4.1: testmodus-klient med lagrede svar

## 2026-12-07 kl. 15:53 — Ole A. Flaa

### Oppgave
Bygge story 4.1 fra `epics.md`: `eksempel_hash` og `svarfil` i `ki/eksempelpar.py`, `TestmodusKlient`, og klientvalget i `ki.hent_klient()`. Oppgaven var å lese storyen, arkitekturen og koden fra story 0.4 først, vise en plan før noe ble endret, skrive tester for akseptansekriteriene og føre et innlegg i KI-loggen.

### Plan
- Lese storyen, AD-2, AD-3, AD-6, AD-14 og AD-17, og koden fra story 0.4. Funn:
  - `les_cv()` (story 2.1) og `ki/eksempelpar.py` finnes ikke ennå.
  - Branchen bygger på PR #73.
- Ole valgte alternativ A: `les_cv` importeres først når den brukes, og testene bytter ut `ki.eksempelpar._les_cv`.
- Spec: [spec-4-1-testmodus-klient-med-lagrede-svar.md](../../_bmad-output/implementation-artifacts/spec-4-1-testmodus-klient-med-lagrede-svar.md).

### Resultat
- `3db9aa5`: spec-fila, og 4.1 og epic 4 satt til `in-progress`.
- `aea9b64`: `ki/eksempelpar.py` (`eksempel_hash`, `svarfil`, `finn_par`, hashene huskes med `functools.cache`), `EKSEMPLER_DIR` i `config/settings.py`, og testene med fiksturen `eksempler` i `ki/tests/conftest.py`.
- `28f1573`: `ki/testmodus_klient.py`, og `ki.hent_klient()` gir overstyringen, så `TestmodusKlient` i testmodus, ellers `KIUgyldigNokkel`. Testene for `hent_klient` er oppdatert.
- `b623d2e`: KI-logg i [2026-12-07-story-4-1.md](../../docs/ki-logg/2026-12-07-story-4-1.md), og 4.1 satt til `review`.
- 241 tester passerer (46 nye). `manage.py check` og `makemigrations --check` gir ingen feil.
- Opprettet issue #75.
- Pull requesten lages når PR #73 er flettet i `main` (Oles beslutning).
- Lagde `app/.venv` lokalt etter README for å kjøre testene.

### Åpne punkter
- Issue #75: testmodus virker i appen først når `les_cv` fra story 2.1 finnes. Da trengs en test mot de ekte eksempelparene. Ole avklarer med Haakon at story 2.1 bygger videre på `ki/eksempelpar.py`.
