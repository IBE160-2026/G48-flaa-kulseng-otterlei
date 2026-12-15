# Prøvekjøring etter README på Windows

| | |
|---|---|
| **Dato** | 2026-12-14 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `test/readme-windows` |

## Mål

Prøve kjerneflyten i nettleseren etter README på Windows, i en ren klone av `main` slik den skal leveres. Henrik hadde bare prøvd den på macOS, 10. desember.

## Viktigste prompts

Haakon skrev: «de ba meg ta read.me testen». Han valgte at Claude skulle sette opp en ren klone og starte appen, og at han selv skulle klikke gjennom i nettleseren. Etterpå skrev han: «ferdig, alt stemte i chrome».

## Hva KI gjorde

- Klonet repoet på nytt (`454a0f1` på `main`) og fulgte Windows-stegene i README nøyaktig: `py -3 -m venv .venv`, `pip install -r requirements.txt`, `python lag_env.py`, `python manage.py migrate` og `python manage.py runserver`, med Python 3.14.0. Alle stegene gikk uten feil, og appen startet i testmodus.
- Ga Haakon stegene fra «Prøv kjerneflyten» og hva han skulle se etter.
- Etter klikkene sjekket Claude databasen i klonen: 1 bruker, 1 CV, 1 analyse med `ki_status` ok, gap-analyse og forklaring, og 1 brev. Så stoppet Claude serveren.
- Førte resultatet inn som en ny rad under story 5.8 i `docs/testplan.md`.

## Våre vurderinger og korrigeringer

Gruppa ba meg ta README-testen som en siste sjekk før fristen, på koden som faktisk skal leveres. Alt stemte i Chrome, så vi er trygge på at sensor kan kjøre appen ved å følge README.

## Resultat

- Ny rad «Flyten i nettleseren etter README, Windows» under story 5.8 i `docs/testplan.md`.
- README trengte ingen endring.
