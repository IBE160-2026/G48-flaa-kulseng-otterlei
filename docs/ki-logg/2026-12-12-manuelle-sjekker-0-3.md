# Manuelle sjekker for KI-knappen i story 0.3

| | |
|---|---|
| **Dato** | 2026-12-12 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `acf0f85` (testplanen) og `448811b` (denne loggen), [PR #199](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/199) |

## Mål

Kjøre de tre radene under story 0.3 i `docs/testplan.md` som sto som «Venter på første side med KI-knapp/skjema»: «Venteknappen», «Dobbeltklikk stoppes» og «`aria-live`». Story 0.3 er Henriks, og knappen «Analyser» i steg 2 finnes nå. Haakon holdt radene utenfor sine sjekker i PR #197 av den grunnen.

## Viktigste prompts

1. «hva gjenstår nå før fristen?» Claude listet blant annet de tre radene.
2. «ja, start med radene for 0.3»
3. Svarene underveis, med skjermbilder fra Chrome: «den viste Jobber … med hjul, fargene var like» og «den leste Jobber … Dette tar vanligvis 10–30 sekunder».

## Hva KI gjorde

- **Oppsett:** Claude laget branchen fra `main` (`df689b6`), installerte pakkene, kjørte `migrate` og `check` og startet appen i testmodus (tom API-nøkkel). Serveren ble stoppet etterpå.
- **Koden først:** Claude leste `static/js/skjema.js` og malene med `data-ki`, for å vite hva knappen skal gjøre: `aria-disabled` i stedet for `disabled`, «Jobber …» med indikatoren, meldingen i `#statusmelding` og sperren mot ny innsending.
- **Venteknappen:** I testmodus svarer appen nesten med en gang. Claude foreslo å bremse nettverket til 3G og skrev en snutt for konsollen som logger teksten, `aria-disabled`, indikatoren og fargene på knappen før og etter trykket. «Keep log» måtte krysses av både i konsollen og i Network, og Claude forklarte hvor de står etter at Henrik spurte.
- **Dobbeltklikk:** Filteret `method:POST` i Network viste én forespørsel. Claude sjekket også serverloggen, som hadde én `POST /analyse/` for dobbeltklikket.
- **`aria-live`:** Med 3G tok det omtrent 2 sekunder før steg 3 ble lastet. Claude foreslo en egen profil for throttling med 10 sekunders forsinkelse, så VoiceOver ikke ble avbrutt av den nye siden. Serverloggen viste 10 sekunder mellom `POST` og steg 3.
- **Testplanen:** Claude førte inn de tre radene og rettet avsnittet over tabellen, som fortsatt sa at sjekkene venter på steg 2.

## Våre vurderinger og korrigeringer

- Henrik syntes snutten for konsollen var nyttig. Den viste `aria-disabled`, indikatoren og fargene som tall før og etter trykket, i stedet for at det bare ble vurdert med øynene.
- Henrik vurderte alle tre radene som bestått.

## Resultat

- Alle tre radene er bestått i Chrome 158 på macOS 27.2.1. `aria-live` er sjekket med VoiceOver.
- Safari, Firefox og NVDA er ikke prøvd for disse radene.
