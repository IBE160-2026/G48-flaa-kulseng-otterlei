---
title: 'Story 2.2: Laste opp CV og se teksten'
type: 'feature'
created: '2026-12-07'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `les_cv` finnes (2.1), men brukeren kan ikke laste opp en CV. Det finnes ingen views for steg 1, ingen `siste_steg`, og `/` er fortsatt den enkle startsiden fra 0.3.

**Approach:** Lag `dokumenter.tjenester.lagre_cv`, steg 1 på `/cv/` med opplastingsskjema og CV-teksten i et redigerbart felt, `analyse.tjenester.siste_steg` og `/` i `analyse/` som sender brukeren til steget sitt. Krav: FR-1, FR-2, FR-12, FR-13, FR-14, FR-15, SM-8. Styres av AD-2, AD-8, AD-9, AD-10, AD-20, AD-22. Issue #74 og B11/B8b fra #63 tas med.

## Boundaries & Constraints

**Always:**
- `lagre_cv(bruker, filnavn, innhold)` er eneste sted som lagrer en opplastet CV. Den kaller `les_cv`, oversetter `InnlesingFeil` til `BrukerFeil(feil.melding)` uten å ta med det opprinnelige unntaket (`from None`, AD-9), sletter den gamle raden med `.only("pk")` og lager en ny i samme transaksjon (AD-8).
- Tom CV-tekst eller over `CV_TEKST_MAKS` etter `strip()` gir `BrukerFeil`, og ingenting lagres.
- Views fanger bare `BrukerFeil`, viser skjemaet på nytt med `form.add_error(None, …)` og status 200. Vellykket opplasting går til `GET /cv/` (Post/Redirect/Get, UX-DR35). Alle tekster i `kjerne/meldinger.py` (AD-20).
- `login_required` og `never_cache` på `/cv/` og `/`. Data hentes bare med `request.user`. Ingen URL har en ID (AD-10).
- `siste_steg(bruker)` gir 1 uten CV, 2 med CV, 3 med `Analyse` og 4 med `Brev`, uten å lese krypterte felt. Den er eneste sted steget regnes ut (AD-22).
- `dokumenter` importerer aldri `analyse` eller `ki`. `kontoer` importerer ingen andre apper (AD-2).
- Docstringen i hver ny modul og testfil nevner FR-ene og AD-ene.

**Never:**
- Ikke lagring av rettet tekst, «Bruk denne og gå videre», «Last opp ny», «Vil du bruke cv.pdf?» eller varselet om analysen (2.3). Ikke eksempelknapper (2.4) eller sletting (2.5).
- Ingen annen endring i innlogging, registrering eller Min konto (Epic 1) enn hvor brukeren sendes etterpå. Ikke views for steg 2–4.
- Ikke `TemporaryFileUploadHandler`, og dokumentinnhold aldri i økt, meldinger, logger, unntak eller URL-er.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Ingen CV | Innlogget, `GET /cv/` | Steg 1 med fremdriftslinjen og filfeltet | N/A |
| Gyldig fil | `cv.pdf` for A eller `cv.txt` for B | Lagret kryptert, 302 til `/cv/`, teksten vises under «Sjekk at teksten ble riktig» | N/A |
| Ny opplasting | Har CV (og `Analyse`) fra før | Gammel rad og `Analyse` slettet, én ny CV | N/A |
| Feil type | `.docx`, `.pdf` uten `%PDF-`, `.txt` med NUL-byte (#91) | 200, «Noe må rettes» | `FIL_FEIL_TYPE` |
| PDF uten tekst | Side uten tekst | 200, «Noe må rettes» | `PDF_UTEN_TEKST` |
| Fila over 5 MB | 5 MB + 1 byte (forespørselen under grensen) | 200, ingenting lagret | `FIL_FOR_STOR` fra `les_cv` |
| Forespørselen for stor | `CONTENT_LENGTH` over `FILE_UPLOAD_MAX_MEMORY_SIZE` | 200, ingenting lagret | `FIL_FOR_STOR` fra viewet (#74) |
| Ingen fil | `POST` uten fil | 200, feilen lenker til feltet | `CV_FIL_MANGLER` |
| Tom fil eller tom tekst | 0 byte, eller TXT med bare mellomrom | 200, ingenting lagret | `CV_TEKST_TOM` |
| For lang tekst | Over 30 000 tegn | 200, ingenting lagret | `CV_TEKST_FOR_LANG` |
| Ikke innlogget | `GET /cv/` eller `GET /` | 302 til `LOGIN_URL` | N/A |
| `/` innlogget | `siste_steg` 1 eller 2 / 3 / 4 | 302 til `/cv/` / `/resultat/` / `/resultat/brev/` | N/A |
| To brukere | Bruker 1 åpner `/cv/`, også med `?bruker=2` eller `/cv/2/` | Ser bare sin egen tekst, `/cv/2/` gir 404 | N/A |

**Beslutninger (Haakon, 2026-12-07):**
- ~~Epic 1 finnes ikke ennå. 2.2 bygges med `LOGIN_URL = "/logg-inn/"` …~~ Erstattet 2026-12-08: Epic 1 er flettet, og `LOGIN_URL = "kontoer:logg_inn"` finnes. 2.2 setter `LOGIN_REDIRECT_URL = "/"`, og `kontoer.views.registrer` sender til `/` både etter registrering og når brukeren allerede er logget inn (epic-2-context.md). Testene i `kontoer/` som venter Min konto, skrives om. Testene logger inn med `force_login`.
- Issue #91: `les_cv` avviser en `.txt` som inneholder NUL-byte med `FeilFiltype` («Bare PDF og TXT kan lastes opp.»), med test.
- Tekstene: knappen «Last opp», etiketten «CV-fil» med hjelpeteksten «PDF eller TXT, maks 5 MB.», `CV_FIL_MANGLER` = «Velg en PDF- eller TXT-fil.», `CV_TEKST_TOM` = «Vi fant ingen tekst i fila.» og `CV_TEKST_FOR_LANG` = «CV-teksten er lengre enn 30 000 tegn. Fjern noe av teksten og prøv igjen.»
- Spec-en beholdes samlet (omtrent 3 000 tokens).
- Epic 1 bygges før 2.2. Spec-en venter til da. (Gjort: Epic 1 ble flettet 2026-12-08.)

</frozen-after-approval>

## Code Map

- `app/dokumenter/pdf_innlesing.py` -- `les_cv`, `InnlesingFeil.melding`. `.txt` med NUL-byte (`b"\x00" in innhold`) gir `FeilFiltype` (#91).
- `app/dokumenter/models.py` -- `CV` (`bruker` OneToOne `related_name="cv"`, `filnavn`, `fil`, `tekst`). Ingen ny migrering.
- `app/analyse/models.py` -- `Analyse.cv`, `Brev.analyse`. `siste_steg` spør med `exists()` på koblingene.
- `app/kjerne/feil.py` (`BrukerFeil`), `kjerne/grenser.py` (`CV_FIL_MAKS_BYTE`, `CV_TEKST_MAKS`), `kjerne/meldinger.py` (`FIL_*`, `PDF_UTEN_TEKST` finnes, nye legges til).
- `app/config/settings.py:203-204` -- bare `MemoryFileUploadHandler`, `FILE_UPLOAD_MAX_MEMORY_SIZE = CV_FIL_MAKS_BYTE + 1 MB`. Over grensen kommer ingen fil i `request.FILES`. `:173-175`: `LOGIN_URL = "kontoer:logg_inn"`, `LOGIN_REDIRECT_URL = "kontoer:min_konto"` (endres til `"/"`, kommentaren på `:172` sier det), `LOGOUT_REDIRECT_URL = "kontoer:logg_inn"`.
- `app/kontoer/views.py:54` og `:67` -- `registrer` sender til `kontoer:min_konto` (allerede innlogget og etter registrering). Endres til `/`. Docstringen (linje 3-6, 15-16) også. Tester som venter Min konto: `kontoer/tests/test_innlogging.py:65, 114, 138, 153, 204, 212` og `test_registrering.py:113, 269`. `kontoer` skal fortsatt ikke importere andre apper: bruk `redirect("/")` eller `resolve_url(settings.LOGIN_REDIRECT_URL)`, ikke `analyse:start`.
- `app/config/urls.py` -- har `kjerne.urls` og `kontoer.urls` på `""`. Ta med `analyse.urls` og `dokumenter.urls`.
- `app/kjerne/urls.py`, `kjerne/views.py`, `templates/kjerne/start.html` -- fjern `start` (`/` flyttes til `analyse:start`). `dokumenter_uleselige` blir. Tester som bruker `kjerne:start` eller `/` som åpen side, må skrives om: `kjerne/tests/test_sideramme.py:239`, `test_topplinje.py:26, 37, 68`, `test_utlopt_okt.py:96` (bruk `/personvern/` som åpen side) og `kontoer/tests/test_registrering.py:338` (lenken til registreringen står på Logg inn). `/` krever nå innlogging, så besøkende havner på Logg inn, som lenker til registreringen.
- `app/kjerne/fremdrift.py:37-42` -- `STEG` har hardkodede stier (`kjerne/tests/test_fremdrift.py` sjekker dem). Steg 1 blir `reverse_lazy("dokumenter:cv")`. Steg 2–4 beholder stiene til viewene finnes (#63 B11).
- `app/templates/base.html` -- tar `skjema`, `aktivt_steg` og `siste_steg`. Feiloppsummeringen leser bare `skjema` (#63 B8b: 2.2 har ett skjema).
- `app/templates/felles/topplinje.html` -- appnavnet er en `<span class="topplinje-navn">`. Blir lenke til `/` (UX-DR3). `kjerne/tests/test_topplinje.py:27, 38, 49` sjekker at det ikke er en lenke, og må skrives om.
- `app/static/css/komponenter.css` -- `.felt`, `.etikett`, `.hjelpetekst`, `.feltfeil`, `.knapp--hoved`, `.knapperad`. Ingen ny CSS trengs.
- `app/dokumenter/tests/test_models.py` -- mønster for å lese kolonnene rått med `connection.cursor()`.
- `app/testdata/eksempler/A/cv.pdf`, `B/cv.txt` -- gyldige filer til testene.

## Tasks & Acceptance

**Execution:**
- [ ] `app/kjerne/meldinger.py` -- `CV_FIL_MANGLER`, `CV_TEKST_TOM`, `CV_TEKST_FOR_LANG` -- AD-20
- [ ] `app/dokumenter/pdf_innlesing.py` + `tests/test_pdf_innlesing.py` -- `.txt` med NUL-byte (UTF-16, binær fil) gir `FeilFiltype`, også med UTF-16-BOM -- issue #91, AD-13
- [ ] `app/dokumenter/tjenester.py` -- `lagre_cv` og `hent_cv(bruker) -> CV | None` -- FR-1, AD-8, AD-20
- [ ] `app/dokumenter/skjemaer.py` -- `CVOpplastingSkjema` med `fil` (`FileField`, `accept=".pdf,.txt,application/pdf,text/plain"`, `aria-describedby` til hjelpeteksten). Feilmeldingene `required`/`missing`/`invalid` er `CV_FIL_MANGLER`, og `empty` er `CV_TEKST_TOM` -- UX-DR8
- [ ] `app/dokumenter/views.py` + `urls.py` (`app_name="dokumenter"`, `cv/` → `cv`) -- se Design Notes -- FR-1, FR-13, FR-14, #74
- [ ] `app/templates/dokumenter/cv.html` -- steg 1, se Design Notes -- UX-DR8, UX-DR29
- [ ] `app/analyse/tjenester.py` (`siste_steg`), `views.py` (`start`), `urls.py` (`app_name="analyse"`, `""` → `start`) -- AD-22, UX-DR35
- [ ] `app/config/urls.py`, `config/settings.py` (`LOGIN_REDIRECT_URL = "/"`), `kontoer/views.py` (`registrer` sender til `/`), `kjerne/` (fjern `start`), `templates/felles/topplinje.html`, `kjerne/fremdrift.py` -- UX-DR3, UX-DR35, #63 B11
- [ ] Tester: `dokumenter/tests/test_tjenester.py`, `test_views.py`, `analyse/tests/test_tjenester.py`, `test_views.py`, oppdaterte kjerne-tester -- hele matrisen, de omskrevne testene i `kjerne/` og `kontoer/`, `never_cache`-hodet, klartekstsjekken av SQLite (filnavn, tekst og filinnhold finnes ikke rått i `dokumenter_cv`), og at `dokumenter` ikke importerer `analyse` -- SM-8
- [ ] `docs/testplan.md`, `deferred-work.md`, `README.md` -- se Design Notes

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` med `config.settings_test` gir ingen endringer.
- Given en `BrukerFeil` fra en ødelagt PDF, when den vises, then har verken unntaket, meldingen eller loggen filnavnet eller innholdet.

## Design Notes

**Viewet `/cv/`** (`require_http_methods(["GET", "POST"])`):
```python
if request.method == "POST":
    skjema = CVOpplastingSkjema(request.POST, request.FILES)
    if _for_stor(request):            # int(CONTENT_LENGTH or 0) > FILE_UPLOAD_MAX_MEMORY_SIZE
        skjema.add_error(None, meldinger.FIL_FOR_STOR)
    elif skjema.is_valid():
        fil = skjema.cleaned_data["fil"]
        try:
            lagre_cv(request.user, fil.name, fil.read())
            return redirect("dokumenter:cv")
        except BrukerFeil as feil:
            skjema.add_error(None, feil.melding)
```
Kontekst: `skjema`, `cv` (`hent_cv`), `aktivt_steg=1` og `siste_steg=1`. `siste_steg` er 1 til Epic 3 lager `/analyse/`, så fremdriftslinjen ikke lenker til en side som ikke finnes.

**Malen:** `h1` «Hvilken CV vil du bruke?», ingressen «Last opp CV-en din, så henter vi ut teksten.», så skjemaet (`enctype="multipart/form-data"`, `POST`, etikett, hjelpetekst, filfelt med `aria-invalid` og feltfeil når feltet har feil, knappen «Last opp»). Med CV: `h2` «Sjekk at teksten ble riktig», filnavnet og `<textarea class="felt">` med teksten. Den har ingen lagreknapp, fordi lagring av rettet tekst kommer i 2.3.

**`/`:** besøkende går til `redirect_to_login`. Innloggede går til `dokumenter:cv` når `siste_steg` er 1 eller 2. Ellers går de til stien for steget i `kjerne.fremdrift.STEG`.

**Dokumentasjon:**
- `deferred-work.md`: stiene for steg 2–4 til `reverse()` og videresending fra steg som ikke kan nås (Epic 3–5), størrelsessjekk i nettleseren (NFR-3), og flere skjemaer i steg 1 (2.3/2.4, #63 B8b).
- `docs/testplan.md`: manuell prøve av opplasting av A, B og C i nettleseren, og at `/`, innlogging og registrering havner i steg 1.
- `README.md`: linje 53 beskriver startsiden med «Registrer deg» og «Logg inn». Nå sender `/` til Logg inn, og etter innlogging til steg 1.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

## Spec Change Log

## Review Triage Log
