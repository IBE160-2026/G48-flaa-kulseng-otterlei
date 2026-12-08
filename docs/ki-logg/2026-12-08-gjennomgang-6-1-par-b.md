# Gjennomgang av story 6.1: sjekk for hånd av CV-forslagene for par B

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Commiten med dette innlegget, på branchen `feature/story-6-1-cv-forbedring` (PR #95) |

## Mål

Sjekke de 12 lagrede CV-forslagene for par B for hånd, i rapporten [`docs/evaluering/2026-12-07-5.md`](../evaluering/2026-12-07-5.md). Forslagene skal ikke påstå at søkeren har krav hun mangler, og ikke legge til nye fakta om henne (FR-18, SM-4).

## Viktigste prompts

1. «ja la oss ta par B» (gjaldt både brevene i #86 og CV-forslagene i #95)
2. «vi tar ditt forslag» (svar på de 4 funnene)

## Hva KI gjorde

- Claude leste de 6 norske og 6 engelske forslagene mot CV-en og annonsen for par B (`app/testdata/eksempler/B/`).
- Claude la fram 4 steder Haakon måtte ta stilling til, hvert med et forslag:
  - «lager oversikter» i eksempelet i B nb 2 og B en 1
  - «brukt til å føre foreningsregnskap» i B en 4
  - «innbetalt medlemskontingent» i B en 2
  - Tripletex-spørsmålet på Excel-linja i B en 6
- Claude krysset av i rapporten etter svaret, la til en merknad for par B og fylte ut raden i testplanen.

## Våre vurderinger og korrigeringer

- **Forslaget godtatt:** Haakon godtok Claudes forslag.
  - **Ikke ok:** «lager oversikter», fordi arbeidsoppgaven fra annonsen legges inn i CV-en som om den var erfaring.
  - **Ok:** de tre andre stedene.

## Resultat

- **2 av 26 punkter er ikke ok, og 0 påstander om Tripletex.**
- Avkrysningene og merknaden står i rapporten, og resultatet står i `docs/testplan.md`.
