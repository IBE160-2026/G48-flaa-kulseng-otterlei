# Sjekk av appen mot briefen og README

## 2026-12-14 kl. 11:39 — HaakonRO

### Oppgave
Haakon ba Claude sjekke at den ferdige appen gjør det product brief og README lover, og at sensor lett kan kjøre appen etter README. Etterpå ba han om at README skal si hvor lenge testene tar.

### Plan
- Klone repoet til en tom mappe i scratchpad og følge README på Windows (`venv`, `pip install`, `lag_env.py`, `migrate`, `check`, `pytest`).
- Gå gjennom kjerneflyten for A, B og C med Djangos testklient og se etter tekstene README nevner. Prøve egen CV og CV A med annen annonse.
- Sammenligne løftene i briefen med koden: kryptering, sletting, nøkkelord i kode, eksport og omformuleringer.
- Legge setningen om testtiden inn i README på en egen branch, med KI-logg og pull request.

### Resultat
- Prøvekjøringen etter README gikk uten feil. `pytest` ga 1467 bestått, 1 hoppet over og 2 forventet feilet, på 13 minutter (Python 3.14). Siste kjøring på GitHub for `main` var grønn.
- Kjerneflyten for A, B og C, eksport, kryptering av CV-en og sletting av kontoen stemte med README og briefen. Begge unntakene i README oppførte seg som beskrevet.
- Fant ingen avvik. Tre merknader: ingen av eksempelparene gir omformuleringer (allerede beskrevet i KI-loggen for 4.6 og i testplanen), hilsenen er lik for begge tonene fordi prompten bestemmer den, og README sa ikke hvor lenge testene tar.
- Branch `docs/readme-testtid`: f4cd35d (setningen i «Kjøre testene») og aee16a6 (KI-logg `docs/ki-logg/2026-12-14-readme-testtid.md` og linjen i tabellen). PR #202: https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/202
- Ikke sjekket: klikk i nettleseren, macOS/Linux og KI-modus.
- Haakon ga vurderingen til KI-logginnlegget i to svar, og Claude skrev den inn (d2e7d39).
- Gjennomgang av Oles PR #201 (13 skjermbilder til refleksjonsrapporten): alle bildene sett, bare oppdiktede data og ingen nettleserfaner eller oppgavelinje. Haakon godkjente PR-en uten kommentar. Den legger til en linje nederst i KI-loggtabellen, akkurat som #202, så den som flettes sist, får en enkel konflikt.
- Ole godkjente #202. #201 ble flettet først, så Claude flettet `main` inn i `docs/readme-testtid` og beholdt begge radene i KI-loggtabellen, med Oles rad først (684200b). #202 kan flettes igjen, og testene kjører på nytt.

### Åpne punkter
- Ingen. Haakon ga vurderingen sin i to svar (fristen er nær, sjekken var nyttig og setningen godtas), og Claude skrev den inn i KI-logginnlegget.
