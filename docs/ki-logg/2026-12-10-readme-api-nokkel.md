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

Ole:

Jeg synes det var fornuftig å oppdatere README-en slik at det kommer tydelig frem hvilke API-nøkler som kreves for å kjøre appen lokalt. Dette er spesielt viktig fordi Bård skal teste applikasjonen og trenger å vite hvordan den skal konfigureres. Jeg synes også det er positivt at ingen API-nøkler ligger i repositoriet, siden dette er viktig for sikkerheten. God dokumentasjon gjør det enklere for andre å teste prosjektet uten å måtte bruke tid på å finne ut av oppsettet selv.

## Resultat

- README sier under «Forutsetninger» hva som trengs for KI-modus.
