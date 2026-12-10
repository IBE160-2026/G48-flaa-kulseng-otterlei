# Issue #167: Gap-analysen i kjerneflyten

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5), BMAD-skillen `bmad-build` med underagenter |
| **Commits / PR** | `32667f9` (testene og README) og `53b3ea4` (spec-en, testplanen og denne loggen), på branchen `test/167-gap-analyse-i-kjerneflyten`, [PR #179](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/179) |

## Mål

Gjøre ferdig det story 5.8 måtte utsette til gap-analysen (story 4.2, #154) var flettet: testene for kjerneflyten, «Prøv kjerneflyten» i README og testplanen skal ta med gap-analysen i steg 3 (issue #167).

## Viktigste prompts

1. «start på #167»
2. Svar på to spørsmål før spec-en ble godkjent: README skal også nevne KI-forklaringen og CV-forslagene i steg 3, og `bmad-build` kan bruke underagenter.
3. «godkjenn og fortsett»

## Hva KI gjorde

- **Spec:** [spec-gh-167-gap-analyse-i-kjerneflyten.md](../../_bmad-output/implementation-artifacts/spec-gh-167-gap-analyse-i-kjerneflyten.md). Claude fant at steg 3 for eksempel A nå også viser KI-forklaringen (4.6) og knappen «Vis forslag til CV-en» (6.2), og spurte om README skulle nevne dem.
- **Testene:** En underagent la `sjekk_gap_analyse` til i `app/analyse/tests/test_kjerneflyt.py`. Begge flytene sjekker nå kortet «Krav i annonsen», «2 av 4 krav dekket», rekkefølgen, statusen og begrunnelsen for hvert krav mot `gap_analyse__nb.json`, og at kravene som matcher og mangler, er de samme som i fasiten.
- **README og testplanen:** Punkt 4 i «Prøv kjerneflyten» beskriver gap-analysen, forklaringen og CV-forslagene. Setningen «Gap-analysen i steg 3 kommer med story 4.2» er fjernet. Avsnittet om en annen CV og om CV-en til A med en annen annonse beskrev det appen gjorde før 4.2 og 4.3, og er rettet.
- **Gjennomgang:** Tre underagenter (Blind Hunter, Edge Case Hunter og Verification Gap) gikk gjennom diffen. Det ga 12 funn. Claude sjekket hvert funn mot koden, og tabellen står i spec-en.
  - **6 rettet,** blant dem: testen kunne ikke skille gap-kortet fra kortet med testmodusmeldingen, som har samme overskrift, og KI-varselet kom også fra forklaringen, så sjekken av det sa ingenting om gap-analysen.
  - **6 avvist.**
- **Sjekket at testen kan feile:** Underagenten skjulte gap-kortet i malen en kort stund, og begge flyttestene feilet med meldingen om kortet.

## Våre vurderinger og korrigeringer

- **Henrik bestemte** at README også skal nevne KI-forklaringen og CV-forslagene i steg 3, med én setning hver, og at testene bare endres for gap-analysen.
- **Henrik godkjente spec-en** uten endringer.
- **Disse valgene er Claudes, og gruppa bør se på dem:**
  - Rettingen av avsnittet om en annen CV og om CV-en til A med en annen annonse i README. Det første var i spec-en. Det andre fant underagenten, og to tester bekrefter det (`test_lag_soknad.py` og `test_gap_analyse.py`).
  - Hvilke funn fra gjennomgangen som ble rettet eller avvist.

## Resultat

- Begge flyttestene sjekker gap-analysen i steg 3.
- `pytest` fra `app/`: 1468 bestått og 2 xfail.
- **Prøvekjøring på en ren klone (2026-12-10):** Claude klonet repoet fra GitHub til en ny mappe og fulgte bare «Installere og starte» i README (macOS, Python 3.12.5), og alle kommandoene virket. Henriks første gjennomgang i nettleseren nådde ikke serveren i klonen: loggen og databasen var tomme, så Claude førte ikke inn noe. Henrik startet serveren selv i et eget terminalvindu og gikk gjennom «Prøv kjerneflyten», og alt stemte med README. Databasen i klonen bekreftet flyten. Raden «Flyten i nettleseren etter README» er ført inn som ok.
- **Gjenstår (issue #167):** SM-1 i KI-modus, som Henrik kjører med API-nøkkelen.
