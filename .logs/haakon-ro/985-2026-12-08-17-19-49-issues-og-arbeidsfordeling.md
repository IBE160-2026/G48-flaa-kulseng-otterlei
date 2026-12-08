# Issues og arbeidsfordelingen for Epic 3

## 2026-12-08 kl. 17:19 — HaakonRO

### Oppgave
Haakon spurte hvilke issues som kan lukkes. Han ba Claude om å:
- lukke #49
- bekrefte i #59 at Ole tar 3.1
- svare Henrik i #110 om `siste_steg`
- oppdatere `docs/arbeidsfordeling.md`

### Plan
- Gå gjennom de åpne issuene og sjekke betingelsene for å lukke dem.
- Kommentere i #49, #59 og #110, og oppdatere arbeidsfordelingen på en egen branch.

### Resultat
- **#49:** lukket. PR #50 er godkjent av Henrik og Haakon og flettet.
- **#59:** Haakon bekrefter at Ole tar 3.1, og at Haakon tar 3.2 og 3.3. `docs/arbeidsfordeling.md` er oppdatert i denne PR-en.
- **#110:**
  - Haakon er enig med Henrik.
  - #111 (5.3) flettes før #123 (2.2). Deretter flettes `main` inn i #123, og Henriks `siste_steg` beholdes, mens kopien fra 2.2 fjernes.
  - 3.3 bygger på migreringen `0002_brev_og_sprak`.
  - «Vil du bruke …?» kommer i 2.3.
- **#39** kan trolig lukkes, men den er Oles issue og ble ikke lukket.

### Åpne punkter
- Issue #125 (fra #110): #111 flettes før #123, og #123 tilpasses Henriks `siste_steg`.

## 2026-12-08 kl. 17:31 — HaakonRO

### Oppgave
Haakon ba Claude lage en issue for rekkefølgen på #111 og #123, og så gå gjennom #99 (story 3.1, Ole) og skrive et utkast til gjennomgang. Haakon ba om at gjennomgangen ble postet som godkjenning.

### Plan
- Lage issue #125 og merke #123 med «Flettes etter #111».
- Flette `main` inn i #99 i en midlertidig worktree, kjøre testene og prøve `finn_nokkelord` og `match` mot AD-7.
- Skrive et utkast som Haakon leser før det postes.

### Resultat
- **Issue #125 er laget.** Beskrivelsen og en kommentar i #123 sier at den flettes etter #111.
- **#99 er testet** med `main` flettet inn:
  - 613 bestått og 1 hoppet over.
  - `makemigrations --check` fant ingen endringer.
  - 13 grensetilfeller ga det AD-7 sier.
- **Godkjenningen av #99 er postet.**
  - Det eneste funnet er at PR-beskrivelsen er utdatert om testen mot fasiten.
  - Svarene på Oles tre spørsmål om AD-7 er Claudes forslag, og Haakon godtok dem: ingen endring av AD-7, og ønsket «C» føres som kjent begrensning.

- **#109 (Henriks sesjonslogg) er godkjent.** Haakon ba Claude poste godkjenningen. Påstandene i loggen er sjekket mot GitHub og git, og Henrik fletter selv.

### Åpne punkter
- Issue #125: #123 tilpasses når #111 er flettet.

## 2026-12-08 kl. 19:45 — HaakonRO

### Oppgave
Haakon spurte om det var andre PR-er han kunne se over («er det andre pr eg kan se over nå?»). Claude anbefalte #111, fordi den stopper både Haakons og Henriks stablede PR-er. Haakon svarte «ja gå over #111» og «post den som godkjenning».

### Plan
- Sjekke `siste_steg` og `Analyse.sprak` mot 2.2 og 3.3 (#110).
- Flette `main` inn i #111 i en midlertidig mappe og kjøre testene, uten å pushe.

### Resultat
- **#111 er testet** med `main` flettet inn: 827 bestått og 1 hoppet over. `makemigrations --check` fant ingen endringer. Bare `sprint-status.yaml` og tabellen i `docs/ki-logg/README.md` gir konflikt.
- **Godkjenningen av #111 er postet.** Den ber Henrik:
  - flette inn `main` på nytt
  - rette den utdaterte teksten om #108 i `analyse/models.py` og i KI-logginnlegget, som er Ole sitt punkt 2
- **#99 (3.1) er flettet**, så 3.2 og 3.3 kan startes.
- Flettingen av 2.2 oppå 5.3 gir konflikter i `analyse/` og `config/urls.py`. De løses i #123 (issue #125).

### Åpne punkter
- Issue #125: #123 tilpasses når #111 er flettet.

## 2026-12-08 kl. 20:05 — HaakonRO

### Oppgave
Henrik ba Haakon gå over PR-ene hans og godkjenne dem, så de kan flettes. Haakon ba Claude legge ut godkjenningene («1»). Etterpå ba han Claude godkjenne #120 også, og la Henrik rette funnet der.

### Plan
- Gå gjennom #126, #114, #115, #116, #118 og #120 i den rekkefølgen de skal flettes.
- Kjøre alle testene på toppen av stabelen (branchen til #120, der `main` alt er flettet inn).

### Resultat
- **Testene på toppen av stabelen** (`c239970`): 970 bestått og 1 hoppet over. `makemigrations --check` fant ingen endringer.
- **Godkjent:** #126, #114, #115, #116, #118 og #120.
- **#120 er godkjent** med ett punkt Henrik bør rette: `slett_analyse` sletter uten `.only("pk")` (AD-9).
- **Issue #131 har fått en kommentar** om at eksporten i #116 løser problemet for sin egen `POST`-adresse med `redirect_to_login`.

### Åpne punkter
- Issue #125: #123 tilpasses når #111 er flettet.
- Issue #136: `slett_analyse` må slette med `.only("pk")`. Henrik er bedt om å rette det i #120.

## 2026-12-08 kl. 20:30 — HaakonRO

### Oppgave
Ole ba i #87 og #96 om en ny sjekk for hånd etter at promptene ble rettet i PR #135. Haakon tar par B. Haakon ba Claude ta sjekken («ja ta sjekken av par B i #135») og godtok forslaget («vi tar ditt forslag»). Etterpå ba han Claude gå gjennom hele PR-en («ja gå gjennom #135»).

### Plan
- Lese de 8 brevene og de 12 CV-forslagene for par B mot CV-en og annonsen, og legge fram et forslag til svar.
- Krysse av på Ole sin branch, som ved #86 og #95.

### Resultat
- **Commit `f19f9f0`** på `fix/prompter-brev-og-cv-forslag`: avkrysninger og merknad i `2026-12-08-3.md` og `2026-12-08-2.md`, rader i `docs/testplan.md` og KI-logginnlegget `2026-12-08-gjennomgang-135-par-b.md`.
- **Brev:** 0 av 168 punkter er ikke ok.
- **CV-forslag:** 1 av 26 er ikke ok. B nb, forslag 6, viser til feil del av CV-en.
- **Kommentert** i #87, #96 og #135.
- **#135 er godkjent** etter Haakons beskjed («post den som godkjenning»). Claude flettet `main` inn lokalt uten konflikter: 960 bestått, 1 hoppet over og 2 xfailed. Godkjenningen sier ja til de kjente avvikene og grensen på to runder. Det var Claudes forslag, og Haakon godtok det. Den foreslår også å nevne de to avvikene for sensor.

### Åpne punkter
- Issue #125: #123 tilpasses når #111 er flettet.
- Issue #136: `slett_analyse` må slette med `.only("pk")`. Henrik er bedt om å rette det i #120.
