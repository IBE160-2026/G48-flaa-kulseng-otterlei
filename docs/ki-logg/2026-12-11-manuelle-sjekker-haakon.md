# Manuelle sjekker for Haakons stories (Epic 1, 2 og 3)

| | |
|---|---|
| **Dato** | 2026-12-11 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `587ebe0`, `ac2b1b0`, `9434bcf`, `5dda5bc` og `bc5c131` (testplanen og denne loggen), på branchen `docs/manuelle-sjekker-haakon`, [PR #197](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/197) |

## Mål

Ole sa at Haakon hadde manuelle sjekker igjen for sine egne stories. Målet var å kjøre alle radene som stod som «ikke kjørt» i `docs/testplan.md` for story 1.1–1.3, 2.2–2.5, 3.2 og 3.3 i en ekte nettleser og føre inn resultatene (issue #122, #127, #130, #133, #145, #148 og #161).

## Viktigste prompts

1. «ole sier at eg har en del manuelle sjekker som eg må gå gjennom som er over mine deler. kan vi starte med det?»
2. Svarene på hver runde, for eksempel «1: ok, 2: ok, 3:ok, 4:overskriftene ser ut til å ver like store. … 13: hvordan skal eg sjekke dette?»
3. «ja vi kan lage den, eg brukte google chrome» (om issuen for h3)

## Hva KI gjorde

- **Oversikten:** Claude fant de åpne issuene med etiketten «manuell sjekk gjenstår» og talte radene i testplanen. Det var 62 rader for Haakons stories, i tillegg til én rad under 0.3 («Fokus til feiloppsummeringen»), som kunne kjøres sammen med 2.2. Sjekkene under 0.3 som venter på KI-knappen, hører til Henriks story og ble holdt utenfor.
- **Oppsett:** Claude installerte pakkene, kjørte `migrate` og `check` og startet appen etter README.
- **Testfiler:** Claude laget oppdiktede filer for sjekkene som trenger dem: en TXT på 6,6 MB, en TXT i UTF-16 LE, en PDF med én tom side, en falsk `.docx` og en tekst på 31 000 tegn. Claude kontrollerte også at annonsen til «Ingen nøkkelord» gir null treff i `finn_nokkelord`. Filene ligger ikke i repoet.
- **Runder:** Sjekkene ble delt i fire runder: Epic 1 og 2.2, 2.3 og 2.4, 2.5, 3.2 og 3.3, og til slutt KI-modus, krypteringsnøkkelen og skjermleseren. Claude førte inn resultatene etter hver runde.
- **Overskriftene i Min konto:** Haakon så at overskriftene var like store. Claude hentet Min konto fra appen og listet overskriftene. Nivåene var riktige (h2 «Personvern», fem h3, og h2 for de to slettingene), men `komponenter.css` har ingen stil for h3. Nettleserens standard gir da h3 omtrent samme størrelse som h2 (18 px).
- **Databasen:** For «Analyse, brev og CV-forbedring» og «Dokumenter som ikke kan leses» sjekket Claude databasen og serverloggen etter at Haakon var ferdig. Kontoen fantes fortsatt, uten CV, analyse og brev.
- **`.env`:** For KI-modus satte Claude `TESTMODUS=false` og den oppdiktede nøkkelen `sk-ant-oppdiktet`. For «Dokumenter som ikke kan leses» byttet Claude `KRYPTERINGSNOKKEL`. Claude tok en kopi av `.env` først og la den tilbake etterpå, og sjekket at CV-en som var igjen, kunne leses med den riktige nøkkelen.

## Våre vurderinger og korrigeringer

- **Sjekkene:** Haakon kjørte sjekkene selv i Chrome og vurderte resultatet. Claude førte inn det Haakon svarte.
- **h3:** Haakon ville ha en issue for at h3 er like stor som h2 (issue #196). Claude foreslo å rette stilen i en egen PR. Det er ikke avgjort ennå.
- **«Last opp ny» (2.3):** Haakon svarte først «klarer ikkje åpne eksempelet». Claude spurte hva som ikke virket, og Haakon svarte at sjekken virket, men at han var usikker på hva Claude mente. Raden ble ført inn som ok.
- **Sjekk 20 i runde 3:** Haakon svarte «20, 21:ja». Claude førte inn begge som ok og spurte, og Haakon bekreftet at 20 var ok.
- **Overlapp med Oles PR #195:** Etter at PR-en var laget, fant Claude at Ole hadde kjørt fem av de samme radene i Safari i PR #195: de fire i Epic 1 og «Fokus til feiloppsummeringen» under 0.3. Ole fant også at «Forventet» for 0.3 var feil. Feilen for filtype gir ingen lenke i «Noe må rettes», fordi den ikke hører til et felt. Claude hadde ikke sjekket «Forventet» og ba Haakon se etter lenken, og Haakon svarte ja. Den delen av svaret stemmer ikke med appen. Haakon valgte Claudes forslag: #195 flettes først, så beholdes Oles resultater i Safari for de fem radene, og Haakons resultater i Chrome legges til. For 0.3 føres Haakon bare for fokuset til «Noe må rettes».
- **Gjennomgangen fra Henrik og Ole (13. desember):** Haakon ba Claude se over kommentarene på PR-ene. Claude flettet `main` inn etter at #195 var flettet, og løste konfliktene slik Henrik og Ole ba om: i de fem radene står Oles «Forventet» og resultater i Safari, og Haakons resultater i Chrome er lagt til. For 0.3 står Haakon bare for at boksen får fokus. I `docs/ki-logg/README.md` er begge radene beholdt. Claude rettet også det Henrik nevnte som småting: kommentaren for `epic-2` i `sprint-status.yaml` viser ikke lenger til issuene denne PR-en lukker. Haakon ville sjekke på nytt at boksen fikk fokus i 0.3. Claude startet appen og laget en oppdiktet `.docx`, og Haakon kjørte sjekken i Chrome: «fekk "noe må rettes" "bare pdf og txt kan lastes opp" med synlig fokusering rundt, trykte TAB og fokuset gjegg videre til "choose file"». Raden ble ført inn som bestått.
- **Skjermleseren (3.3):** Haakon svarte «okey alt ser bra ut», og etterpå at han hadde brukt Skjermleser i Windows.

## Resultat

- 62 rader for Haakons stories og raden «Fokus til feiloppsummeringen» under 0.3 er kjørt og ok, og er ført inn i `docs/testplan.md`.
- Ett funn: h3 har ingen egen stil (issue #196).
- Issue #122, #127, #130, #133, #145, #148 og #161 lukkes når PR-en er flettet.
