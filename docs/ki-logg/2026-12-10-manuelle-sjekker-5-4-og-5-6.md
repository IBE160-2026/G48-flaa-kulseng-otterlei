# Manuelle sjekker for story 5.4 og 5.6

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `fbac6b2`, `1e4b86d`, `6f47cc9`, `fb0ebbc` og `08248f0` (testplanen) og `27d98e3` (denne loggen), på branchen `test/manuelle-sjekker-5-4-og-5-6`, [PR #183](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/183) |

## Mål

Kjøre de manuelle sjekkene i `docs/testplan.md` for story 5.4 (be om søknad i steg 3) og 5.6 (lage nytt brev). Ingen av de 19 radene var kjørt, og ingen issue fulgte med på dem. Det kom fram i oppryddingen av issuene samme dag.

## Viktigste prompts

1. «ja, sett opp sjekkene for 5.4 og 5.6»
2. Henrik meldte resultatene i grupper, for eksempel «2 ok, 3 ok, 4 ok», og spurte underveis om piltastene og radioknappene.

## Hva KI gjorde

- **Testplanen:** «Hva» og den forventede raden «Egen CV i testmodus» under 5.4 beskrev steg 3 slik det var før story 4.2 og 4.3. Claude rettet dem før sjekkene.
- **Sjekklisten:** Claude satte opp 18 punkter i en rekkefølge som ga minst mulig bytting. Sjekkene ble kjørt i Chrome på den rene klonen fra samme dag, og serveren gikk i Henriks eget terminalvindu.
- **Kontroll av svarene:** Etter hver gruppe sjekket Claude databasen i klonen: hvilke brev som fantes, svarform og tone, analysestatus og nøkkelen i `.env`. Det ble ikke ført inn noe før databasen stemte med det Henrik meldte.
- **Feil i fremgangsmåten:** Claude sa først at annonsen står igjen i steg 2 etter opplasting av en egen CV. Den fylles bare ut for eksempelparene, så «Analyser» ga «Annonsen må ha minst 100 tegn», som er riktig oppførsel. Raden i testplanen sier nå at annonsen må limes inn.

## Våre vurderinger og korrigeringer

- **To ganger stemte ikke databasen med det som ble meldt.** Første gang lå svaret «1–16 ok, 17 og 18 ok» som utkast i chatfeltet på et skjermbilde, kl. 13:12, men databasen hadde ingen brev for den nye brukeren og ingen egen CV. Andre gang var det etter at Henrik hadde lukket inkognitovinduet og logget inn igjen. Den nye analysen hadde ikke fått noe brev ennå, selv om punkt 5 og 3 var meldt som ok. Begge gangene ble punktene kjørt på nytt, og databasen stemte etterpå.
- **Dobbeltklikk:** Henrik telte linjene med `POST /resultat/brev/` i serverloggen. Det var én linje per dobbeltklikk.
- **Tastatur:** Tab nådde radioknappene uten at Tastaturnavigering var slått på i macOS.
- **Skjermleser:** Sjekket med VoiceOver. Raden nevner NVDA eller Skjermleser i Windows, og de er ikke prøvd.

## Resultat

- 18 av 19 rader for 5.4 og 5.6 er ok.
- «KI-modus» under 5.4 er ikke kjørt, fordi den trenger en API-nøkkel. Den henger sammen med SM-1 i KI-modus i #167.
