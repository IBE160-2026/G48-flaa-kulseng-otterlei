---
title: 'Story 0.1: Appen starter i testmodus etter README'
type: 'feature'
created: '2026-12-02'
status: 'in-progress'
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
- [ ] `app/requirements.txt` -- alle pakkene over med `==` -- låste versjoner (AD-18, #29)
- [ ] `app/.env.example` -- de seks variablene i AD-14 med verdiene derfra -- NFR-1
- [ ] `app/lag_env.py` -- `lag_env(mappe: Path) -> bool` og `main()`, bare standardbiblioteket (`secrets`, `base64`), så den virker før `pip install` -- AD-14
- [ ] `app/manage.py`, `app/config/{__init__,settings,urls,wsgi,asgi}.py` -- innstillingene fra AD-14, AD-11 (`AUTH_USER_MODEL`, bare `MinimumLengthValidator(8)`) og AD-19 (`BASE_DIR / "db.sqlite3"`). `urls.py` er tom til 0.3 og 2.2 -- FR-9
- [ ] `app/config/settings_test.py` -- setter testverdier i `os.environ` (hemmelig nøkkel, ny Fernet-nøkkel, `TESTMODUS=true`, tom API-nøkkel) før `from .settings import *` -- AD-17
- [ ] `app/kjerne/{__init__,apps,testmodus,database}.py` -- `er_testmodus()`, og `PRAGMA secure_delete = ON` koblet til `connection_created` i `KjerneConfig.ready()` -- AD-14, AD-19
- [ ] `app/kontoer/{__init__,apps,models}.py` + `migrations/0001_initial.py` -- `Bruker(AbstractBaseUser, PermissionsMixin)` med `email` (unik), `is_active`, `is_staff`, `date_joined`, og `BrukerManager` som normaliserer e-posten med små bokstaver og uten mellomrom først og sist -- AD-11
- [ ] `app/pytest.ini` -- `DJANGO_SETTINGS_MODULE = config.settings_test`, `addopts = --disable-socket` -- AD-17
- [ ] `app/kjerne/tests/`, `app/kontoer/tests/`, `app/tests/` -- tester for matrisen. Testene for «mangler nøkkel» og testmodus kjøres som underprosesser med eget miljø. I tillegg arkitekturtester som søker gjennom `app/**/*.py`: `os.environ`/`getenv` bare i `config/settings*.py` og `lag_env.py`, og `settings.TESTMODUS` bare i `kjerne/testmodus.py`. Tester også `requirements.txt` mot versjonene, `.env.example` mot AD-14, innstillingene, og at `secure_delete` er 1 -- NFR-2
- [ ] `app/testdata/lag_cv_pdf.py` -- bare kommentarer, se Code Map -- #29
- [ ] `README.md` -- «Kom i gang» (forutsetninger, stegene for macOS/Linux og Windows, testmodus og KI-modus, `pytest`, merknad om `cv.pdf`) og oppdatert mappestruktur -- NFR-1

**Acceptance Criteria:**
- Given en ny klone og Python 3.12+, when stegene i README følges fra `app/`, then svarer `runserver` på `localhost:8000` uten feil og uten `ANTHROPIC_API_KEY`
- Given `app/`, when `pytest` kjøres, then går alle testene mot Django 6.1 med pytest-django 4.14.0 og `--disable-socket` (#17). Feiler pytest-django, byttes det til `manage.py test`, og AD-17 og README oppdateres
- Given `requirements.txt`, when `python testdata/lag_cv_pdf.py A` kjøres, then virker den uten ekstra installasjon
- Given migreringene, when `migrate` og `makemigrations --check` kjøres, then finnes `kontoer.Bruker`, og det kommer ingen nye migreringer

## Implementation Notes

## Spec Change Log

## Review Triage Log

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
