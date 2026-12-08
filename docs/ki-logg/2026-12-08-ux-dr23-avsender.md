# UX-DR23: avsenderfeltene som er kuttet

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `docs/ux-dr23-avsender` (issue #117) |

## Mål

UX-DR23 i `epics.md` skal stemme med kuttet av story 7.4 (2026-12-02), slik EXPERIENCE.md og AD-13 allerede gjør.

## Viktigste prompts

1. «ta issue #117 mens du venter» (mens story 5.7 ble bygget)

## Hva KI gjorde

- Claude laget en egen worktree fra `main`, slik at arbeidet med 5.7 på en annen branch ikke ble forstyrret.
- Claude strøk avsenderfeltene i UX-DR23 og la til en merknad om kuttet med lenke til `endringer-tidsplan-2026-12-02.md`, på samme måte som i EXPERIENCE.md.
- Issuen kom fra gjennomgangen av story 7.3, der den ble utsatt fordi feilen fantes før storyen.

## Våre vurderinger og korrigeringer

- Henrik ba om endringen. Teksten er Claudes, og gruppa må se over den i pull requesten.
- UX-DR36 nevner fortsatt `autocomplete` på telefon. Det er ikke endret, fordi kravet gjelder alle skjemaer og ikke bare avsenderen.

## Resultat

- UX-DR23 viser bare de to knappene og sier at avsenderfeltene er kuttet. Issue #117 lukkes når pull requesten er flettet.
