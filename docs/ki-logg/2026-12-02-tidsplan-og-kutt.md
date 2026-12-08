# Ny tidsplan og kutt av brevoppsettet etter sjekkpunktet

| | |
|---|---|
| **Dato** | 2026-12-02 |
| **Hvem** | Henrik (godtatt av Haakon i issue #59) |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `bbc3f92`, `dc1c216`, `3714af6` på branchen `docs/tidsplan-etter-sjekkpunkt` |

## Mål

Sjekkpunktet 2. desember i nødplanen (PRD §8.1) holdt ikke. Gruppa skulle bli enige om hva som kuttes og hvordan resten fordeles. Avtalen skulle skrives inn i planleggingsdokumentene, slik nødplanen krever.

## Viktigste prompts

1. «hva er neste steg nå?» Claude pekte på at 1 av 36 stories var bygget, og at gruppa burde se på nødplanen.
2. «skriv meldingen om tidsplanen først»
3. «jeg fikk beskjed av haakon til å legge inn det jeg sendte til gruppa i new issues fordi vi må dokumentere det» (issue #59)
4. «gjør det etter 0.2» (oppdatere ukeplanen og skrive kuttet i `docs/endringer/`, som Haakon ba om)

## Hva KI gjorde

- Talte storyene per eier i `sprint-status.yaml` og `epics.md`, leste nødplanen i PRD §8.1 og ukeplanen i `docs/arbeidsfordeling.md`, og skrev et utkast til en melding til gruppa med seks punkter.
- Merket tydelig hvilke punkter som var Claudes forslag: at Henrik tar Epic 1, kuttet nå og datoene.
- La meldingen ordrett inn som issue #59, etter at Henrik bekreftet at han sendte den uendret.
- Skrev [endringer-tidsplan-2026-12-02.md](../endringer/endringer-tidsplan-2026-12-02.md) og oppdaterte PRD-en (FR-23, SM-7, status under nødplanen), `epics.md` (eier av Epic 1, Epic 7 og story 7.4), sprintstatusen, `EXPERIENCE.md`, AD-13 og ukeplanen. Den opprinnelige ukeplanen og teksten som er kuttet, står igjen med gjennomstreking, så det synes hva som er endret.
- Pekte på at Ole sin PR #51 og issue #46 gjelder story 7.4, som nå er kuttet.

## Våre vurderinger og korrigeringer

- Henrik sendte meldingen uendret til gruppa.
- Haakon svarte i issue #59 at han er enig i alle seks punktene. Han tar 0.4 og Epic 2–3, og gir Epic 1 og issue #60 til Henrik.
- Ole har ikke svart ennå. Han bekrefter i pull requesten.

## Resultat

- Kutt 1 (brevoppsettet i PDF-en) er tatt, det nye sjekkpunktet er 8. desember, og Henrik eier Epic 1.
- Gjenstår: Ole bekrefter. Gruppa avgjør hva som skjer med PR #51 og issue #46.
