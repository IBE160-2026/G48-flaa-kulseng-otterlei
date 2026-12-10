# Issue #185: oppsettet for story 7.1–7.3, og Epic 7 ferdig i sprintstatusen

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `6b70d22` (testplanen), `8c767c5`, `d20e3f4` og `83aface` (sprintstatusen), på branchen `docs/185-oppsett-7-1-og-epic-7`, [PR #187](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/187) |

## Mål

- Rette «Oppsett» for story 7.1 i testplanen. Der står det fortsatt at brevet må lages i Django-skallet, selv om story 5.4 er flettet og brevet kan lages i appen (issue #185).
- Sette Epic 7 til `done` i sprintstatusen, fordi 7.1–7.3 er ferdige og 7.4 er kuttet.

## Viktigste prompts

1. «hva er neste nå?»
2. «ja, ta #185 og sprintstatusen i én PR»
3. «ja, rett epic-5-kommentaren i #187»
4. «ja, lag et issue for raden»

## Hva KI gjorde

- Sjekket det lagrede brevet for eksempel A i `app/testdata/eksempler/A/svar/` før endringen. Fullt utkast har fem avsnitt med æ, ø og å, og slutter med «Med vennlig hilsen» og navnet på hver sin linje. Kun forslag har sju punkter med æ, ø og å. Brevet fra appen dekker dermed det sjekkene for 7.2 og 7.3 trenger, og skallet behøves ikke der heller.
- Skrev om «Oppsett» for 7.1: brevet lages med «Lag søknad» i steg 3 (story 5.4), og kun forslag med «Lag nytt brev» i steg 4 (story 5.6). Koden for skallet er fjernet.
- La til en merknad om at sjekkene med dato 8. og 9. desember er kjørt med det korte brevet fra skallet, så resultatene i tabellen fortsatt kan forstås.
- Skrev om «Oppsett» for 7.2, så det viser til brevet for eksempel A i stedet for å lage et brev i skallet. «Oppsett» for 7.3 viser til 7.2 og er uendret.
- Satte `epic-7` til `done` i `sprint-status.yaml`, med en kommentar om at 7.4 er kuttet og at NVDA-sjekken i #142 gjenstår.
- Rettet kommentaren for `epic-5`, som sa at gap-analysen i kjerneflyten venter på #154 (#167). #167 ble lukket 2026-12-10 etter #179 og #181. Kommentaren sier nå at raden «KI-modus» under 5.4 i testplanen ikke er kjørt. Det fantes ikke noe åpent issue for den raden, så Claude laget #189 etter Henriks ja, og kommentaren viser til det.

## Våre vurderinger og korrigeringer

- Henrik valgte å ta #185 og sprintstatusen for Epic 7 i én pull request.
- Henrik ba om at kommentaren for `epic-5` også ble rettet i samme pull request.
- Claude valgte å ta 7.2 med, fordi «Oppsett» der også laget brevet i skallet. Issuen ba om at 7.2 og 7.3 ble sjekket samtidig. Gruppa bekrefter det i pull requesten.

## Resultat

- «Oppsett» for 7.1 og 7.2 lager brevet i appen. 5.3 og 5.5 viser til 7.1 og følger med.
- Epic 7 står som `done` i sprintstatusen, og kommentaren for Epic 5 stemmer med issuene.
- **Gjenstår:** «Oppsett» for story 5.7 lager også brevet i skallet, og sier at `/cv/` gir 404 før story 2.2. Det er ikke rettet her.
