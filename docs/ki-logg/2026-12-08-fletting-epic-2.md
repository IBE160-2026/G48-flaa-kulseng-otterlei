# Fletting av Epic 2 etter story 5.3

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `d31e565`, `74229c5`, `ed6d81c` og `7ee92fc` (fletting av `main` gjennom 2.2–2.5), PR #123, #128, #132 og #134, og commitene på branchen `docs/fletting-epic-2` |

## Mål

Flette story 2.2–2.5 inn i `main` etter at Henriks story 5.3 (#111) var flettet, og tilpasse 2.2 til `siste_steg` fra 5.3 (issue #125).

## Viktigste prompts

- «er det noen issues eg kan lukke? eksempel: de som handler om epic 1?»
- «eg trenger ikkje godkjenning fra begge for hver pull request så dersom det er noen som er godkjent av en av de kan de flettes om det ikkje skaper problemer»
- «sjekk om det er kommentert»
- «ja gjør det» (svar på Claudes plan for å tilpasse #123, flette videre gjennom 2.3–2.5 og flette dem i rekkefølge)

## Hva KI gjorde

- Sjekket issuene for Epic 1 (#103, #105 og #106). Ingen kunne lukkes ennå: #105 lukkes av #107, #103 venter på at Epic 2 er flettet, og #106 venter på at gruppa tar stilling til fire punkter.
- Fant at Henrik hadde godkjent 2.2–2.5, at Ole hadde godkjent #124, og at #107 manglet gjennomgang. Flettet #124 etter Haakons beskjed om at én godkjenning holder.
- Flettet `main` inn i 2.2. Begge hadde laget `analyse.tjenester.siste_steg` med samme regel. Claude beholdt versjonen fra 5.3 med `sti_til_siste_steg`, la `start` på `/` inn i viewene og URL-ene fra 5.3, og flyttet testene fra 2.2 som 5.3 ikke hadde, inn i `analyse/tests/test_tjenester.py`.
- Fant konfliktmarkører i `deferred-work.md` på `main`, som lå igjen etter flettingen av 7.3. Claude fjernet dem og beholdt alle punktene fra begge sider.
- Flettet videre inn i 2.3 (testene for `lagre_cv_tekst` og `har_analyse` skrevet om til hjelpefunksjonene fra 5.3), 2.4 (eksempelknappene lagt inn i tjenestene, viewene og URL-ene fra 5.3) og 2.5 (bare dokumentkonflikter).
- Kjørte hele testsuiten på 2.2 (1061 bestått), 2.4 (1146) og 2.5 (1175), hver med 1 hoppet over og de 2 kjente avvikene. På 2.3 ble bare testene for `analyse`, `dokumenter`, `kjerne`, `kontoer` og `eksport` kjørt (576 bestått). `makemigrations --check` ga ingen endringer. CI var grønn før hver fletting.
- Flettet #123, #128, #132 og #134 til `main`, satt 2.2–2.5 og Epic 2 til `done` i sprintstatusen, lukket #125 og kommenterte #110.

## Våre vurderinger og korrigeringer

- Haakon bestemte at én godkjenning fra Ole eller Henrik holder, og at Claude kan flette PR-ene hans når det ikke skaper problemer.
- **Feil underveis:** Claude flettet #123 med `--delete-branch`. Da ble base-branchen til #128 slettet, og GitHub lukket #128 i stedet for å flytte den til `main`. Claude la branchen tilbake, åpnet #128 igjen og byttet base til `main`. Henriks godkjenning sto fortsatt. For #132 og #134 ble base byttet før branchen ble slettet.
- #110 er ikke lukket, fordi punkt 2 (`Analyse.sprak` og migreringen i story 3.3) ikke står noe annet sted.

## Resultat

- Epic 2 er flettet til `main` (`ca203f6`), og sprintstatusen sier `done` for 2.2–2.5 og Epic 2.
- Issue #125 er lukket.
- **Gjenstår:**
  - De manuelle sjekkene for 2.2–2.5 (#122, #127, #130 og #133).
  - #107 (de manuelle sjekkene for Epic 1) trenger en gjennomgang.
  - Personverntekst og testplanen etter sletting (#103) kan sjekkes nå som 2.2 og 2.5 er i `main`.
