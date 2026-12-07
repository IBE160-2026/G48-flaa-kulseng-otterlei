---
title: 'Story 1.1: Registrere konto'
type: 'feature'
created: '2026-12-07'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Ingen kan lage en konto. Alle andre epics trenger en innlogget bruker, og personvernsiden som Min konto skal bruke, finnes ikke.

**Approach:** Lag `/registrer/` i `kontoer/` med E-post, Passord og avkrysning for personvern, og den åpne siden `/personvern/` med maldelen `templates/kontoer/personvern.html`. Vellykket registrering lager kontoen, logger inn og sender videre. Krav: FR-12, NFR-3, NFR-4. Styres av AD-2, AD-5, AD-11, AD-15, AD-20. Issue #60 tas med.

## Boundaries & Constraints

**Always:**
- E-posten normaliseres (`strip()` og små bokstaver) **før** valideringen, så «  Emma@Eksempel.NO » godtas og lagres som `emma@eksempel.no` (#60, AD-11). Feltet er Djangos `forms.EmailField`.
- Finnes e-posten fra før etter normalisering, gir det «Denne e-posten er allerede registrert.» ved feltet, og ingen konto lages. En `IntegrityError` fra samtidige forespørsler gir samme melding.
- Passord under 8 tegn gir «Passordet må ha minst 8 tegn.». Ingen andre passordregler (FR-12). Grensen `PASSORD_MIN = 8` ligger i `kjerne/grenser.py`, og `AUTH_PASSWORD_VALIDATORS` bruker den. Passordet lagres med `set_password` (PBKDF2).
- Uten avkrysning: «Du må krysse av for at du har lest om personvern.». Alle tekster i `kjerne/meldinger.py` (AD-20).
- Feil vises i feiloppsummeringen og ved feltet med `aria-invalid="true"` og `aria-describedby`, status 200. Passordet fylles aldri inn igjen i skjemaet.
- `kontoer` importerer ingen andre apper (AD-2). Personverntekst står bare i maldelen (AD-15), og ingen `|safe` på brukertekst.
- Docstringen i hver ny modul og testfil nevner FR-ene og AD-ene.

**Never:**
- Ikke innlogging, utlogging, topplinjen med «Min konto»/«Logg ut», eller lenke til Logg inn (1.2). Ikke sletting (1.4). Ikke `LOGIN_URL`/`LOGIN_REDIRECT_URL` (1.2/2.2).
- Ikke to passordfelt, e-postbekreftelse eller passordstyrke.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Skjemaet | `GET /registrer/` | E-post (`autocomplete="email"`), Passord (`autocomplete="new-password"`), avkrysningen med lenke til `/personvern/`, knappen «Registrer» | N/A |
| Gyldig | `emma@eksempel.no`, 8 tegn, avkrysset | Konto laget, innlogget, 302 til `/min-konto/` | N/A |
| Mellomrom og store bokstaver | «  Emma@Eksempel.NO » | Lagret som `emma@eksempel.no` | N/A |
| Dobbel e-post | `EMMA@eksempel.no` finnes som `emma@eksempel.no` | 200, ingen ny konto | `BRUKER_FINNES` |
| Kort passord | 7 tegn | 200, ingen konto | `PASSORD_FOR_KORT` |
| Uten avkrysning | Ikke krysset av | 200, ingen konto | `PERSONVERN_MANGLER` |
| Ugyldig e-post | `emma@` | 200, Djangos melding på norsk | N/A |
| Personvern | `GET /personvern/` uten innlogging | 200 med maldelen | N/A |
| Allerede innlogget | `GET /registrer/` | 302 til `/min-konto/` | N/A |
| Min konto | Innlogget, `GET /min-konto/` | 200 med e-posten til den som er innlogget | N/A |
| Passordet i databasen | Etter registrering | `password` starter med `pbkdf2_sha256$`, og passordet finnes ikke i klartekst | N/A |

**Beslutninger (Haakon, 2026-12-07):**
- 1.1 lager en enkel `/min-konto/` (`kontoer:min_konto`, `login_required`, `never_cache`) som viser e-posten til den som er logget inn. Registreringen sender dit. Story 1.3 legger til personverntekst fra maldelen og testene sine.
- Spec-en beholdes samlet (omtrent 2 200 tokens).

</frozen-after-approval>

## Code Map

- `app/kontoer/models.py` -- `Bruker` og `BrukerManager.normalize_email` (strip + små bokstaver). `create_user(email, password)`. Ingen ny migrering.
- `app/kontoer/tests/test_models.py` -- tester av normaliseringen. Ikke endre.
- `app/config/settings.py:155-160` -- `AUTH_PASSWORD_VALIDATORS` med `min_length: 8`. Bytt tallet til `PASSORD_MIN`. Importen fra `kjerne.grenser` finnes allerede (linje 16).
- `app/config/urls.py` -- har bare `kjerne.urls`. Legg til `kontoer.urls` (`app_name="kontoer"`).
- `app/kjerne/meldinger.py`, `kjerne/grenser.py` -- nye konstanter. `kjerne/tests/test_felles_konstanter.py` kan ha en liste over konstantene som må oppdateres.
- `app/templates/base.html` -- `skjema` gir «Feil: » i tittelen og feiloppsummeringen. Uten `aktivt_steg` vises ingen fremdriftslinje.
- `app/templates/felles/feiloppsummering.html` -- lenker feltfeil til `#{{ felt.auto_id }}`.
- `app/templates/kjerne/start.html` -- «Innlogging kommer snart.» byttes til en lenke «Registrer deg» til `kontoer:registrer`. `kjerne` lenker med URL-navnet og importerer ikke `kontoer`.
- `app/static/css/komponenter.css` -- `.felt`, `.etikett`, `.hjelpetekst`, `.feltfeil`, `.knapp--hoved`. Avkrysningsboksen kan trenge en liten regel (`.avkrysning`) med minst 44 px trykkflate.

## Tasks & Acceptance

**Execution:**
- [ ] `app/kjerne/grenser.py`, `kjerne/meldinger.py`, `config/settings.py` -- `PASSORD_MIN`, `BRUKER_FINNES`, `PASSORD_FOR_KORT`, `PERSONVERN_MANGLER` -- AD-15, AD-20
- [ ] `app/kontoer/skjemaer.py` -- `RegistreringSkjema(forms.ModelForm)` for `Bruker` med `email`, `passord` (`PasswordInput(render_value=False)`) og `personvern` (`BooleanField`, `required` med `PERSONVERN_MANGLER`). `clean_email` normaliserer med `BrukerManager.normalize_email` og sjekker duplikat. `save()` bruker `set_password` -- FR-12, AD-11, #60
- [ ] `app/kontoer/views.py` + `urls.py` -- `registrer` (GET/POST, `never_cache`, `login(request, bruker)` etter lagring, `IntegrityError` → `BRUKER_FINNES`) og `personvern` (`require_safe`, åpen) -- FR-12, AD-5
- [ ] `app/kontoer/views.py` -- `min_konto` (`login_required`, `never_cache`, `require_safe`) som viser e-posten. Uten innlogging sender `login_required` til Djangos standard `LOGIN_URL` til 1.2 setter den -- beslutning over
- [ ] `app/templates/kontoer/registrer.html`, `personvern.html` (maldelen), `personvern_side.html` (siden som tar inn maldelen), `min_konto.html` (h1 «Min konto» og e-posten) -- UX-DR26, UX-DR27
- [ ] `app/config/urls.py`, `templates/kjerne/start.html` -- URL-ene og lenken «Registrer deg»
- [ ] `app/kontoer/tests/test_registrering.py` -- hele matrisen, og at e-posten aldri står i unntak eller i svaret ved dobbel e-post utover feltet brukeren skrev -- FR-12, NFR-3
- [ ] `docs/testplan.md`, `README.md` (mappestrukturen) -- manuell prøve av registreringen i nettleseren, også med tastatur

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` med `config.settings_test` gir ingen endringer.
- Given personvernsiden, when den leses, then forklarer den alle punktene i UX-DR27: hva som lagres (siste CV, CV-tekst, annonse og resultat, kryptert), hvor lenge (til brukeren sletter det), hva som sendes til KI (CV-tekst, annonse og valg, aldri e-post og passord), at CV-teksten sendes med navn og kontaktinformasjon som kan fjernes når den rettes, at KI-tjenesten er Claude fra Anthropic, og at alt kan slettes når som helst.

## Design Notes

- **Normalisering før validering (#60):** `EmailField` fjerner mellomrom først og sist før valideringen (`strip=True`), og `clean_email` gjør resten med `BrukerManager.normalize_email`. Ikke kall `Bruker.full_clean()` på rå e-post, fordi den avviser mellomrom før `clean()` normaliserer.
- **Personverntekst:** Claude skriver et utkast ut fra punktene over, i korte avsnitt med overskrifter. Gruppa leser det i PR-en.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

## Spec Change Log

## Review Triage Log
