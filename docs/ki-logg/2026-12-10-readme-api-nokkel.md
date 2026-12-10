# README: hvilken nøkkel KI-modus trenger

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `docs/readme-api-nokkel` |

## Mål

Gjøre det tydelig under «Forutsetninger» i README hvilken nøkkel sensor trenger for KI-modus. Der sto bare at ingen API-nøkkel trengs, som gjelder testmodus.

## Viktigste prompts

Claude foreslo én linje om nøkkelen under «Forutsetninger», og Ole svarte «ja».

## Hva KI gjorde

- Sjekket at README allerede sier at appen bare trenger `ANTHROPIC_API_KEY`, og at den kan kjøres uten nøkkel i testmodus.
- La til én linje under «Forutsetninger»: KI-modus trenger bare `ANTHROPIC_API_KEY` fra Claude Console, de andre nøklene lages av `lag_env.py`, og modellen står i `KI_MODELL` og kan byttes. Linjen lenker til «Testmodus og KI-modus».

## Våre vurderinger og korrigeringer

<!-- Fylles ut av gruppa. -->

## Resultat

- README sier under «Forutsetninger» hva som trengs for KI-modus.
