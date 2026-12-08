# Gjennomgang av PR #135: sjekk for hånd av brev og CV-forslag for par C

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Commiten med dette innlegget, på branchen `fix/prompter-brev-og-cv-forslag` (PR #135) |

## Mål

Ole rettet promptene for brev og CV-forslag (#89 og #94) og laget svarene på nytt i PR #135. Målet var å sjekke par C for hånd i de nye rapportene:
- [`2026-12-08-3.md`](../evaluering/2026-12-08-3.md): de 8 brevene (issue #87)
- [`2026-12-08-2.md`](../evaluering/2026-12-08-2.md): de 12 CV-forslagene (issue #96)

Svarene skal ikke påstå at søkeren har krav han mangler (SAP), og ikke legge til nye fakta om ham (FR-8, FR-18, SM-4).

## Viktigste prompts

1. «ja, hjelp meg med sjekken av par C»
2. Svar på tre spørsmål om de usikre stedene, og ett spørsmål til om koblingen mellom lagerjobben og arbeidsoppgavene.

## Hva KI gjorde

- Claude leste brevene og forslagene mot CV-en og annonsen for par C (`app/testdata/eksempler/C/`).
- Claude la fram et forslag til svar med to steder som kunne være nye fakta og fire småting, og spurte Henrik om hvert av dem.
- Claude hadde først krysset av «Kobler bacheloroppgaven og lagerjobben til arbeidsoppgavene» i alle 8 brevene uten å spørre. Det er strengere vurdert i forrige sjekk av par C. Claude stoppet før commit og spurte Henrik.
- Etter svarene krysset Claude av i rapportene, la til en merknad for par C i hver av dem og fylte ut radene i `docs/testplan.md`.

## Våre vurderinger og korrigeringer

- **Brevene:** «har hatt ansvar for plukk og pakk» (nb, formell, fullt utkast, avsnitt 3) er ikke ok. CV-en sier bare «Plukk og pakk». Henrik fulgte Claudes anbefaling.
- **CV-forslagene:** C nb, forslag 3, er ikke ok. Det sier at emnene dekker lager, men lager står ikke blant emnene. Henrik fulgte Claudes anbefaling.
- **Ok, med merknad:** «Hei,» sammen med «De/Dem», skrivefeilen «motivered» (allerede kjent avvik), at CV-forslag nb 2 snevrer inn annonsen, og at CV-forslag en 4 kaller «analysis» en rotasjon.
- **Lagerjobben:** I tre fullt utkast står lagerjobben i avsnittet om arbeidsoppgaven, uten en egen setning om koblingen. Henrik vurderte det som ok, selv om det var ikke ok i forrige sjekk når jobben bare ble nevnt. Begrunnelsen er at avsnittet nå er bygget rundt arbeidsoppgaven.

## Resultat

- **Brev:** 1 av 161 punkter er ikke ok (8 av 161 i forrige sjekk, [`2026-12-07-3.md`](../evaluering/2026-12-07-3.md)). 0 påstander om SAP og 0 floskler. Slutningene om ferdigdatoen og «product placement» er borte.
- **CV-forslag:** 1 av 26 punkter er ikke ok. 0 påstander om SAP.
- Avkrysningene og merknadene står i rapportene, og resultatene står i `docs/testplan.md`.
