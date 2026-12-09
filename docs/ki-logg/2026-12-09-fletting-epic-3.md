# Fletting av story 3.2 og 3.3

| | |
|---|---|
| **Dato** | 2026-12-09 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `93e5d5c` og `a292d01` (nye nummer på loggene), PR #144 (`17ecac2`) og #147 (`c948429`), og commitene på branchen `docs/sprintstatus-epic-3` |

## Mål

Få med alt fra issuene og de andre pull requestene før story 3.2 og 3.3 ble flettet, flette dem i rekkefølge og sette Epic 3 til `done` i sprintstatusen.

## Viktigste prompts

- «har vi fått med oss alt vi trenger fra issues og andre pull request?»
- Henriks siste kommentar på #147, limt inn av Haakon: rettingen av `hent_brev` løser issue #150, og #147 flettes etter #144.
- «ja, rett numrene først og flett etter»
- «rett den til done i sprint status»

## Hva KI gjorde

- Gikk gjennom de åpne issuene og pull requestene. Claude fant:
  - Henriks nye issue #150 om `hent_brev`, som allerede var rettet i #147.
  - At sesjonsloggene for 3.2 og 3.3 hadde de samme numrene (`981` og `980`) som loggene i #140 og #141.
  - Hvilke filer som ville gi konflikter med #140, #141, #143 og #151. Alle er dokumenter.
- Ga loggene for 3.2 og 3.3 nummer `979` og `978`, og rettet lenkene i loggen og i issuene #145, #146, #148 og #152.
- Ventet på grønne tester på GitHub og flettet #144, byttet basen til #147 til `main` og flettet #147. Henrik hadde godkjent begge.
- Lukket #110 og #150, og ga Ole beskjed i #97 om at 6.2 ikke lenger venter på 3.3.
- Satte 3.2, 3.3 og Epic 3 til `done` i sprintstatusen.

## Våre vurderinger og korrigeringer

- Haakon bestemte at numrene på loggene skulle rettes før flettingen, etter Claudes anbefaling.
- **Feil underveis:** Den første flettekommandoen for #144 feilet, fordi `--match-head-commit` trenger hele commit-hashen. Kommandoen etter, som byttet basen til #147 til `main`, ble likevel kjørt. #147 sto dermed mot `main` en kort stund før #144 var flettet. Claude flettet #144 med en gang etterpå, så det gjorde ingen skade.
- Epic 3 er satt til `done` fordi alle tre storyene (3.1–3.3) er flettet. Retrospektivet står fortsatt som `optional`.

## Resultat

- Story 3.2 og 3.3 er i `main`, og sprintstatusen sier `done` for begge og for Epic 3.
- **Gjenstår:**
  - De manuelle sjekkene for steg 2 og 3 (#145, #148).
  - Personvernlenken i steg 2 (#152).
  - Konfliktene i `docs/ki-logg/README.md` i #140, #141, #143 og #151. #140 får også en konflikt i sprintstatusen.
