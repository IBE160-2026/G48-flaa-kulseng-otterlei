# Samlet retting av promptene for brev (5.2) og CV-forslag (6.1)

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `89d1df4`, `87d3cf8`, `75a648b`, `ad12f28`, `5f82ce1`, `ad705c8` og commiten med dette innlegget, på branchen `fix/prompter-brev-og-cv-forslag` |

## Mål

Rette alle funnene fra sjekkene for hånd av brevene ([`2026-12-07-3.md`](../evaluering/2026-12-07-3.md)) og CV-forslagene ([`2026-12-07-5.md`](../evaluering/2026-12-07-5.md)) i én samlet endring av promptene, og måle resultatet med de samme sjekkene som før (issue #89 og #94).

## Viktigste prompts

1. «Bytt til main og hent siste endringer. Les funnene i issue #94 og #89. Foreslå én samlet retting av promptene for brev (5.2) og CV-forslag (6.1) på en ny branch fra main. Vis meg forslaget før du endrer noe, og mål etterpå med de samme sjekkene som før.»
2. «Ja, men sjekk først om endringen i nokkelord_forklaring.md gjør at de lagrede svarene for den også må lages på nytt. Hvis ja, ta det med og si hva det koster. Det er greit å bruke rundt 0,80 USD.»
3. «Stram inn brev.md slik du foreslår, og lag brevene på nytt. Det er greit å bruke 0,65 USD til. Dette er siste runde: Hvis testene fortsatt feiler etterpå, merk dem som kjente avvik med henvisning til #89 og #94, og vis meg resultatet før du pusher. Skriv i KI-loggen at vi satte en grense på to runder, og hvorfor.»

## Hva KI gjorde

- Claude samlet de 10 funnene fra issue #89 og #94 i én tabell og foreslo endringer i promptene før noe ble endret:
  - Regel 2 forbyr slutninger ut over CV-en, som ferdigdato og oppstart, og arbeidsoppgaver fra annonsen som erfaring.
  - Regel 4 ber om oversettelser som betyr det samme.
  - `brev.md` ber om å beskrive annonsen riktig, knytte erfaringen til stillingen og ikke gi generelle råd i forslagene.
  - `cv_forbedring.md` sier at eksempelet ikke skal si mer enn CV-en.
- Claude sjekket at `nokkelord_forklaring.md` ikke har lagrede svar: `lag_lagrede_svar` lager dem ikke før story 4.6, og ingen åpen PR legger dem til. Endringen der kostet derfor ingenting.
- Claude utvidet testene: regel 2 og 4 er like i de tre promptene, `gap_analyse.md` er uendret, og ordlistene har formuleringene fra sjekkene for hånd. Før kjøringen fanget ordlistene de 8 kjente funnene i de gamle svarene, uten falske treff.
- **Runde 1:** brevene (0,6541 USD, [`2026-12-08.md`](../evaluering/2026-12-08.md)) og CV-forslagene (0,2097 USD, [`2026-12-08-2.md`](../evaluering/2026-12-08-2.md)) ble laget på nytt. Claude leste alle svarene mot funnene:
  - **Brevene:** 18 punkter som ikke var ok før, ble til 3: «used most» og «use most» i to engelske brev for A, og «product placement» for C.
  - **CV-forslagene:** «lager oversikter» var borte.
  - Et oversatt firmanavn («Nordlys Distribution AS») var en ny feil.
- **Runde 2:** `brev.md` fikk to setninger til: noe som står flere steder i CV-en, er ikke det søkeren har brukt mest, og navn beholdes. Claude la dem i den delen som bare gjelder brevet, i stedet for i regel 4 som foreslått, fordi regel 4 er felles og da måtte CV-forslagene også vært laget på nytt. Brevene ble laget på nytt (0,6609 USD, [`2026-12-08-3.md`](../evaluering/2026-12-08-3.md)).
  - To formuleringer står fortsatt igjen: «worked with most» (A: en, uformell, fullt utkast) og «motivered» (C: en, uformell, kun forslag).
  - De er merket som kjente avvik i testen (`xfail`, `strict=True`) med henvisning til issue #89 og #94.
- Claude skrev merknader i de tre rapportene og la til rader i `docs/testplan.md`. Claude listet også fire steder i runde 2 som bør vurderes i sjekken for hånd.

## Våre vurderinger og korrigeringer

- Ole godtok forslaget, men ba først om en sjekk av om nøkkelordforklaringen også måtte lages på nytt.
- Runde 1 kostet 0,86 USD, litt over anslaget på rundt 0,80. Ole godkjente 0,65 USD til for runde 2.
- **Grense på to runder:** Etter runde 1 la Claude fram valget mellom én runde til og å godta de tre brevene som kjente avvik. Ole var enig etter å ha sett resultatet fra runde 1, og bestemte at runde 2 var siste runde. Det som fortsatt feilet, skulle merkes som kjente avvik og fanges i sjekken for hånd. Oles begrunnelse:
  - Hver retting fjernet noen feil, men nye dukket opp et annet sted. «Motivered» forsvant i runde 1 og kom tilbake i et annet brev i runde 2.
  - Vi har bare én kjøring per variant, så vi kan ikke skille en virkelig forbedring fra tilfeldig variasjon.
  - Flere runder ville kostet mer tid og penger, uten at vi kunne vite om de hjalp.
  - Sjekken for hånd fanger de to avvikene som er igjen, og frysen 10. desember gjør at vi heller bruker tiden der.
- Skrivefeilen «motivered» ble ikke rettet i prompten, etter Claudes forslag. En regel mot skrivefeil hjelper lite, og sjekken for hånd fanger dem. Den dukket opp igjen i et annet brev i runde 2.

## Resultat

- **Kostnad:** 1,5247 USD til sammen (0,6541 + 0,2097 + 0,6609), med Oles nøkkel.
- **Brevene etter runde 2:** 0 floskler, 0 påstander om SQL for D, og 2 kjente avvik i testen. Funnene om ferdigdato, oppstart, «interne verktøy», «product placement», lagerjobben, den generelle avslutningen og firmanavnet er borte etter Claudes lesing.
- **CV-forslagene:** 0 krav med mulig påstand, 0 sitater som ikke står i CV-en, 0 påstander om SQL for D, og ingen «lager oversikt(er)».
- **Tester:** 805 består, og 2 er kjente avvik.
- **Gjenstår:** sjekk for hånd av `2026-12-08-3.md` og `2026-12-08-2.md` per par (Ole A og D, Haakon B, Henrik C). Radene står i `docs/testplan.md`.
