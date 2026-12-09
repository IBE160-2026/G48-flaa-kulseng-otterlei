# Fletting av Epic 2 etter story 5.3, og av #124 og #107

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `d31e565`, `74229c5`, `ed6d81c` og `7ee92fc` (fletting av `main` gjennom 2.2–2.5), PR #123, #128, #132 og #134, `7819251` (#124), `b7da282` og `5252d3a` (#107), og commitene på branchen `docs/fletting-epic-2` (PR #140) |

## Mål

Flette story 2.2–2.5 inn i `main` etter at Henriks story 5.3 (#111) var flettet, og tilpasse 2.2 til `siste_steg` fra 5.3 (issue #125). I samme økt ble også #124 (Ole tar story 3.1) og #107 (de manuelle sjekkene for Epic 1) flettet.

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
- Kjørte hele testsuiten på 2.2 (1061 bestått), 2.4 (1146) og 2.5 (1175), hver med 1 hoppet over og 2 xfail. På 2.3 ble bare testene for `analyse`, `dokumenter`, `kjerne`, `kontoer` og `eksport` kjørt (576 bestått). `makemigrations --check` ga ingen endringer. CI var grønn i hver PR. For #132 og #134 kjørte CI mens base var den forrige story-branchen, og byttet av base til `main` startet ikke CI på nytt.
- Flettet #123, #128, #132 og #134 til `main`, satt 2.2–2.5 og Epic 2 til `done` i sprintstatusen, lukket #125 og kommenterte #110.
- Flettet `main` inn i #107 (`b7da282`). Teksten i testplanen fra `main` ble beholdt, med dato, hvem og resultat fra sjekkene til Haakon. Henrik hadde godkjent, og #107 ble flettet (`5252d3a`). Da lukket issue #105 seg.

## Våre vurderinger og korrigeringer

- Haakon bestemte at én godkjenning fra Ole eller Henrik holder, og at Claude kan flette PR-ene hans når det ikke skaper problemer.
- **Feil underveis:** Claude flettet #123 med `--delete-branch`. Da ble base-branchen til #128 slettet, og GitHub lukket #128 i stedet for å flytte den til `main`. Claude la branchen tilbake, åpnet #128 igjen og byttet base til `main`. Henriks godkjenning sto fortsatt. For #132 og #134 ble base byttet før branchen ble slettet.
- #110 ble stående åpen til story 3.3 var flettet. Begrunnelsen som sto her først, at punktet ikke sto noe annet sted, var feil: det står i `epics.md` under story 3.3. Rettet etter Henriks gjennomgang av #140. #110 ble lukket 2026-12-09, da #144 og #147 var flettet.
- **Konfliktløsningen ble ikke gått gjennom av gruppa:** Henrik godkjente #123, #128, #132 og #134 mellom 18:15 og 20:45. Flettingen av `main` inn i kjeden (23:11–23:36) endret koden etterpå: `start` på `/` og eksempelknappene ble lagt inn i viewene og URL-ene fra 5.3, og testene ble skrevet om. Ingen i gruppa så de endringene før flettingen. Da Henrik spurte 2026-12-09, husket Haakon ikke hva konfliktløsningene var, så han gikk ikke gjennom dem selv. Det som ble sjekket før flettingen, var testene, lokalt og på GitHub. Etter Henriks gjennomgang ba Haakon Claude finne ut hva konfliktløsningene var. Claude leste de fire flettecommitene med `git show --remerge-diff` og skrev en oppsummering, som Haakon leste og var enig i (2026-12-09):
  - **2.2 (`d31e565`):** Begge sider hadde laget `siste_steg` med samme regel, og versjonen fra 5.3 ble beholdt. `start` (`/`) fra 2.2 ble lagt inn i viewene og URL-ene fra 5.3. En dobbel `include` av URL-ene til `analyse` i `config/urls.py` ble fjernet. Testene fra 2.2 som overlappet testene fra 5.3, ble fjernet, og fire tester som 5.3 ikke hadde, ble skrevet om til hjelpefunksjonene fra 5.3.
  - **2.3 (`74229c5`):** Testene for retting av CV-teksten ble skrevet om til hjelpefunksjonene fra 5.3. Det de sjekker, er det samme.
  - **2.4 (`ed6d81c`):** `eksempelpar_i_testmodus` og `bruk_eksempelpar` ble lagt inn i tjenestene fra 5.3 uendret, med URL-en `/eksempel/<par>/`. Viewet kaller dem gjennom `tjenester`.
  - **2.5 (`7ee92fc`):** Bare dokumenter.
  - Ingenting gikk tapt, og hva koden gjør, ble ikke endret. Gjennomgangen kom etter flettingen, ikke før.
- **Hvem som fletter:** Henrik påpekte i gjennomgangen av #140 at regelen om at Claude fletter Haakons PR-er når én har godkjent, bare ligger i minnet til Haakons Claude. `CLAUDE.md` sier at Claude bare fletter når den blir bedt om det. Gruppa tar stilling til om regelen skal inn i `CLAUDE.md`.

## Resultat

- Epic 2 er flettet til `main` (`ca203f6`), og sprintstatusen sier `done` for 2.2–2.5 og Epic 2.
- Issue #125 er lukket.
- **Gjenstår:**
  - De manuelle sjekkene for 2.2–2.5 (#122, #127, #130 og #133).
  - Personverntekst og testplanen etter sletting (#103) kan sjekkes nå som 2.2 og 2.5 er i `main`.
  - Fire valg fra gjennomgangene av Epic 1 (#106).
  - `Analyse.sprak` og migreringen i story 3.3 (#110). Lukket 2026-12-09.
  - 405 etter innlogging til en adresse som bare godtar `POST` (#131).
  - Om fletteregelen skal inn i `CLAUDE.md` (Henriks gjennomgang av #140).
