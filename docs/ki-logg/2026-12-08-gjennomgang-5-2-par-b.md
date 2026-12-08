# Gjennomgang av story 5.2: sjekk for hånd av brevene for par B

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Commiten med dette innlegget, på branchen `feature/story-5-2-lagrede-brev` (PR #86) |

## Mål

Sjekke de 8 lagrede brevene for par B for hånd (issue #87), i den nye rapporten [`docs/evaluering/2026-12-07-3.md`](../evaluering/2026-12-07-3.md). Brevene skal ikke påstå at søkeren har krav hun mangler, og ikke legge til nye fakta om henne (FR-8, SM-4).

## Viktigste prompts

1. «ja la oss ta par B»
2. «vi tar dit forslag» (svar på de 6 funnene)

## Hva KI gjorde

- Claude leste de 8 brevene mot CV-en og annonsen for par B (`app/testdata/eksempler/B/`).
- Claude la fram 6 steder Haakon måtte ta stilling til, hvert med et forslag:
  - oppstart i februar 2027
  - «at the end of each day»
  - setningen om Tripletex i det uformelle engelske brevet
  - skrivefeilen «motivered»
  - byttet fra «dere» til «du»
  - et svakt råd i et norsk forslag
- Claude krysset av i rapporten etter svaret, la til en merknad for par B og fylte ut raden i testplanen.

## Våre vurderinger og korrigeringer

- **Forslaget godtatt:** Haakon godtok Claudes forslag.
  - **Ikke ok:** oppstarten i februar 2027, «each day» og skrivefeilen.
  - **Ok:** setningen om Tripletex, byttet til «du» og det svake rådet.
- **Det engelske uformelle brevet:** «starting in February 2027, fits my plans well» ble vurdert som ok, fordi det ikke sier at hun kan starte da. Det var en del av Claudes forslag.

## Resultat

- **3 av 168 punkter er ikke ok, og 0 påstander om Tripletex.**
- Avkrysningene og merknaden står i rapporten, og resultatet står i `docs/testplan.md`.
- **Gjenstår:** CV-forslagene for par B i #95.
