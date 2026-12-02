# Epic 0 Context: Appen kan startes og testes

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Sensor skal kunne klone repoet, følge README og starte appen lokalt i testmodus uten API-nøkkel eller betalte tjenester, og kjøre alle testene med én kommando. Epicet lager også Django-prosjektet i `app/` og fellesdelene (kjerne, KI-grensesnitt, sideramme, designtokens, testfiksturer, tomme modeller) som alle de andre vertikale snittene bygger på. Hele epicet flettes før noen andre epics startes, så tre personer kan bygge parallelt uten å kollidere på migreringer og felles filer.

## Stories

- Story 0.1: Appen starter i testmodus etter README
- Story 0.2: Testene kjører automatisk på GitHub
- Story 0.3: Felles sideramme og designtokens
- Story 0.4: Felles kjerne og KI-grensesnitt

## Requirements & Constraints

- **Kjørbar for sensor:** oppstart på under 15 minutter. README beskriver `venv`, `pip install`, `lag_env.py`, `migrate`, `runserver` og `pytest`, alt kjørt fra `app/`, og forklarer testmodus og KI-modus.
- **Testmodus:** på når `ANTHROPIC_API_KEY` er tom eller `TESTMODUS=true`. Ingen KI-kall i testmodus. Banneret vises på alle sider, også før innlogging, og aldri i KI-modus.
- **Tester:** én kommando, uten nettverk og nøkkel. CI (GitHub Actions) kjører de samme stegene med Python 3.12 for hver pull request mot `main`, uten hemmeligheter.
- **Sikkerhet:** hemmeligheter bare i `app/.env` (gitignorert sammen med `app/db.sqlite3` og venv). `.env.example` har alle variablene uten ekte verdier. Dokumentinnhold skal ikke kunne leses i klartekst i databasefilen.
- **Grensesnitt:** norsk tekst overalt. WCAG 2.1 AA der det er rimelig: virker fra 320 px og 200 % zoom uten vannrett rulling, trykkflater minst 44 × 44 px, synlig fokus. Det som pytest ikke kan måle, sjekkes for hånd og føres i `docs/testplan.md`.
- **Sporbarhet:** docstringen i hver ny modul og testfil nevner FR-ene eller AD-ene den realiserer.
- **PDF-testdata:** `cv.pdf` blir ikke lik byte for byte på tvers av maskiner, så ingen test sammenligner den slik.

## Technical Decisions

- **Lagdeling:** Django 6.1.3-monolitt: views → tjenester → modeller og porter. Views kaller bare tjenester og skjemaer. Bare appen som eier en modell, skriver til den. `nokkelord/` er ren Python uten Django, og `kontoer` importerer ingen andre apper.
- **Stack:** låste versjoner i `app/requirements.txt` (Django 6.1.3, anthropic 2.8.0, cryptography 50.0.2, pdfplumber 0.11.10, fpdf2 2.9.0, fonttools 4.68.0, pydantic 2.14.3, python-dotenv 1.2.4, pytest 9.2.0, pytest-django 4.14.0, pytest-socket 0.8.1). Python 3.12+.
- **Konfigurasjon:** miljøvariabler leses bare i `config/settings.py`. Mangler `DJANGO_SECRET_KEY` eller `KRYPTERINGSNOKKEL`, stopper appen og viser `python lag_env.py`. `settings.TESTMODUS` leses bare av `kjerne.testmodus.er_testmodus()`. `lag_env.py` overskriver aldri en eksisterende `.env`.
- **Database:** SQLite i `app/db.sqlite3` med `PRAGMA secure_delete = ON` ved hver tilkobling. `AUTH_USER_MODEL = "kontoer.Bruker"` (e-post som brukernavn) i første migrering. Tomme skjeletter: `CV` (`dokumenter`) → `Analyse` → `Brev` og `CVForbedring` (`analyse`), hvert ledd `OneToOne` med `CASCADE`.
- **`kjerne/`:** krypterte felttyper med Fernet (`KryptertTekstFelt`, `KryptertJSONFelt`, `KryptertBinaerFelt`), `BrukerFeil` og `Dekrypteringsfeil` (fanges av mellomvare), alle norske tekster i `meldinger.py`, alle grenser i `grenser.py`, `TextChoices` i `valg.py`, `ki_las(bruker_id)` (lås i minnet per bruker) og `normaliser(tekst)` i `tekst.py`.
- **KI-grensesnitt:** `ki/port.py` har `KIKlient` med nøyaktig fire operasjoner (`gap_analyse`, `brev`, `cv_forbedring`, `nokkelord_forklaring`), typene i `ki/modeller.py` og `nokkelord/modeller.py`, og `KIFeil` med seks underklasser. `ki.hent_klient()` er eneste vei til en klient og kalles alltid gjennom modulen.
- **Testing:** `pytest` med `pytest-django` og `--disable-socket`. Fiksturen `falsk_ki` i `app/conftest.py` er eneste lovlige måte å bytte KI-klient på. Testinnstillingene tvinger testmodus og egen krypteringsnøkkel.
- **Feilkontrakt:** tjenester kaster `BrukerFeil`, og views viser skjemaet på nytt med feilen og status 200.
- **Maler og statiske filer:** alle sider arver fra `templates/base.html`. Gjenbrukbare maldeler ligger i `templates/felles/` og tas inn med `{% include %}`, aldri kopiert. CSS i `static/css/tokens.css` og `komponenter.css`, vanlig JavaScript i `static/js/` uten byggesteg eller CDN. Ingen `|safe` på bruker- eller KI-tekst. Banneret kommer fra en context processor.
- **Navn:** norske navn uten æ, ø og å i koden. URL-er har navnerom (`<app>:<handling>`).

## UX & Interaction Patterns

- **Tokens:** alle verdier fra DESIGN.md som CSS-variabler på `:root`, med `-dark`-varianter under `prefers-color-scheme: dark`. Størrelser i `rem`, systemskrift. Flatt uten skygger. Lenker alltid understreket. Rødt bare for sletting og feil.
- **Sideramme:** «Hopp til innhold», `<header>` (banner over topplinje), `<nav aria-label="Fremdrift">` på stegsider og `<main>` med én `h1`. Unik `<title>` per side, med «Feil: » først ved skjemafeil.
- **Oppsett:** én midtkolonne på maks 720 px. Én fylt hovedknapp per steg. Fokusring 2 px aksent med 2 px avstand.
- **Fremdriftslinje:** `<ol>` med fire steg. Fullførte steg er lenker, det aktive har `aria-current="step"`, og låste steg er tekst med skjult forklaring.
- **Feiloppsummering:** «Noe må rettes» øverst i `main` med lenke til hvert felt og fokus på boksen.
- **Venting:** KI-knappen får `aria-disabled="true"` (ikke `disabled`), viser «Jobber …», beholder fargene og stopper nye trykk. Teksten skrives i et `aria-live`-område som finnes fra start.
- **Uten JavaScript:** appen skal i hovedsak virke uten.

## Cross-Story Dependencies

- Story 0.1 kommer først. Deretter kan 0.2, 0.3 og 0.4 bygges samtidig, siden de rører hver sine filer.
- Story 0.3 bruker `er_testmodus()` fra 0.1. Lenkene i topplinjen for innloggede brukere kommer i Epic 1 og 2.
- Utsatt fra 0.1 til 0.4: sjekk ved oppstart at `KRYPTERINGSNOKKEL` er en gyldig Fernet-nøkkel.
- Før en pull request med migreringer flettes, hentes `main` inn og ikke-flettede migreringer lages på nytt. Flettede migreringer endres aldri.
- Alle andre epics venter til hele Epic 0 er flettet.
