# Issue #106: valgene gruppa tok etter gjennomgangene av Epic 1

| | |
|---|---|
| **Dato** | 2026-12-09 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5), BMAD-skillen `bmad-build` med underagenter for implementering og gjennomgang |
| **Commits / PR** | `95b4705` (koden), `9e16d0c` (planen og testplanen) og denne loggen på branchen `fix/106-valg-etter-epic-1`, [PR #160](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/160) |

## Mål

Gjøre det gruppa ble enige om i issue #106. Der var fire funn fra gjennomgangene av Epic 1 samlet, som Claude hadde avvist eller latt stå:

- **E6:** en norsk side for CSRF-feil
- **Lenketekst:** bare «Registrer deg» er lenke
- **B7:** overskriften «Personvern» i Min konto
- **B9:** sletting av konto krever ikke passordet igjen, og slik blir det

## Viktigste prompts

1. «er issue 106 noe som gruppen skal kommentere på ?» og «ja, legg ut kommentaren»: Claudes forslag per punkt ble lagt ut i #106.
2. «det har svart på #106 issue»: Ole og Henrik sa ja til alle fire.
3. «kva anbefaler du?» og «ja, gå videre med det»: svar på de to spørsmålene i spec-en.

## Hva KI gjorde

- **Kartla koden og skrev spec-en** `spec-gh-106-valg-etter-epic-1.md` med to åpne spørsmål:
  - tekstene og lenken på CSRF-siden
  - om lenken på Registrer skulle få samme retting
- **Rettet utkastet underveis:** Claude hadde først skrevet at utlogging i en annen fane gir CSRF-feil. Django lager en ny CSRF-nøkkel bare ved innlogging (`rotate_token`), så eksemplet og tekstene ble endret til innlogging i en annen fane.
- **Implementerte i en underagent:**
  - `CSRF_FAILURE_VIEW` med `kjerne.views.csrf_feil` og malen `kjerne/csrf_feil.html`, med status 403 og tekstene i `meldinger.py`
  - bare handlingen som lenke på Logg inn og Registrer
  - overskriftsnivået i `personvern.html` som en variabel, slik at Min konto får `<h2>Personvern</h2>` med h3 under, mens personvernsiden beholder h2
  - nye og endrede tester
  - planen: `EXPERIENCE.md`, triagetabellene i spec 1.2, 1.3 og 1.4, og `docs/testplan.md`
- **Gjennomgang med tre lag (Blind Hunter, Edge Case Hunter og Verification Gap):**
  - Fem små funn ble rettet:
    - en test med feil Origin
    - at e-posten ikke står på CSRF-siden
    - en mer robust regex for overskriftene
    - en setning i `EXPERIENCE.md`
    - en rad i testplanen for overskriftene i Min konto
  - Verification Gap påsto at alle årsakstekstene fra Django inneholder «CSRF». Claude sjekket det, og det stemte ikke for tekstene om Origin og Referer.
  - Resten er avvist med begrunnelse i triagetabellen.

## Våre vurderinger og korrigeringer

- **Gruppa:** Ole og Henrik sa ja til alle fire forslagene i #106 (2026-12-09).
- **Haakon:**
  - Han spurte hva Claude anbefalte, og valgte anbefalingen: tekstene som Claude foreslo, lenken «Tilbake til Søknadshjelpen» til `/`, og samme retting av lenken på Registrer.
  - Han spurte om Ole og Henrik måtte godkjenne PR-en når den kom fra et issue de allerede hadde sagt ja til. Svaret var ja, fordi PR-en endrer koden, og arbeidsfordelingen krever én godkjenning.

## Resultat

- #106 lukkes av PR-en.
- Gjenstår:
  - to manuelle sjekker i `docs/testplan.md`: Logg inn i to faner, og overskriftene i Min konto
  - konflikt med #141 i `personvern.html` og testplanen, som løses når den første av dem er flettet
