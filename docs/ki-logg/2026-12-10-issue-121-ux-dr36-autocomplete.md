# Issue #121: `autocomplete` i UX-DR36 og EXPERIENCE.md etter kuttet av 7.4

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `1f3e1b5` (dokumentene) og `74294aa` (denne loggen), på branchen `docs/121-ux-dr36-autocomplete`, [PR #180](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/180) |

## Mål

Rette planleggingsdokumentene, som fortsatt sa at feltene for navn og telefon skal ha `autocomplete`. Feltene ble kuttet sammen med story 7.4 2. desember (issue #121).

## Viktigste prompts

1. «start på #121»

## Hva KI gjorde

- Sjekket koden: `autocomplete` finnes bare på e-post og passord i `kontoer/skjemaer.py` (`email`, `new-password` og `current-password`), og `off` på brevteksten i steg 4. Det finnes ingen felt for navn eller telefon.
- Strøk navn og telefon i UX-DR36 i `epics.md` og i «Skjema» under Accessibility Floor i `EXPERIENCE.md`, og la til en merknad om kuttet med lenke til `endringer-tidsplan-2026-12-02.md`. Det er samme mønster som UX-DR23 fikk i PR #119.
- La til et avsnitt i `docs/endringer/endringer-tidsplan-2026-12-02.md` om at UX-DR36 og Accessibility Floor ble rettet etterpå.
- Lot gjennomgangene fra 12. november (`review-tilgjengelighet.md` og `validation-report`) og mockupen av steg 4 stå uendret, fordi de viser hva som ble vurdert den gangen.

## Våre vurderinger og korrigeringer

- Issuen sa at gruppa bør bestemme om navn og telefon skal strykes med en merknad, slik som i UX-DR23. Claude valgte det, og gruppa bekrefter det i pull requesten.

## Resultat

- UX-DR36 og Accessibility Floor stemmer med appen: `autocomplete` på e-post og passord.
