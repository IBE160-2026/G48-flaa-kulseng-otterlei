# Sjekk av appen mot briefen og README, og hvor lenge testene tar

| | |
|---|---|
| **Dato** | 2026-12-14 |
| **Hvem** | Haakon |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Pull request for branchen `docs/readme-testtid` |

## Mål

Sjekke at den ferdige appen gjør det product brief og README lover, og at sensor kan kjøre appen bare ved å følge README.

## Viktigste prompts

- «kan du sjekke om at appen stemmer med det vi har lovet i brief og at den stemmer med Read.md osv»
- «ja, legg det til i README» (svar på forslaget om å skrive hvor lenge testene tar)

## Hva KI gjorde

- Klonet repoet til en tom mappe og fulgte README på Windows: `venv`, `pip install`, `lag_env.py`, `migrate`, `check` og `pytest`. Resultatet ble 1467 bestått, 1 hoppet over og 2 forventet feilet, på 13 minutter.
- Gikk gjennom kjerneflyten for eksempel A, B og C i testmodus med Djangos testklient: registrering, eksempelknappen, steg 1–4, CV-forslag, kun forslag, eksport til PDF og Markdown, at CV-teksten ikke står i klartekst i databasen, og sletting av kontoen. Alle tekstene README nevner, ble funnet. Brevet for A nevner SQL bare som noe søkeren ikke kan ennå.
- Prøvde også de to unntakene i README: egen CV i testmodus, og CV A med en annen annonse. Begge oppførte seg som README beskriver.
- Fant ingen avvik mellom briefen, README og appen. Pekte på tre ting som ikke er feil: ingen av eksempelparene gir omformuleringer i nøkkelordforklaringen (allerede beskrevet i KI-loggen for story 4.6 og i testplanen), hilsenen er lik for begge tonene fordi prompten bestemmer den, og README sa ikke hvor lenge testene tar.
- Foreslo én setning i README om at testene tar 10–15 minutter, så sensor ikke tror at `pytest` har hengt seg.

Sjekken ble ikke gjort ved å klikke i nettleseren, og ikke på macOS eller Linux. GitHub-sjekken kjører de samme stegene på Ubuntu.

## Våre vurderinger og korrigeringer

Fristen er 15. desember, og jeg ville være sikker på at det vi lover i briefen og README, stemmer med appen før sensor ser den. Sjekken var nyttig, fordi den bekreftet at alt stemmer. Jeg godtok forslaget om setningen om testtiden, fordi sensor ellers kan tro at `pytest` har hengt seg når testene tar 10–15 minutter.

## Resultat

- «Kjøre testene» i README sier at det er rundt 1 500 tester, og at de tar 10–15 minutter.
