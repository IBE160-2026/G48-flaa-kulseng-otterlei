# Epic 1: rettinger etter gjennomgangen fra Ole

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `faf34c8`, `fe200e5` (#100), `2ca27d1` (#101), `6159403` (#102), `596cf91`, `1fe3067`, `0bbd3ca` og commiten med dette innlegget (#104) |

## Mål

Rette alle funnene Ole skrev i gjennomgangene av PR #100–#102 og #104, og svare ham i PR-ene. Ole godkjente #100–#102 og ba om endringer i #104.

## Viktigste prompts

1. «har de kommentert ?'»
2. «ja, rett alt og svar ole»

## Hva KI gjorde

- **Fant kommentarene:** Claude hentet gjennomgangene med `gh pr view`. Det var 13 funn, to av dem blokkerende i #104.
- **Retting på riktig branch:** Claude rettet hvert funn på branchen der koden kom inn, og flettet endringene videre: 1.1 → 1.2 → 1.3 → 1.4. Testen av Min konto ga én konflikt ved flettingen til 1.4. Claude beholdt versjonen fra 1.4, som allerede gjorde det Ole ba om.
- **Rettingene:**
  - **#100:**
    - Passordregelen i `AUTH_PASSWORD_VALIDATORS` teller nå uten mellomrom (`kontoer/validering.py`), så `createsuperuser` følger samme regel som registreringen.
    - Lenken til personvern åpnes i ny fane.
  - **#101:** Mellomvaren for utløpt økt fanger også en økt som ikke kan dekodes, og gir ingen melding når brukeren selv trykker «Logg ut».
  - **#102:** To tester er strammet inn.
  - **#104:**
    - Bekreftelsen kan ikke sendes to ganger (`data-en-gang` i `skjema.js`), og en ny `POST` med død økt gir ingen melding om utløpt økt.
    - `PUT` gir 405 også uten innlogging.
    - SQLite bruker `transaction_mode: IMMEDIATE`.
    - Spec-en er oppdatert.
  - **Sesjonsloggen:** De åpne punktene er gjort om til issues: #105 (manuelle sjekker) og #106 (valg for gruppa).
- **Kontroll:** Claude sjekket at de nye testene for mellomvaren og for dobbel innsending feiler uten rettingen, ved å fjerne rettingen midlertidig (mutasjon).
- **Testene:** 393 bestått og 1 hoppet over på 1.4-branchen.

## Våre vurderinger og korrigeringer

- **Ole** gikk gjennom alle fire PR-ene og fant funnene.
- **Haakon** ba Claude rette alt, også de små funnene som ikke blokkerte.
- **Rettet etter Oles gjennomgang:** To av funnene, B8 i 1.1 og E2 i 1.2, var avvist av Claude i KI-gjennomgangen. Etter Oles gjennomgang er de rettet.
- **Ikke endret:** Ole pekte på at spec-en for 1.1 er `done` mens sprintstatus er `review`. Claude endret ikke det, fordi spec-en er ferdig når storyen er bygget, og sprintstatus står på `review` til PR-en er flettet.
- **Fletting:** Haakon fletter PR-ene når Ole og Henrik har sett over.

## Resultat

- Alle funnene fra Ole er rettet eller besvart. Hver PR har fått et svar.
- **Gjenstår:**
  - Henriks gjennomgang.
  - Issue #105: de manuelle sjekkene.
  - Issue #106: valgene for gruppa.
  - Issue #103: personverntekst.
