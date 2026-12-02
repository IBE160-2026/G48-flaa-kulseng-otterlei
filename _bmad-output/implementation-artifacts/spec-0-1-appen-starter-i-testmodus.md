---
title: 'Story 0.1: Appen starter i testmodus etter README'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '94b10014d06aa09a9b8eaf4a3a7fc2f3cb174d56'
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics/epics-G48-flaa-kulseng-otterlei-2026-11-19/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Det finnes ingen kode ennå. Sensor kan ikke starte appen, testene kan ikke kjøres, og story 0.2–0.4 og alle andre epics venter på at Django-prosjektet finnes (AD-21).

**Approach:** Lag Django-prosjektet i `app/` med `config/`, en minimal `kjerne/` (testmodus og SQLite-oppsett) og `kontoer.Bruker` i første migrering. Legg til `requirements.txt`, `.env.example`, `lag_env.py`, pytest-oppsett med tester, og en «Kom i gang»-del i README. Krav: FR-9, NFR-1, NFR-2, NFR-3. Issues #17 og #29.

## Boundaries & Constraints

**Always:**
- Miljøvariabler leses bare i `config/settings.py` (og `settings_test.py`), via `python-dotenv` fra `app/.env`. `lag_env.py` er eneste unntak, fordi den lager fila.
- `settings.TESTMODUS` = `TESTMODUS=true` eller tom `ANTHROPIC_API_KEY`. Bare `kjerne.testmodus.er_testmodus()` leser den.
- Mangler `DJANGO_SECRET_KEY` eller `KRYPTERINGSNOKKEL`: `ImproperlyConfigured` med en norsk melding som viser `python lag_env.py`.
- Norske navn uten æ, ø og å (AD-16). Ord Django krever, som `email`, står på engelsk. Docstringen i hver modul og testfil nevner FR-ene eller AD-ene den realiserer.
- Testene kjører uten `.env`, uten nettverk (`--disable-socket`) og uten nøkkel.

**Never:**
- Ingen sider, maler, CSS, `kjerne/`-moduler utover testmodus og databaseoppsett, KI-kode eller andre modeller (det er story 0.3 og 0.4). Ingen GitHub Actions (0.2). Ingen Django-admin.
- Ingen test som sammenligner `cv.pdf` byte for byte. `cv.pdf` committes ikke på nytt.
- Ingen ekte hemmeligheter i repoet.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Første oppsett | Ingen `app/.env` | `lag_env.py` lager `.env` fra `.env.example` med ny `DJANGO_SECRET_KEY` og gyldig Fernet-`KRYPTERINGSNOKKEL`. Resten kopieres som det står | N/A |
| `.env` finnes | `app/.env` finnes | Fila røres ikke. Skriptet forklarer at en ny krypteringsnøkkel ville gjort lagrede dokumenter uleselige. Avslutningskode 0 | N/A |
| Mangler nøkkel | `DJANGO_SECRET_KEY` eller `KRYPTERINGSNOKKEL` tom | Appen starter ikke | `ImproperlyConfigured` med `python lag_env.py` i meldingen |
| Ingen API-nøkkel | `ANTHROPIC_API_KEY` tom, `TESTMODUS=false` | `er_testmodus()` er `True` | N/A |
| API-nøkkel satt | Nøkkel satt, `TESTMODUS=false` | `er_testmodus()` er `False` | N/A |
| Tvunget testmodus | Nøkkel satt, `TESTMODUS=true` | `er_testmodus()` er `True` | N/A |
| E-post | `create_user(" Emma@Eksempel.NO ", ...)` | Lagres som `emma@eksempel.no`, og e-posten er unik | `IntegrityError` ved duplikat |

**Beslutninger (Henrik, 2026-12-02):**
- Til story 0.3 og Epic 2 viser `localhost:8000` Djangos egen velkomstside, fordi `urls.py` er tom. Det lages ingen midlertidig side.
- Spec-en beholdes hel selv om den er over 1 600 tokens, fordi gruppa godkjente 0.1 som én story.

</frozen-after-approval>

## Code Map

- `app/testdata/lag_cv_pdf.py` -- finnes. Bare docstringen og kommentaren ved `FAST_DATO` endres (zlib, ikke byte for byte, issue #29). Linjen «Krever fpdf2 (pip install fpdf2) til app/requirements.txt finnes» fjernes.
- `app/eksport/fonter/`, `app/ki/prompter/`, `app/nokkelord/ordliste.json`, `app/testdata/eksempler/` -- finnes. Skal ikke endres.
- `.gitignore` -- dekker allerede `.env`, `db.sqlite3`, `.venv/` og `venv/` uansett mappe. Sjekkes med `git check-ignore`, og endres ikke.
- `README.md` (rot) -- notisen «Appen er under planlegging …» byttes ut med «Kom i gang». Linjen «krever `fpdf2`» og mappestrukturen for `app/` oppdateres.
- `_bmad-output/implementation-artifacts/sprint-status.yaml` -- `0-1-…` og `epic-0` oppdateres av arbeidsflyten.
- Versjoner (arkitekturen §4): Django 6.1.3, anthropic 2.8.0, cryptography 50.0.2, pdfplumber 0.11.10, fpdf2 2.9.0, fonttools 4.68.0, pydantic 2.14.3, python-dotenv 1.2.4, pytest 9.2.0, pytest-django 4.14.0, pytest-socket 0.8.1. Henrik installerte dem sammen på Python 3.12.7 2026-11-20 (issue #17 og #29).

## Tasks & Acceptance

**Execution:**
- [x] `app/requirements.txt` -- alle pakkene over med `==` -- låste versjoner (AD-18, #29)
- [x] `app/.env.example` -- de seks variablene i AD-14 med verdiene derfra -- NFR-1
- [x] `app/lag_env.py` -- `lag_env(mappe: Path) -> bool` og `main()`, bare standardbiblioteket (`secrets`, `base64`), så den virker før `pip install` -- AD-14
- [x] `app/manage.py`, `app/config/{__init__,settings,urls,wsgi,asgi}.py` -- innstillingene fra AD-14, AD-11 (`AUTH_USER_MODEL`, bare `MinimumLengthValidator(8)`) og AD-19 (`BASE_DIR / "db.sqlite3"`). `urls.py` er tom til 0.3 og 2.2 -- FR-9
- [x] `app/config/settings_test.py` -- setter testverdier i `os.environ` (hemmelig nøkkel, ny Fernet-nøkkel, `TESTMODUS=true`, tom API-nøkkel) før `from .settings import *` -- AD-17
- [x] `app/kjerne/{__init__,apps,testmodus,database}.py` -- `er_testmodus()`, og `PRAGMA secure_delete = ON` koblet til `connection_created` i `KjerneConfig.ready()` -- AD-14, AD-19
- [x] `app/kontoer/{__init__,apps,models}.py` + `migrations/0001_initial.py` -- `Bruker(AbstractBaseUser, PermissionsMixin)` med `email` (unik), `is_active`, `is_staff`, `date_joined`, og `BrukerManager` som normaliserer e-posten med små bokstaver og uten mellomrom først og sist -- AD-11
- [x] `app/pytest.ini` -- `DJANGO_SETTINGS_MODULE = config.settings_test`, `addopts = --disable-socket` -- AD-17
- [x] `app/kjerne/tests/`, `app/kontoer/tests/`, `app/tests/` -- tester for matrisen. Testene for «mangler nøkkel» og testmodus kjøres som underprosesser med eget miljø. I tillegg arkitekturtester som søker gjennom `app/**/*.py`: `os.environ`/`getenv` bare i `config/settings*.py` og `lag_env.py`, og `settings.TESTMODUS` bare i `kjerne/testmodus.py`. Tester også `requirements.txt` mot versjonene, `.env.example` mot AD-14, innstillingene, og at `secure_delete` er 1 -- NFR-2
- [x] `app/testdata/lag_cv_pdf.py` -- bare kommentarer, se Code Map -- #29
- [x] `README.md` -- «Kom i gang» (forutsetninger, stegene for macOS/Linux og Windows, testmodus og KI-modus, `pytest`, merknad om `cv.pdf`) og oppdatert mappestruktur -- NFR-1

**Acceptance Criteria:**
- Given en ny klone og Python 3.12+, when stegene i README følges fra `app/`, then svarer `runserver` på `localhost:8000` uten feil og uten `ANTHROPIC_API_KEY`
- Given `app/`, when `pytest` kjøres, then går alle testene mot Django 6.1 med pytest-django 4.14.0 og `--disable-socket` (#17). Feiler pytest-django, byttes det til `manage.py test`, og AD-17 og README oppdateres
- Given `requirements.txt`, when `python testdata/lag_cv_pdf.py A` kjøres, then virker den uten ekstra installasjon
- Given migreringene, when `migrate` og `makemigrations --check` kjøres, then finnes `kontoer.Bruker`, og det kommer ingen nye migreringer

## Implementation Notes

- **Arkitekturtesten for miljøvariabler:** `manage.py`, `config/wsgi.py` og `config/asgi.py` må sette `DJANGO_SETTINGS_MODULE` med `os.environ.setdefault(...)`, ellers finner ikke Django innstillingene. Testen godtar i disse tre filene bare nøyaktig den linjen. De leser ingen innstillinger, så regelen om at miljøvariabler bare leses i `settings*.py` og `lag_env.py`, holder. Testfila selv hoppes over i søket, fordi mønstrene står i den.
- **Tester uten `os.environ`:** Underprosessene får miljøet sitt med `monkeypatch.setenv` (`tests/underprosess.py`), så testkoden heller ikke bryter regelen. Alle seks variablene settes, så en lokal `app/.env` ikke påvirker resultatet.
- **`ALLOWED_HOSTS`, `DEBUG` og databasen** sjekkes i en underprosess med `config.settings`, fordi pytest-django legger til `testserver`, slår av `DEBUG` og bytter til en database i minnet.
- **`BrukerManager`** overstyrer Djangos `normalize_email` og `get_by_natural_key`, og `Bruker.clean()` normaliserer også, så e-posten blir lik både ved registrering og innlogging (AD-11). `create_superuser` er ikke laget, fordi Django-admin ikke er med.
- **`lag_env.py`** åpner `.env` med modus `x` (feiler hvis fila finnes) og setter rettighetene til `0o600`.
- **Ekstra tester utover matrisen:** `/` svarer 200 med `DEBUG=True` (velkomstsiden), `manage.py check` går uten API-nøkkel, og `lag_cv_pdf.lag_pdf` lager en PDF i en midlertidig mappe (sjekker bare at den starter med `%PDF-`, ikke byte for byte).
- **Verifisert 2026-12-02 på Python 3.12.5:** pytest-django 4.14.0 virker mot Django 6.1.3 (issue #17), så AD-17 trenger ingen endring. `lag_cv_pdf.py A` ga en `cv.pdf` som git så som endret på denne maskinen, som forventet etter AD-13. Den ble satt tilbake.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-02), tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V).

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| B1, E1, V-annet: `settings_test.py` setter ikke `KI_MODELL` og `DJANGO_DEBUG`, så en lokal `.env` påvirker testene | medium | `load_dotenv` fyller inn verdiene fra `.env`, og `test_innstillinger_fra_ad14` sjekker `KI_MODELL` i samme prosess | patch |
| E2: `DJANGO_SETTINGS_MODULE` i skallet går foran `pytest.ini` | low | pytest-django prioriterer miljøvariabelen foran ini. Rettingen er én linje (`--ds`) | patch |
| E3: En tom `DJANGO_DEBUG=` gir `DEBUG=False` | low | Bekreftet: `DEBUG False`. `getenv` gir `""` når variabelen finnes, og da brukes ikke standardverdien. Rettingen er én linje | patch |
| V2: Standardverdiene for tom `KI_MODELL` og `DJANGO_DEBUG` testes ikke | low | Ingen test sender inn tomme verdier. Testes sammen med rettingen av E3 | patch |
| B6, E4: `TESTMODUS=1`/`ja` gir stille KI-modus | low | Bare den nøyaktige teksten `true` godtas. Det kan koste penger på nøkkelens konto. Rettingen er en mengde med sanne verdier | patch |
| E6: Mangler en nøkkel i en `.env` som finnes, peker feilmeldingen på `lag_env.py`, som nekter å kjøre | low | Utskriften fra `lag_env.py` forklarer at man kan slette `.env` og `db.sqlite3`, men meldingen i settings sier det ikke. Ordlyden rettes | patch |
| B11, E7: `chmod(0o600)` kjøres etter at fila er laget | low | Et kort øyeblikk kan fila leses av andre. Rettes med `os.open(..., 0o600)` | patch |
| V1: Ingen test sjekker rettighetene `0o600` på `.env` | medium | Funnet var sjekket på forhånd: alle testene består selv om `chmod` fjernes | patch |
| B3, E11, E20: `objects.create()` og `save()` normaliserer ikke e-posten | medium | Bekreftet: `Emma@X.no` blir lagret, og en duplikat med andre bokstavstørrelser godtas. Det bryter AD-11 | patch |
| B4: Docstringen lover at Djangos registreringsskjema virker | low | `UserCreationForm` er bundet til `auth.User` og må få en underklasse. Docstringen rettes | patch |
| B7, E19: README bruker `py -3.12` på Windows, mens kravet er 3.12 eller nyere | medium | En sensor som bare har 3.13 eller nyere, får feil i første steg (NFR-1) | patch |
| B9a: `lag_env.py` er unntatt fra arkitekturtesten uten grunn | low | Skriptet leser ingen miljøvariabler. Unntaket fjernes, så en senere endring blir fanget opp | patch |
| E14: Et virtuelt miljø som heter `env/`, søkes gjennom av arkitekturtesten | low | `env/` står i `.gitignore`. site-packages inneholder `os.environ`, og testen ville feilet | patch |
| B12: Testen av forsiden sjekker bare statuskoden | low | Testen ville bestått med en hvilken som helst side som svarer 200. Sjekker nå teksten | patch |
| B5, E5: En ugyldig `KRYPTERINGSNOKKEL` slipper gjennom ved oppstart | medium | Stemmer, men å sjekke nøkkelen hører til krypteringen i story 0.4. Spec-en holder `kjerne/`-moduler utenfor | defer |
| B2, E10: `create_superuser` mangler | low | `createsuperuser` krasjer, men admin er bevisst utelatt. Rettingen ville lagt til ny funksjonalitet. Lite sannsynlig at noen trenger det i vanlig bruk | avvist |
| E12: `full_clean()` avviser e-post med mellomrom før `clean()` normaliserer | low | Skjemafeltene fjerner mellomrom før validering, så vanlig bruk treffes ikke. Rettingen ville gitt mer kode | avvist |
| E8: En halvskrevet `.env` blir liggende hvis skrivingen feiler | low | Lite sannsynlig (full disk). Rettingen ville lagt til feilhåndtering | avvist |
| B10, E9: Mangler `.env.example`, kommer en rå traceback | low | Fila ligger i repoet. Lite sannsynlig | avvist |
| E13: `ALLOWED_HOSTS` mangler `[::1]` | false | AD-14 bestemmer listen, og `runserver` lytter på 127.0.0.1 | avvist |
| E15, B9b, E16: Mønstrene fanger ikke `os.environb`, `dotenv` eller et alias for settings | low | Ingen kode bruker dem nå. Rettingen ville krevd en AST-analyse | avvist |
| E17: Testen for standardbiblioteket overser innrykkede importer | low | Lite sannsynlig. Rettingen ville krevd en AST-analyse | avvist |
| E18: pytest-socket stopper ikke nettverk i underprosesser | low | Underprosessene kjører bare `django.setup()` og `check`, uten nettverk | avvist |
| B8: KI-logg og sprintstatus mangler i diffen | false | Sprintstatusen er oppdatert (holdt utenfor diffen). KI-loggen lages sammen med PR-en | avvist |
| B13: De samme verdiene står flere steder | false | Testene gjentar verdiene fra arkitekturen med vilje. Med én felles kilde ville de bare testet seg selv | avvist |
| B14: Engelske hjelpetekster i migreringen | low | Hjelpetekstene vises ingen steder, siden admin ikke er med. En endring senere gir en ufarlig migrering | avvist |

## Design Notes

- `settings_test.py` setter verdiene før `settings.py` lastes. `load_dotenv()` overskriver ikke variabler som finnes, så en lokal `.env` med ekte nøkkel påvirker ikke testene.
- `lag_env.py` bruker bare standardbiblioteket. En Fernet-nøkkel er `base64.urlsafe_b64encode(secrets.token_bytes(32))`, og en test sjekker den med `cryptography.fernet.Fernet`.
- `email` og ikke `epost`, fordi Djangos skjemaer for registrering og innlogging (AD-2, Epic 1) forventer det. `AbstractBaseUser` i stedet for `AbstractUser`, så modellen ikke får fornavn og etternavn den ikke trenger.

## Verification

**Commands:**
- `cd app && python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt` -- expected: ingen feil
- `cd app && .venv/bin/python lag_env.py && .venv/bin/python lag_env.py` -- expected: første lager `.env`, andre forklarer hvorfor den ikke overskrives
- `cd app && .venv/bin/python manage.py migrate && .venv/bin/python manage.py makemigrations --check` -- expected: OK, «No changes detected»
- `cd app && .venv/bin/pytest` -- expected: alle grønne
- `cd app && .venv/bin/python testdata/lag_cv_pdf.py A && git checkout -- testdata/eksempler/A/cv.pdf` -- expected: kjører, og `cv.pdf` settes tilbake
- `git check-ignore app/.env app/db.sqlite3 app/.venv` -- expected: alle tre er ignorert

**Manual checks:**
- `runserver` og `curl -s -o /dev/null -w '%{http_code}' localhost:8000/` -- expected: 200 med Djangos velkomstside
