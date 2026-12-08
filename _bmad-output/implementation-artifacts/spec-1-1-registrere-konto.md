---
title: 'Story 1.1: Registrere konto'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'ffa84e10303ae51cfec813003bd0acde8ac2943b'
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
- [x] `app/kjerne/grenser.py`, `kjerne/meldinger.py`, `config/settings.py` -- `PASSORD_MIN`, `BRUKER_FINNES`, `PASSORD_FOR_KORT`, `PERSONVERN_MANGLER` -- AD-15, AD-20
- [x] `app/kontoer/skjemaer.py` -- `RegistreringSkjema(forms.ModelForm)` for `Bruker` med `email`, `passord` (`PasswordInput(render_value=False)`) og `personvern` (`BooleanField`, `required` med `PERSONVERN_MANGLER`). `clean_email` normaliserer med `BrukerManager.normalize_email` og sjekker duplikat. `save()` bruker `set_password` -- FR-12, AD-11, #60
- [x] `app/kontoer/views.py` + `urls.py` -- `registrer` (GET/POST, `never_cache`, `login(request, bruker)` etter lagring, `IntegrityError` → `BRUKER_FINNES`) og `personvern` (`require_safe`, åpen) -- FR-12, AD-5
- [x] `app/kontoer/views.py` -- `min_konto` (`login_required`, `never_cache`, `require_safe`) som viser e-posten. Uten innlogging sender `login_required` til Djangos standard `LOGIN_URL` til 1.2 setter den -- beslutning over
- [x] `app/templates/kontoer/registrer.html`, `personvern.html` (maldelen), `personvern_side.html` (siden som tar inn maldelen), `min_konto.html` (h1 «Min konto» og e-posten) -- UX-DR26, UX-DR27
- [x] `app/config/urls.py`, `templates/kjerne/start.html` -- URL-ene og lenken «Registrer deg»
- [x] `app/kontoer/tests/test_registrering.py` -- hele matrisen, og at e-posten aldri står i unntak eller i svaret ved dobbel e-post utover feltet brukeren skrev -- FR-12, NFR-3
- [x] `docs/testplan.md`, `README.md` (mappestrukturen) -- manuell prøve av registreringen i nettleseren, også med tastatur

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

- `PASSORD_FOR_KORT` bygges med `PASSORD_MIN` (f-streng), så tallet står ett sted. Teksten sjekkes ordrett i `kjerne/tests/test_felles_konstanter.py`, sammen med de to andre meldingene og `PASSORD_MIN`.
- `clean_passord` sjekker bare lengden mot `PASSORD_MIN`, talt uten mellomrom først og sist (som i `kjerne/grenser.py`). Passordfeltet har `strip=False`, så passordet lagres slik det ble skrevet. `validate_password` kalles ikke, så ingen annen regel eller tekst utenfor `meldinger.py` kan komme inn (AD-20).
- E-postfeltet har `max_length=254` som modellen, og `error_messages={"unique": BRUKER_FINNES}`, så også modellens sjekk av unike felt gir samme melding hvis en annen forespørsel kommer imellom.
- Feltene rendres med Djangos widget, som selv gir `aria-invalid="true"` og `aria-describedby="id_<felt>_helptext id_<felt>_error"`. Malen bruker de samme id-ene. Passordet og avkrysningen har hjelpetekst («Minst 8 tegn.» og lenken til `/personvern/`), i tråd med M-12 i tilgjengelighetsgjennomgangen av UX. Lenken står under avkrysningen, ikke inne i `<label>`.
- Ny CSS: `.feltgruppe` (avstand mellom feltene) og `.avkrysning` (boks og etikett på linje, minst 44 px høy trykkflate).
- `kjerne/tests/test_sideramme.py::test_startsiden` sjekket «Innlogging kommer». Den linjen er fjernet, og lenken «Registrer deg» testes bare i `kontoer`.
- Ny arkitekturtest `test_kontoer_importerer_ingen_andre_apper` i `tests/test_arkitektur.py` (AD-2).
- Personvernteksten er Claudes utkast. Den nevner sletting i Min konto, som kommer i story 1.4 og 2.5, og testmodus.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-07): Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V). 18 funn: 7 rettet, 11 avvist.

| Funn | Påstand | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| E1 | Passord på 8 mellomrom godtas | low | Stemmer: `clean_passord` teller rå tegn, mens `kjerne/grenser.py` sier at lengder telles uten mellomrom først og sist. Rettingen er én linje | patch |
| B4 | `validate_password` i `clean_passord` er død kode | low | Stemmer: validatoren har samme grense. En ny validator ville gitt en regel FR-12 forbyr, med tekst utenfor `meldinger.py` (AD-20). Kallet slettes | patch |
| V1 | `error_messages={"unique": …}` på e-posten nås ikke av noen test | low | Forhåndsverifisert: testen for samtidig registrering lager kontoen etter `validate_unique` og treffer bare `IntegrityError`-grenen | patch |
| B6 | Mangler tester for `strip=False`, PUT, e-post over 254 tegn og `aria-describedby` på avkrysningen | low | Testene for mellomrom i passordet og `aria-describedby` på avkrysningen legges til (henger sammen med E1 og L-5). PUT og 254 tegn er Djangos egen oppførsel og avvises | patch (delvis) |
| B7 | Startsidelenken testes to steder, og kjerne-testen hardkoder `/registrer/` | low | Stemmer. Linjen i `test_sideramme.py` slettes, og testen i `kontoer` beholdes | patch |
| B1 | Personverntekst lover sletting i Min konto og at ny CV erstatter den gamle, som ikke finnes ennå | low | Stemmer, men teksten beskriver appen slik den blir i 1.4, 2.2 og 2.5. En merknad i malen sier at teksten må sjekkes igjen da | patch |
| B12 | «Enter sender skjemaet» i testplanen er tvetydig | low | Stemmer: Enter på lenken følger lenken. Teksten presiseres | patch |
| B2 | KI-logg mangler, og sprintstatus og spec er ulike | false | KI-loggen og sprintstatusen oppdateres i steg 5, før PR-en | reject |
| B3 | Feltmarkeringen er kopiert tre ganger i `registrer.html` | low | Stemmer, men det er én mal. Innloggingsskjemaet i 1.2 er det andre skjemaet, og der trekkes `templates/felles/felt.html` ut (ført i `deferred-work.md`) | reject |
| E2/B11 | `/min-konto/` uten innlogging gir 404 på `/accounts/login/` | low | Stemmer, men det er beslutningen i spec-en til 1.2 setter `LOGIN_URL` | reject |
| E3 | POST uten innlogging til `/min-konto/` gir 302, ikke 405 | false | Å sende til innlogging før metoden sjekkes er vanlig og avslører ingenting | reject |
| E4/B5 | Alle `IntegrityError` vises som «allerede registrert» | low | `email` er eneste unike felt, og alle andre felt har standardverdier, så ingen annen `IntegrityError` kan oppstå i dag. Rettingen ville lagt til en gren | reject |
| E5 | Samtidige registreringer på SQLite kan gi `OperationalError` | low | Lokal app med én bruker om gangen. Rettingen ville lagt til feilhåndtering for et tilfelle som ikke er vist | reject |
| B8 | Personvernsiden har ingen vei tilbake, og skjemaet mister det som er skrevet | low | Stemmer delvis: tilbakeknappen virker, men passordet og avkrysningen må fylles inn igjen. Rettingen er et UX-valg for gruppa | reject |
| B9 | `max_length=254` gjentar modellen | low | Kosmetisk. Verdien er den samme som `EmailField` i modellen | reject |
| B10 | «allerede registrert» avslører kontoer, og det finnes ingen begrensning på antall registreringer | false | Meldingen står ordrett i akseptansekriteriene. Begrensning på antall forsøk er utenfor FR-12 for en lokal app | reject |

Etter gjennomgangen fra Ole i PR #100 (2026-12-08):
- Funn 2: `createsuperuser` og `changepassword` godtok et passord på åtte mellomrom, fordi `MinimumLengthValidator` teller rå lengde. Rettet med `kontoer/validering.py` (`MinimumLengdeUtenMellomrom`) i `AUTH_PASSWORD_VALIDATORS`, med tester.
- Funn 3 (B8 over): lenken til personvernsiden åpnes nå i en ny fane, med «(åpnes i ny fane)» i lenketeksten, så skjemaet blir stående.
- Funn 1 følges opp i issue #103. Funn 4 er med vilje: spec-en er `done` når storyen er bygget, og sprintstatus står på `review` til PR-en er flettet.
