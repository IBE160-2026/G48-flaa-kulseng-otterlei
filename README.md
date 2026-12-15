# G48 — Gutta krutt

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Om appen

**AI CV & Job Application Assistant** hjelper norske studenter med å skreddersy jobbsøknader. Studenten laster opp CV-en sin og limer inn en stillingsannonse, og får en gap-analyse av hva som matcher og mangler, et utkast til søknadsbrev eller konkrete forslag, CV-forbedringer og en ATS-nøkkelordanalyse. Se [product brief](_bmad-output/planning-artifacts/product-brief.md) for full beskrivelse.

Appen er en Django-app i mappa `app/` som kjøres lokalt med SQLite. Den bruker Claude API, eller lagrede svar i testmodus når det ikke finnes noen API-nøkkel.

## Kom i gang

### Forutsetninger

- Python 3.12 eller nyere ([python.org](https://www.python.org/downloads/)). Sjekk med `python3 --version` (macOS/Linux) eller `py --version` (Windows). Viser den 3.11 eller eldre, for eksempel 3.9 som følger med Xcode på macOS, stopper `pip install` med «No matching distribution found for Django==6.1.3». Installer da Python fra python.org, og lag miljøet med versjonsnummeret, for eksempel `python3.13 -m venv .venv`.
- Git, for å klone repoet.
- Ingen API-nøkkel, database eller andre tjenester trengs. Uten nøkkel starter appen i testmodus.
- For KI-modus trengs bare én nøkkel: `ANTHROPIC_API_KEY` fra [Claude Console](https://console.anthropic.com/), på en konto med kreditt. `DJANGO_SECRET_KEY` og `KRYPTERINGSNOKKEL` lages av `lag_env.py`, og modellen står i `KI_MODELL` i `app/.env` og kan byttes. Se [Testmodus og KI-modus](#testmodus-og-ki-modus).

### Installere og starte

Alle kommandoene kjøres fra mappa `app/`.

**macOS og Linux:**

```bash
git clone https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei.git
cd G48-flaa-kulseng-otterlei/app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python lag_env.py
python manage.py migrate
python manage.py runserver
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei.git
cd G48-flaa-kulseng-otterlei\app
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python lag_env.py
python manage.py migrate
python manage.py runserver
```

Stopper PowerShell aktiveringen, kjører du først `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. I ledeteksten (cmd) aktiveres miljøet med `.venv\Scripts\activate.bat`.

Åpne så <http://localhost:8000>. Adressen sender deg til Logg inn. Har du ikke en konto, trykker du «Registrer deg» og lager en med en oppdiktet e-post. Etter registrering og innlogging kommer du til steg 1, der du laster opp en CV som PDF eller TXT, ser teksten appen har hentet ut, og kan rette den og trykke «Bruk denne og gå videre» til steg 2. Neste gang du logger inn, spør appen «Vil du bruke cv.pdf?», og «Last opp ny» lar deg bytte fil. I testmodus trenger du ingen egen fil: trykk A, B eller C under «… eller prøv med et eksempel:», så brukes CV-en fra eksempelparet, og teksten vises i steg 1. Stillingsannonsen til hvert par ligger i `app/testdata/eksempler/<par>/annonse.txt`, og i steg 2 står den allerede i feltet når du bruker et eksempel. Hele flyten står i [Prøv kjerneflyten](#prøv-kjerneflyten). Eksempel-CV-er ligger i `app/testdata/eksempler/` (A og C er PDF, B er TXT). «Min konto» og «Logg ut» står øverst til høyre. I Min konto kan du slette CV-en og resultatet med «Slett mine dokumenter» og beholde kontoen, eller slette hele kontoen med «Slett konto». Stopp serveren med Ctrl+C. Neste gang holder det å aktivere miljøet og kjøre `python manage.py runserver` fra `app/`.

Hva stegene gjør:

- `python3 -m venv .venv` (`py -3 -m venv .venv` på Windows) lager et virtuelt miljø, en egen mappe med Python-pakkene til appen, så de ikke blandes med resten av maskinen.
- `pip install -r requirements.txt` installerer pakkene med de låste versjonene.
- `python lag_env.py` lager `app/.env` fra `app/.env.example`, med en ny hemmelig nøkkel for Django og en ny krypteringsnøkkel for dokumentene. Fila sjekkes aldri inn i git.
- `python manage.py migrate` lager databasen `app/db.sqlite3`.

### Testmodus og KI-modus

- **Testmodus** (standard): `ANTHROPIC_API_KEY` i `app/.env` er tom. Appen sender ingenting til Claude og bruker lagrede svar til eksempelparene A, B og C. Steg 1 har knappene A, B og C, som fyller inn CV-en fra eksempelparet.
- **KI-modus:** Lim inn en egen nøkkel fra [Claude Console](https://console.anthropic.com/) etter `ANTHROPIC_API_KEY=` i `app/.env`, og start serveren på nytt. Fila begynner med punktum og er skjult i Finder og Utforsker, så åpne den i en teksteditor, for eksempel med `open -e .env` (macOS) eller `notepad .env` (Windows) fra `app/`. Kallene koster penger på kontoen nøkkelen hører til.
- `TESTMODUS=true` i `app/.env` tvinger testmodus selv om en nøkkel er lagt inn.

### Prøv kjerneflyten

Slik går du gjennom hele flyten med eksempel A i testmodus, uten API-nøkkel (SM-1, SM-10):

1. Start appen etter [Installere og starte](#installere-og-starte) og åpne <http://localhost:8000>. Trykk «Har du ikke en konto? Registrer deg», og lag en konto med en oppdiktet e-post og et passord på minst 8 tegn. Kryss av for «Jeg har lest hvordan appen behandler CV-en min», ellers blir ikke kontoen laget.
2. I steg 1 trykker du **A** under «… eller prøv med et eksempel:». Teksten fra CV-en til eksempel A vises. Trykk «Bruk denne og gå videre».
3. I steg 2 står annonsen til eksempel A allerede i feltet. La «Norsk» stå, og trykk «Analyser».
4. Steg 3 viser KI-varselet og kortet «Krav i annonsen» med «2 av 4 krav dekket». **Python** og **Git** står først med «Matcher», og **SQL** og **Førerkort klasse B** under med «Mangler», hver med en kort begrunnelse. Under står nøkkelordene: **Git** og **Python** under «Finnes i CV-en», og **SQL** og **førerkort klasse B** under «Mangler i CV-en». «Hva betyr nøkkelordanalysen?» under nøkkelordene åpner en kort forklaring laget av KI. Knappen «Vis forslag til CV-en» viser forslag til hvordan CV-en kan tilpasses annonsen.
5. Nederst i steg 3, under «Hvordan vil du ha søknaden?», lar du «Fullt utkast» og «Formell» stå, og trykker «Lag søknad».
6. Steg 4 viser «Utkastet er klart», KI-varselet og søknadsbrevet i tekstfeltet. Brevet begynner med «Hei,» og «Jeg søker på sommerjobben som junior utvikler hos Kystdata AS i Ålesund», og slutter med «Med vennlig hilsen» og «Emma Haugen». Det påstår ikke at søkeren kan SQL eller har førerkort.

Du kan også laste opp `app/testdata/eksempler/A/cv.pdf` selv i steg 1 og lime inn `app/testdata/eksempler/A/annonse.txt` i steg 2. Resultatet blir det samme. Med en annen CV finnes det ingen lagrede svar. Da står meldingen om at KI-svar bare finnes for eksempelparene (FR-11) i steg 3 der gap-analysen skulle stått, med en lenke til denne README-en, og knappen «Prøv eksempel A» i stedet for kortet «Lag søknad». Med CV-en til A og en annen annonse ber steg 3 deg lime inn annonsen til eksempel A i steg 2, og kortet «Lag søknad» vises ikke.

Den samme flyten kjøres automatisk i `app/analyse/tests/test_kjerneflyt.py`, både med opplasting og med eksempelknappen, og testen sjekker nøkkelordene, gap-analysen og brevet, men ikke forklaringen eller CV-forslagene.

### Lage de lagrede svarene

De lagrede svarene i testmodus lages av én kommando i KI-modus, kjørt fra `app/` (AD-6, NFR-11):

```sh
python manage.py lag_lagrede_svar                          # alle operasjonene
python manage.py lag_lagrede_svar --operasjon gap_analyse  # bare én operasjon
python manage.py lag_lagrede_svar --operasjon brev         # bare brevene, med de lagrede gap-analysene
python manage.py lag_lagrede_svar --operasjon cv_forbedring # bare CV-forslagene, med de lagrede gap-analysene
python manage.py lag_lagrede_svar --operasjon nokkelord_forklaring # bare forklaringen av nøkkelordanalysen
```

Kommandoen spør Claude API for eksempelparene A, B og C og skriver svarene til `app/testdata/eksempler/<par>/svar/`. I samme kjøring skriver den en evalueringsrapport til [`docs/evaluering/`](docs/evaluering/), som måler svarene mot fasiten og viser tokenbruk og kostnad. Den nekter å kjøre i testmodus. Hvert kall koster penger: gap-analysen er 6 kall, rundt 0,10 USD, brevene er 26 kall (24 lagrede brev og gap-analysen og brevet for par D, bare til rapporten), og CV-forslagene er 8 kall, rundt 0,20 USD (6 lagrede og gap-analysen og forslagene for par D). I hele kjøringen bruker CV-forslagene gap-analysen for D fra brevene, så de er 7 kall. Forklaringen av nøkkelordanalysen er 7 kall, rundt 0,10 USD (6 lagrede og forklaringen for par D). Den trenger ingen gap-analyse. Det som ikke kan måles i kode, som om et brev, et CV-forslag eller en forklaring påstår noe søkeren ikke kan, er merket 🔎 med avkrysninger i rapporten, og gruppa sjekker det for hånd. Sensor trenger ikke å kjøre den, fordi svarene er sjekket inn. Endres en prompt i `app/ki/prompter/`, feiler en test til kommandoen er kjørt på nytt.

Kjør ikke `lag_env.py` på nytt for å «fikse» `.env`. Skriptet overskriver aldri en `.env` som finnes, fordi en ny krypteringsnøkkel gjør dokumentene i databasen uleselige. Vil du starte helt på nytt, sletter du både `app/.env` og `app/db.sqlite3` og kjører `lag_env.py` og `migrate` igjen. Kan dokumentene dine ikke leses, har siden «Dokumentene dine kan ikke leses» knappen «Slett mine dokumenter», som sletter bare dokumentene og beholder kontoen. Mangler en av nøklene, stopper appen med en melding om å kjøre `python lag_env.py`.

### Kjøre testene

Med miljøet aktivert, fra `app/`:

```bash
pytest
```

Det er rundt 1 500 tester, og de tar 10–15 minutter. Prikkene i terminalen viser at testene kjører, og til slutt står det hvor mange som ble bestått. Testene trenger verken `.env`, nettverk eller API-nøkkel. De bruker egne testinnstillinger (`config/settings_test.py`), og `pytest-socket` får en test til å feile hvis den prøver å bruke nettverket.

Testene kjører også automatisk på GitHub (GitHub Actions) for hver pull request og ved hver push til `main`. Sjekken «Tester» følger stegene i [Installere og starte](#installere-og-starte) med Python 3.12, både på Ubuntu og Windows: `pip install -r requirements.txt`, `python lag_env.py`, `python manage.py migrate`, `python manage.py check` og `pytest`, alt fra `app/`. Pakkene installeres rett i Python-en på GitHubs maskin, uten virtuelt miljø, fordi hver kjøring får en ny, tom maskin. Sjekken bruker ingen hemmeligheter eller API-nøkkel, så appen kjører i testmodus. En rød sjekk betyr at noe i jobben feilet: en test, installasjonen eller oppsettet. Klikk på «Details» ved sjekken i pull requesten for å se hvilket steg det gjelder. Oppsettet ligger i [`.github/workflows/tester.yml`](.github/workflows/tester.yml).

### Om `cv.pdf` i eksempeldataene

`python testdata/lag_cv_pdf.py <par>` lager CV-PDF-en på nytt fra `cv_kilde.txt`. Etterpå kan `git status` vise `cv.pdf` som endret selv om teksten er den samme, fordi komprimeringen avhenger av zlib-versjonen Python er bygget med. Ikke commit `cv.pdf` på nytt av den grunn. Sett den tilbake med `git checkout -- testdata/eksempler/<par>/cv.pdf`, med mindre du har endret `cv_kilde.txt`.

## Mappestruktur

```
.
├── _bmad/                         BMAD-rammeverket (planleggingsverktøy)
├── _bmad-output/
│   ├── planning-artifacts/        Planleggingsdokumenter fra BMAD (brief, PRD, arkitektur, epics)
│   │   ├── prd/                   PRD med addendum, beslutningslogg og faglærers tilbakemelding
│   │   ├── architecture/          Arkitektur med beslutningslogg og KI-gjennomganger
│   │   ├── ux-designs/            UX: DESIGN.md, EXPERIENCE.md, mockups og KI-gjennomganger
│   │   └── epics/                 Epics og stories med gjennomgangen av hver story
│   └── implementation-artifacts/  Sprintstatus og story-filer under byggingen
├── app/                           Django-appen; alle kommandoer kjøres herfra
│   ├── manage.py                  Djangos kommandolinje (migrate, runserver)
│   ├── lag_env.py                 Lager .env med nye nøkler fra .env.example (AD-14)
│   ├── requirements.txt           Pakkene med låste versjoner (AD-18)
│   ├── .env.example               Alle innstillingene, uten ekte verdier (AD-14)
│   ├── pytest.ini                 Oppsett for testene (AD-17)
│   ├── conftest.py                Testfiksturen falsk_ki, eneste måte å bytte KI-klient på i testene (AD-17)
│   ├── config/                    Innstillinger, testinnstillinger og URL-er
│   ├── kjerne/                    Felles kode: testmodus, database, kryptering og krypterte felt, feil, meldinger, grenser, valg, normaliser, låsen rundt KI-kallene, mellomvaren for dekrypteringsfeil og utløpt økt og fremdriftslinjen (AD-6, AD-9, AD-12, AD-14 – AD-16, AD-19, AD-20, AD-22)
│   ├── kontoer/                   Brukermodellen med e-post som brukernavn (AD-11), registreringen og innloggingen (skjemaer.py), Logg inn og Logg ut, personvernsiden og Min konto
│   ├── dokumenter/                CV-modellen med kryptert filnavn, fil og tekst (AD-8, AD-9), les_cv() som leser CV-teksten fra PDF og TXT, også i to kolonner (pdf_innlesing.py, AD-13), lagre_cv(), lagre_cv_tekst() og slett_cv() (tjenester.py), steg 1 på /cv/ med opplastingen og den rettede teksten, og «Slett mine dokumenter» på /min-konto/slett-dokumenter/
│   ├── analyse/                   Modellene Analyse, Brev og CVForbedring (AD-8), tjenestene siste_steg(), sti_til_siste_steg(), hent_brev() (AD-22), steg4_kontekst() og slett_analyse(), steg 2 på /analyse/ med skjemaet for annonsen, språket og de ønskede nøkkelordene (forms.py, story 3.2), «Analyser» med kjor_analyse() og steg 3 på /resultat/ med nøkkelordkortet (story 3.3), gap-analysen i steg 3 og forklaringen for egen CV i testmodus (story 4.2 og 4.3), CV-forslagene i steg 3 med lag_cv_forbedring() på /resultat/cv-forbedring/ (story 6.2), KI-forklaringen av nøkkelordanalysen i steg 3 og «Prøv forklaringen igjen» med lag_forklaring() på /resultat/forklaring/ (story 4.6), steg 4 på /resultat/brev/ og bekreftelsen «Start ny søknad» på /ny-soknad/, og / som sender brukeren til steget sitt (story 2.2), eksempelknappene A, B og C i steg 1 (/eksempel/<par>/, story 2.4, AD-6), og siste_steg til fremdriftslinjen på alle sider (context_processors.py, AD-22)
│   ├── templates/                 Django-maler: base.html (sideramme), felles/ (maldeler som deles) og én mappe per app, for eksempel kontoer/personvern.html med personvernteksten (AD-15)
│   ├── static/                    css/ (tokens.css med designtokens, komponenter.css) og js/ (skjema.js, kopier.js og tegnteller.js), uten byggesteg (AD-15)
│   ├── tests/                     Tester for oppsett, innstillinger, migreringer, designtokens og arkitekturregler
│   ├── eksport/                   Nedlastingen av brevet fra steg 4 på /resultat/brev/eksport/: oppdelingen i avsnitt og punkter (tekst.py), Markdown (markdown.py), PDF med fpdf2 (pdf.py, AD-13), skjemaet og viewet (AD-2)
│   │   └── fonter/                Fonten DejaVu Sans for PDF med æ, ø og å (AD-13)
│   ├── ki/                        KI-laget: KIKlient og KI-feilene (port.py), svartypene (modeller.py), hent_klient(), testmodus- og Claude-klienten, eksempelparene med fasit (eksempelpar.py) og evalueringen (evaluering.py) (AD-3 – AD-6)
│   │   ├── prompter/              Utkast til promptene KI-laget sender til Claude, én fil per operasjon (AD-5)
│   │   └── management/commands/   lag_lagrede_svar: lager de lagrede svarene og evalueringsrapporten (AD-6)
│   ├── nokkelord/                 Nøkkelordanalysen, ren Python uten Django: typene (modeller.py), finn_nokkelord og match (treff.py) og ordliste.json med ferdigheter, verktøy, sertifikater, språk og grader (AD-7)
│   └── testdata/                  Eksempelpar A–D med fasit (PRD §10), de lagrede KI-svarene (svar/) og skriptet som lager CV-PDF-ene
├── docs/
│   ├── arbeidsfordeling.md        Ansvarsområder og ukeplan fram til fristen
│   ├── endringer/                 Forklaring av endringer i planleggingsdokumentene
│   ├── evaluering/                Evalueringsrapportene fra lag_lagrede_svar: KI-svarene målt mot fasiten (NFR-11)
│   ├── ki-logg/                   Logg over KI-økter: prompts, vurderinger og korrigeringer
│   ├── refleksjon/                Refleksjonsrapporten (refleksjonsrapport.md), notater til den og skjermbilder av appen i testmodus til vedlegget (bilder/)
│   ├── testplan.md                Manuelle sjekker som pytest ikke kan måle, med dato, hvem og resultat (AD-17)
│   └── tilbakemeldinger/          Tilbakemeldinger fra faglærer
├── .claude/                       Claude Code-skills
├── .logs/                         Sesjonslogger fra Claude Code, én mappe per gruppemedlem
├── .github/                       Mal for pull requests og GitHub Actions
│   └── workflows/tester.yml       GitHub Actions-jobben som kjører testene for hver pull request og ved push til main (AD-18)
├── CLAUDE.md                      Felles instruksjoner til Claude Code for hele gruppa
└── README.md
```

## Planleggingsdokumenter

- [Product brief](_bmad-output/planning-artifacts/product-brief.md) — produktbeskrivelse (versjon 2)
- [PRD](_bmad-output/planning-artifacts/prd/prd.md) — nummererte krav (FR og NFR), brukerreiser og prioritering
  - [Addendum](_bmad-output/planning-artifacts/prd/addendum.md) — notater til arkitektur og UX
  - [Beslutningslogg](_bmad-output/planning-artifacts/prd/.memlog.md) — beslutningene bak PRD-en, med begrunnelse
  - [Tilbakemelding på PRD](_bmad-output/planning-artifacts/prd/tilbakemelding-prd.md) — faglærers vurdering
- [Arkitektur](_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/ARCHITECTURE-SPINE.md) — teknologivalg med begrunnelse, regler (AD-1 – AD-22) og mappestruktur
  - [Beslutningslogg](_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/.memlog.md) — hvem som bestemte hva, og når
  - [KI-gjennomganger](_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/reviews/) — tre uavhengige kontroller av utkastet
  - [Teknologioversikt fra faglærer](_bmad-output/planning-artifacts/architecture/technology.md) — referanse
- UX
  - [DESIGN.md](_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/DESIGN.md) — hvordan appen ser ut: farger, typografi og komponenter
  - [EXPERIENCE.md](_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/EXPERIENCE.md) — hvordan appen fungerer: veiviser i fire steg, tilstander, tilgjengelighet og brukerreiser
  - [Mockups](_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/mockups/) — nøkkelskjermene i HTML
- [Epics og stories](_bmad-output/planning-artifacts/epics/epics-G48-flaa-kulseng-otterlei-2026-11-19/epics.md) — 8 epics og 36 stories med akseptansekriterier, i byggerekkefølge
  - [Gjennomgang](_bmad-output/planning-artifacts/epics/epics-G48-flaa-kulseng-otterlei-2026-11-19/gjennomgang.md) — godkjenningen av hver story og hvert epic, med endringene
  - [Én fil per epic](_bmad-output/planning-artifacts/epics/epics-G48-flaa-kulseng-otterlei-2026-11-19/.working/) — de samme storyene delt opp, og briefen til KI-skriverne
- [Sprintstatus](_bmad-output/implementation-artifacts/sprint-status.yaml) — status for hver story og hvert epic under byggingen (laget med `bmad-sprint-planning`)

## Eksempeldata med fasit

Fire oppdiktede eksempelpar (CV og stillingsannonse) ligger i [`app/testdata/eksempler/`](app/testdata/eksempler/). De brukes i de automatiske testene, i testmodusen for sensor og i evalueringen av KI-svarene. Hvert par har en `fasit.json` med fakta i CV-en, krav som matcher og mangler, nøkkelord, floskler og forventet språk og tone.

| Par | CV | Annonse | Tester |
|---|---|---|---|
| A | Emma, IT-student (PDF) | Junior utvikler (norsk) | Kjerneflyten og at brevet ikke dikter opp SQL eller førerkort |
| B | Sofie, økonomistudent (TXT) | Regnskapsassistent (norsk) | TXT-opplasting og uformell tone |
| C | Jonas, logistikkstudent (PDF i to kolonner) | Graduate trainee (engelsk) | Vanskelig PDF-layout og engelsk brev fra norsk CV |
| D | Samme som A | Annonse A med en gjemt instruksjon til KI-en | At annonsen behandles som data (bare i evalueringen) |

CV-PDF-ene lages fra `cv_kilde.txt` med `python testdata/lag_cv_pdf.py <par>`, kjørt fra `app/` med pakkene i `requirements.txt` (se [Om `cv.pdf`](#om-cvpdf-i-eksempeldataene)).

## Prosessdokumentasjon

- [Arbeidsfordeling og fremdriftsplan](docs/arbeidsfordeling.md) — hvem som har ansvar for hva, og ukeplan fram til fristen
- [KI-logg](docs/ki-logg/README.md) — hvordan vi har brukt og styrt KI, økt for økt
- [Testplan](docs/testplan.md) — manuelle sjekker i nettleseren (bredde, zoom, fokus, mørk modus), med dato, hvem og resultat
- [Tilbakemelding på product brief](docs/tilbakemeldinger/tilbakemelding-product-brief.md) — faglærers vurdering av versjon 1
- [Endringer i product brief](docs/endringer/endringer-product-brief.md) — hva som er endret etter tilbakemeldingen, og hvorfor
- [Tilbakemelding på PRD](_bmad-output/planning-artifacts/prd/tilbakemelding-prd.md) — faglærers formative vurdering 2026-11-12
- [Endringer i PRD](docs/endringer/endringer-prd.md) — hva som er endret etter tilbakemeldingen, og hvorfor

## Arbeidsflyt

Endringer gjøres på egne branches og flettes inn i `main` via pull requests. Hver pull request har en sjekkliste (KI-logg, README, tester) som den som ser over, krysser av. Hver pull request får også en automatisk sjekk som kjører testene (se [Kjøre testene](#kjøre-testene)): grønn betyr at ingen tester feilet på verken Ubuntu eller Windows. Gruppa har som regel at en pull request med rød sjekk ikke flettes før feilen er rettet. GitHub stopper ikke flettingen selv. Hver KI-økt som fører til endringer i repoet, dokumenteres i [KI-loggen](docs/ki-logg/README.md).

Åpne punkter og ting som gjenstår føres som [GitHub Issues med etiketten `agent`](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues?q=is%3Aissue+label%3Aagent), så alle i gruppa ser dem på ett sted. Issuene som fortsatt er åpne, er ikke glemt: de er merket enten [«kjent begrensning»](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues?q=is%3Aissue+is%3Aopen+label%3A%22kjent+begrensning%22), som er svakheter vi kjenner til og har valgt å la stå, eller [«senere arbeid»](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues?q=is%3Aissue+is%3Aopen+label%3A%22senere+arbeid%22), som er forbedringer vi ville gjort med mer tid.

Alle i gruppa bruker hver sin Claude Code. [`CLAUDE.md`](CLAUDE.md) inneholder de felles reglene som alle Claude-økter leser automatisk, slik at arbeidsflyten blir lik uansett hvem som jobber. Kjør `git pull` på `main` for å få siste versjon.

## Medlemmer

- Ole A Flaa
- Henrik O Kulseng
- Haakon Remen Otterlei
