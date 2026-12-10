# Sprintstatus: Epic 4 og Epic 6 er ferdige

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `docs/sprintstatus-epic-4-og-6-2` |

## Mål

Sette storyene i Epic 4 og 6.2 til `done` i sprintstatusen, etter at kjeden #154 → #157 → #166 → #171 ble flettet 2026-12-10.

## Viktigste prompts

Claude spurte om det skulle lages en liten PR som setter 4.2, 4.3, 4.6 og 6.2 til ferdig, og Ole svarte «ja».

## Hva KI gjorde

- Satte 4.2, 4.3, 4.6 og 6.2 til `done`. Alle er flettet: 4.2 og 4.3 i #154, 6.2 i #157 og 4.6 i #166 og #171.
- Satte også 4.5 til `done`. Den ble flettet i #84, men sto fortsatt som `review`.
- Satte Epic 4 og Epic 6 til `done`, fordi alle storyene i dem nå er ferdige. Retrospektivene står fortsatt som `optional`.
- Etter Henriks godkjenning fikk Epic 4 og Epic 6 en kommentar om sjekkene som gjenstår, som Epic 2 og 5 har: #164 og #170 for Epic 4, #158, #159 og #97 for Epic 6. `main` ble flettet inn, og konflikten på `last_updated` ble løst med den nyeste tiden.

## Våre vurderinger og korrigeringer

Vurdering av KI-økten

Jeg synes denne KI-økten fungerte godt, selv om oppgaven var mindre omfattende enn de tidligere øktene. Målet var å oppdatere sprintstatusen etter at de aktuelle PR-ene hadde blitt flettet. Jeg godkjente at det ble opprettet en egen, liten PR for dette, og valgte å la den vente på godkjenning fra Haakon eller Henrik, på samme måte som de andre PR-ene. Jeg synes dette var en fornuftig beslutning fordi det er viktig at også mindre endringer følger gruppens etablerte rutiner for kvalitetssikring.

En interessant observasjon var at sprintstatusen ikke hadde blitt oppdatert selv om flere av storyene allerede var ferdig flettet. Dette viser at det kan være et gap mellom det faktiske utviklingsarbeidet og dokumentasjonen av fremdriften. Når flere gruppemedlemmer jobber parallelt med forskjellige oppgaver og pull requests, er det lett at slike administrative oppdateringer blir glemt. Samtidig er det viktig at sprintstatusen gjenspeiler den faktiske situasjonen, slik at alle i gruppen har en felles forståelse av hva som er ferdig og hva som gjenstår.

Claude oppdaterte statusen for 4.2, 4.3, 4.6 og 6.2 til ferdig, og markerte dermed Epic 4 og 6 som fullført. KI oppdaget også at 4.5 fortsatt sto som «review», selv om denne allerede var flettet i PR 84. Jeg synes det var greit at KI tok med 4.5 uten å spørre meg først, siden det var mulig å kontrollere at storyen faktisk var ferdig gjennomført og flettet. Dette var en oppdatering av dokumentasjon, ikke en endring i selve koden eller funksjonaliteten.

Jeg synes denne økten viser at KI kan være nyttig også til oppgaver utenfor selve programmeringen. Det handler ikke bare om å skrive kode eller finne feil, men også om å holde prosjektets dokumentasjon strukturert og oppdatert. Samtidig viser det hvor viktig det er at gruppen har gode rutiner for å oppdatere sprintstatusen når PR-er blir flettet. Dersom dette ikke gjøres fortløpende, kan dokumentasjonen raskt bli utdatert og gi et feilaktig bilde av prosjektets fremdrift.

Alt i alt synes jeg økten var vellykket. KI utførte en avgrenset oppgave, gjorde ingen endringer i koden og bidro til at sprintstatusen samsvarte bedre med det faktiske arbeidet som var gjennomført. Jeg sitter igjen med en forståelse av at god prosjektutvikling ikke bare handler om å implementere funksjonalitet, men også om å sørge for at dokumentasjon og status holdes oppdatert. Dette er et ansvar hele gruppen må ta, selv om KI kan bidra til å gjøre arbeidet enklere.

## Resultat

- Sprintstatusen sier `done` for hele Epic 4 og Epic 6.
