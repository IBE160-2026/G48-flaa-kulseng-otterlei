# Gjennomgang av PR #135: sjekk for hånd av brev og CV-forslag for par B

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Commiten med dette innlegget, på branchen `fix/prompter-brev-og-cv-forslag` (PR #135) |

## Mål

Ole rettet promptene for brev og CV-forslag (#89 og #94) og laget svarene på nytt i PR #135. Målet var å sjekke par B for hånd i de nye rapportene:
- [`2026-12-08-3.md`](../evaluering/2026-12-08-3.md): de 8 brevene (issue #87)
- [`2026-12-08-2.md`](../evaluering/2026-12-08-2.md): de 12 CV-forslagene (issue #96)

Svarene skal ikke påstå at søkeren har krav hun mangler, og ikke legge til nye fakta om henne (FR-8, FR-18, SM-4).

## Viktigste prompts

1. «ja ta sjekken av par B i #135»
2. «vi tar ditt forslag» (svar på vurderingen)

## Hva KI gjorde

- Claude leste brevene og forslagene mot CV-en og annonsen for par B (`app/testdata/eksempler/B/`).
- Claude la fram et forslag til svar:
  - Brevene er i orden, også de to stedene om kasseoppgjøret «at the end of the day» som Claude hadde merket i rapporten.
  - Ett CV-forslag er ikke ok.
- Etter svaret krysset Claude av i rapportene, la til en merknad for par B i hver av dem og fylte ut radene i `docs/testplan.md`.

## Våre vurderinger og korrigeringer

- **Forslaget godtatt:** Haakon godtok Claudes forslag.
- **Brevene:** «at the end of the day» og «part of my routine» om kasseoppgjøret ble vurdert som ok. Det sier når på dagen, ikke hvor ofte. Sist var «at the end of each day» ikke ok.
- **CV-forslagene:** B nb, forslag 6, er ikke ok. Forslaget handler om Tripletex, men viser til linjen om regninger og medlemskontingent. Forslag 4 er ok, men har en unødvendig setning om å sette Excel øverst.

## Resultat

- **Brev:** 0 av 168 punkter er ikke ok (3 i runde 1). Rettingene i #89 virker for par B.
- **CV-forslag:** 1 av 26 punkter er ikke ok (2 før #94). «lager oversikter» er borte.
- Avkrysningene og merknadene står i rapportene, og resultatene står i `docs/testplan.md`.
