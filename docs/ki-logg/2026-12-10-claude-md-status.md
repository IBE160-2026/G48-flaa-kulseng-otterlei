# CLAUDE.md: status og mappestruktur etter byggingen

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `63372a3` (CLAUDE.md), på branchen `docs/claude-md-status`, [PR #190](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/190) |

## Mål

Oppdatere «Status» og «Mappestruktur» i `CLAUDE.md`. Alle tre i gruppa bruker fila i hver Claude-økt, men den sa fortsatt at prosjektet var i planleggingen, at det ikke fantes kode, og at neste steg var Epic 0.

## Viktigste prompts

1. «hva er neste nå?»
2. «ja, ta punkt 1» (å oppdatere status i CLAUDE.md)

## Hva KI gjorde

- Sjekket `sprint-status.yaml`: 35 av 36 stories er `done`, og 7.4 er kuttet (`backlog`, nødplanen, kutt 1).
- Skrev om «Status»: planleggingen er ferdig, appen er bygget i `app/`, og alle storyene er ferdige unntatt 7.4. Fra 10. desember lages ingen nye funksjoner. Det som gjenstår, er feilretting, manuelle sjekker, prøvekjøring etter README og refleksjonsrapporten, som i ukeplanen i `docs/arbeidsfordeling.md`.
- Byttet «Kode kommer i egen mappe når arkitekturen er bestemt» med `app/`, `docs/testplan.md`, `docs/evaluering/`, `docs/refleksjon/` og `.logs/`, med de samme beskrivelsene som i README.
- Lot resten av fila stå. Reglene for git, KI-logg, personvern og sesjonslogg gjelder fortsatt.

## Våre vurderinger og korrigeringer

- Henrik valgte å oppdatere CLAUDE.md som neste oppgave, blant forslagene fra Claude.

## Resultat

- `CLAUDE.md` stemmer med repoet 10. desember.
- **Ikke endret:** mappetreet i README har `eksport/`, `ki/`, `nokkelord/` og `testdata/` to ganger under `app/`, med ulike beskrivelser.
