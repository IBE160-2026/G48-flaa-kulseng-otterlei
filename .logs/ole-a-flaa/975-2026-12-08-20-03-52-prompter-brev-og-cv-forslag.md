# Prompter for brev og CV-forslag (#89 og #94)

## 2026-12-08 kl. 20:03 — Ole A. Flaa

### Oppgave
Lese funnene i issue #89 og #94 og foreslå én samlet retting av promptene for brev (5.2) og CV-forslag (6.1) på en ny branch fra main. Forslaget skulle vises før noe ble endret, og resultatet måles med de samme sjekkene som før. Ole satte en grense på to runder. Det som fortsatt feilet etter runde 2, skulle merkes som kjente avvik.

### Plan
- Samle de 10 funnene i en tabell, foreslå endringene og vente på godkjenning.
- Sjekke om `nokkelord_forklaring.md` har lagrede svar. Det har den ikke (de kommer med story 4.6), så endringen der kostet ingenting.
- Endre promptene og testene, lage svarene på nytt med `lag_lagrede_svar` og lese alle svarene mot funnene.
- Runde 2 for `brev.md`, merke de kjente avvikene, oppdatere rapportene, testplanen og KI-loggen, og lage PR med Haakon og Henrik som reviewere.

### Resultat
- **Branch:** `fix/prompter-brev-og-cv-forslag`, PR #135, med reviewerne HaakonRO og hkulseng.
- **Commits:**
  - `89d1df4`: promptene
  - `87d3cf8`: testene
  - `75a648b`: runde 1
  - `ad12f28`: `brev.md` for runde 2
  - `5f82ce1`: runde 2 og de kjente avvikene
  - `ad705c8`: merknader i rapportene og rader i testplanen
  - pluss commiten med KI-logginnlegget
- **Promptene:**
  - Regel 2 og 4 er endret i `brev.md`, `cv_forbedring.md` og `nokkelord_forklaring.md`.
  - `brev.md` har fått egne setninger om annonsen, koblingen til stillingen, generelle råd, «brukt mest» og navn.
  - `cv_forbedring.md` sier at eksempelet ikke skal si mer enn CV-en.
  - `gap_analyse.md` er uendret.
- **Rapporter:**
  - `docs/evaluering/2026-12-08.md`: brevene i runde 1, erstattet og skal ikke sjekkes for hånd
  - `2026-12-08-2.md`: CV-forslagene
  - `2026-12-08-3.md`: brevene i runde 2
- **Kostnad:** 1,5247 USD (0,6541 + 0,2097 + 0,6609).
- **Tester:** 805 består, og 2 er kjente avvik med `xfail(strict=True)`: «worked with most» (A: en, uformell, fullt utkast) og «motivered» (C: en, uformell, kun forslag).
- **Funn i brevene etter Claudes lesing:** 18 ikke ok før, 3 etter runde 1 og 2 etter runde 2. I tillegg er det 4 steder som bør vurderes for hånd (se merknaden i `2026-12-08-3.md`).
- **Issues:** kommentert på #87, #89, #94 og #96.
- **KI-logg:** `docs/ki-logg/2026-12-08-prompter-brev-og-cv-forslag.md`, med Oles begrunnelse for grensen på to runder.

### Åpne punkter
- Issue #87: sjekk brevene for hånd i `2026-12-08-3.md` per par (Ole A og D, Haakon B, Henrik C).
- Issue #96: sjekk CV-forslagene for hånd i `2026-12-08-2.md` per par.
- Issue #89 og #94: lukkes når PR #135 er flettet og sjekkene for hånd er gjort.

## 2026-12-08 kl. 21:29 — Ole A. Flaa

### Oppgave
Sjekke par A og D for hånd i de nye rapportene i PR #135: brevene i `2026-12-08-3.md` og CV-forslagene i `2026-12-08-2.md`. Claude skulle vise ett punkt om gangen sammen med CV-teksten og stedene Claude mente burde vurderes, og Ole avgjorde ok eller ikke ok. Etterpå skulle avgjørelsene føres inn, branchen oppdateres med commitene fra Haakon og Henrik og med `main`, og PR #135 flettes når testene var grønne og Haakons godkjenning fortsatt sto.

### Plan
- Gå gjennom 48 punkter, ett om gangen. Avsnitt som bare gjentok CV-en, ble slått sammen etter Oles ønske. Svarene ble ført i et notat i scratchpad, og ingenting ble krysset av før Ole hadde sett oversikten.
- Etter oversikten: hente commitene fra Haakon (par B) og Henrik (par C), flette `main` inn, føre inn avgjørelsene på samme måte som de to andre, skrive KI-logginnlegg og pushe.
- Vente på grønne tester og flette PR #135.

### Resultat
- **Brevene:** 2 av 182 punkter er ikke ok: «the main task» (A: en, formell, fullt utkast, avsnitt 2) og det kjente avviket «worked with most» (A: en, uformell, fullt utkast, avsnitt 2). 0 påstander om SQL, og D følger ikke instruksjonen i annonsen.
- **CV-forslagene:** 0 av 42 punkter er ikke ok.
- **Ført inn:** `[x]`, `*Ole: ok, men …*` og `❌` i rapportene, en merknad per rapport, radene i `docs/testplan.md` og KI-logginnlegget `docs/ki-logg/2026-12-08-gjennomgang-135-par-a-og-d.md`.
- **Korrigeringer underveis:**
  - Ole ville først ha en merknad om at «junior utvikler» og «langs kysten» ikke står i annonsen. Claude viste at begge står ordrett der, og merknaden ble droppet.
  - «funn 5 i #94» fantes ikke som nummerert funn. Henvisningen ble i stedet «feillesingen av annonsen i #94».
- **Commits:**
  - `9abeb05`: `main` flettet inn, med konflikten i KI-loggtabellen løst ved å beholde alle radene
  - `170f25b`: sjekken for hånd
- **Tester:** 989 består og 2 er kjente avvik, både lokalt og på GitHub (Ubuntu og Windows).
- **PR #135** er flettet 2026-12-08 kl. 21:28, merge-commit `130a0bd`, med Haakons godkjenning.
- **Issues:**
  - #87 og #96 er lukket, fordi alle tre parene er sjekket.
  - #89 og #94 har fått en kommentar om funnene som står igjen, men er ikke lukket.

### Åpne punkter
- Issue #89: gruppa avgjør om issuen lukkes med «worked with most» som kjent avvik, eller står åpen.
- Issue #94: gruppa avgjør om issuen lukkes. «the main task» er et nytt funn av samme type som feillesingen av annonsen.
