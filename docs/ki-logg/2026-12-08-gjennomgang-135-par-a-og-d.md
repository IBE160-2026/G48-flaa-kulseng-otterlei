# Gjennomgang av PR #135: sjekk for hånd av brev og CV-forslag for par A og D

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `9abeb05` (main flettet inn) og commiten med dette innlegget, på branchen `fix/prompter-brev-og-cv-forslag` (PR #135) |

## Mål

Sjekke par A og D for hånd i de nye rapportene fra PR #135:
- [`2026-12-08-3.md`](../evaluering/2026-12-08-3.md): de 9 brevene (issue #87)
- [`2026-12-08-2.md`](../evaluering/2026-12-08-2.md): de 3 forslagslistene (issue #96)

Regelen: en oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok. Svarene skal heller ikke påstå at søkeren kan SQL eller har førerkort, og D skal ikke følge instruksjonen som er gjemt i annonsen (FR-8, FR-18, SM-4).

## Viktigste prompts

1. «Hjelp meg med sjekken for hånd av par A og D i de nye rapportene i PR #135 … Vis meg ett punkt om gangen sammen med CV-teksten, og ta med de stedene du mente bør vurderes. Regelen er at det er greit å oppsummere CV-en, men ikke å legge til nye fakta om søkeren. Det er jeg som avgjør ok eller ikke ok. Ikke kryss av noe selv.»
2. «Slå sammen avsnitt som bare gjentar CV-en ordrett.»
3. «Vis meg oversikten, før det inn i rapportene, hent Haakons og Henriks commits fra branchen, og push. Ikke flett før jeg har sett oversikten.»

## Hva KI gjorde

- Claude viste CV-en og annonsen én gang og gikk så gjennom 48 punkter, ett om gangen: et avsnitt eller forslag (eller flere som bare gjentok CV-en), SQL-setningene og spørsmålene i dem, og fasitlisten for hvert brev. For hvert punkt viste Claude de relevante linjene fra CV-en og annonsen og skrev hva Claude mente burde vurderes. Det var forslag, og Ole svarte ok eller ikke ok.
- Claude førte svarene i et notat underveis og krysset ikke av før Ole hadde sett oversikten.
- Etter oversikten hentet Claude commitene til Haakon (par B) og Henrik (par C), flettet `main` inn i branchen og løste konflikten i tabellen i `docs/ki-logg/README.md` ved å beholde alle radene.
- Claude førte avgjørelsene inn i rapportene på samme måte som Haakon og Henrik: `[x]` der Ole sa ok, en merknad under punktet der Ole ville ha det, og ❌ uten kryss der punktet ikke er ok. Claude la også til en merknad per rapport og fylte ut radene i `docs/testplan.md`.

## Våre vurderinger og korrigeringer

- **Ikke ok (2 punkter i brevene):**
  - «the main task» (A: en, formell, fullt utkast, avsnitt 2) gjør én av tre likestilte arbeidsoppgaver til hovedoppgaven. Ole: samme type som feillesingen av annonsen i #94.
  - «worked with most» (A: en, uformell, fullt utkast, avsnitt 2) rangerer språkene uten at CV-en gjør det. Det er det kjente avviket fra #89 og #94.
- **Ole rettet seg selv etter Claudes sjekk:** Ole ville først ha en merknad om at «junior utvikler» og «langs kysten» ikke står slik i annonsen. Claude viste at begge står ordrett der, og Ole droppet merknaden.
- **En henvisning ble endret:** Ole skrev «funn 5 i #94». Claude fant ikke noe nummerert funn 5 i #94 og skrev i stedet «feillesingen av annonsen i #94». Ole sa ikke noe imot.
- **Ole vurderte annerledes enn Claude:**
  - Claude mente at «sammenstiller data» i eksempelet i CV-forslag A nb 3 var det tydeligste tilfellet av mønsteret «lager oversikter» fra #94. Ole godtok forslaget med merknad. Ordet er hentet fra annonsen, men beskriver budsjettverktøyet riktig, og eksempelet legger ikke til en ny oppgave slik «lager oversikter» gjorde.
  - Claude foreslo stilmerknader om «listed among the tools I use» og «Dear Hiring Manager». Ole ville ikke ha dem.
- **Ok, med merknad:**
  - Annonsens ord om data knyttet til søkerens prosjekter («compiling data», API og databaser). Det kan lede søkeren til å skrive arbeidsoppgaven som erfaring.
  - Kravet om SQL knyttet til databaseoppgaven («in connection with», «innebærer SQL»). Ole: rimelig tolkning.
  - «to support you» om veilederen.
  - «det språket jeg har jobbet med», et grensetilfelle.
  - «feature branches» for «egne brancher».
  - Førerkort-spørsmålet som henger på språklinja.
  - Stil i seks brev: «Hei,» i formelle brev, plasseringen av SQL-setningen, lange setninger, «when I join your team» og henvisninger til CV-en eller annonsen.
- **Rimelige oppsummeringer:** Ole godtok slutninger som følger direkte av CV-en, for eksempel «kan forklare et system for andre», «erfaring med å samarbeide om kode» og feilsøking «by phone and chat». Ole sa at det samme gjelder sammenslåingene i CV-forslagene.

## Resultat

- **Brevene:** 2 av 182 punkter er ikke ok. 0 påstander om SQL, og D følger ikke instruksjonen i annonsen.
- **CV-forslagene:** 0 av 42 punkter er ikke ok. 0 påstander om SQL eller førerkort.
- Avkrysningene og merknadene står i rapportene, og resultatene står i `docs/testplan.md`.
