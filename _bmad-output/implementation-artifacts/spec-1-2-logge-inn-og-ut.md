---
title: 'Story 1.2: Logge inn og ut'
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

**Problem:** En registrert bruker kan ikke logge inn igjen eller logge ut. `/min-konto/` uten innlogging gir 404, fordi `LOGIN_URL` ikke er satt, og topplinjen viser bare appnavnet.

**Approach:** Lag `/logg-inn/` og `/logg-ut/` (bare `POST`) med Djangos `LoginView` og `LogoutView`, sett `LOGIN_URL`, `LOGIN_REDIRECT_URL` og `LOGOUT_REDIRECT_URL`, vis «Min konto» og «Logg ut» i topplinjen, og vis meldingen om utløpt økt. Krav: FR-13, FR-14. Styres av AD-10, AD-11, AD-20. Issue #60 og punktet om `templates/felles/felt.html` i `deferred-work.md` tas med.

## Boundaries & Constraints

**Always:**
- Feil e-post og feil passord gir nøyaktig samme melding, «Feil e-post eller passord.» (`INNLOGGING_FEILET` i `kjerne/meldinger.py`), i feiloppsummeringen. Det er status 200, og passordet fylles aldri inn igjen.
- E-post med mellomrom først og sist og store bokstaver logger inn (#60, AD-11). `Bruker.objects.get_by_natural_key` normaliserer allerede.
- Innlogging sender til `next` hvis den er en trygg adresse, ellers til Min konto (`LOGIN_REDIRECT_URL = "kontoer:min_konto"`). Utlogging er bare `POST`, og sender til Logg inn (`LOGOUT_REDIRECT_URL`). `LOGIN_URL = "kontoer:logg_inn"`.
- Meldingen om utløpt økt («Du ble logget ut. Logg inn igjen. Det du limte inn, ble ikke lagret.», `OKT_UTLOPT`) vises bare når nettleseren sendte en `sessionid` som ikke finnes eller er utløpt. Uten øktkake vises ingen melding.
- `login_required` og `never_cache` på alle views med brukerdata, og `never_cache` på Logg inn.
- `kontoer` importerer ingen andre apper (AD-2). Docstringen i hver ny modul og testfil nevner FR-ene og AD-ene.

**Never:**
- Ikke sletting av konto (1.4), personverntekst i Min konto (1.3), eller `/` i `analyse/` (2.2).
- Ikke «husk meg», glemt passord eller begrensning på antall forsøk.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Skjemaet | `GET /logg-inn/` | E-post (`autocomplete="email"`, `type="email"`), Passord (`autocomplete="current-password"`), knappen «Logg inn», lenke til registreringen | N/A |
| Riktig | Riktig e-post og passord | 302 til `/min-konto/`, topplinjen viser «Min konto» og «Logg ut» | N/A |
| Mellomrom og store bokstaver | «  Emma@Eksempel.NO » og riktig passord | Logget inn (#60) | N/A |
| Med `next` | `/logg-inn/?next=/min-konto/`, og `next=https://annen.no/` | Til `/min-konto/`. Den eksterne adressen ignoreres | N/A |
| Feil passord / ukjent e-post | Feil passord, eller e-post som ikke finnes | 200, samme tekst i begge tilfeller, ingen innlogging | `INNLOGGING_FEILET` |
| Allerede innlogget | `GET /logg-inn/` | 302 til `/min-konto/` | N/A |
| Logg ut | `POST /logg-ut/` | Utlogget, 302 til `/logg-inn/` | N/A |
| Logg ut med GET | `GET /logg-ut/` | 405, fortsatt innlogget | N/A |
| Ikke innlogget | `GET /min-konto/` uten øktkake | 302 til `/logg-inn/?next=/min-konto/`, ingen melding | N/A |
| Utløpt økt | Logget inn, økten slettet i databasen, så `POST`/`GET` til `/min-konto/` | 302 til Logg inn, som viser `OKT_UTLOPT` én gang | N/A |
| Tilbakeknappen | `/min-konto/` og `/logg-inn/` | `Cache-Control` har `no-store` | N/A |

**Beslutninger (Haakon, 2026-12-07):**
- Tekstene: overskriften og tittelen «Logg inn». Lenken på Logg inn er «Har du ikke en konto? Registrer deg», og lenken på Registrer er «Har du allerede en konto? Logg inn». Startsiden får «Logg inn» ved siden av «Registrer deg». Topplinjen viser ingen lenker for besøkende, bare appnavnet.
- Spec-en beholdes samlet (omtrent 2 500 tokens).

</frozen-after-approval>

## Code Map

- `app/kontoer/models.py` -- `BrukerManager.get_by_natural_key` normaliserer e-posten, så Djangos `ModelBackend` takler #60. Ikke endre.
- `app/kontoer/skjemaer.py` -- `RegistreringSkjema`. Legg til `InnloggingSkjema(AuthenticationForm)`: `username` som `forms.EmailField` med etiketten «E-post» og `autocomplete="email"`, passord med `current-password`, og `error_messages` med `invalid_login` og `inactive` = `INNLOGGING_FEILET`.
- `app/kontoer/views.py`, `urls.py` -- `registrer`, `personvern`, `min_konto`. Legg til `logg_inn` (`LoginView` med `redirect_authenticated_user=True`, mal `kontoer/logg_inn.html`, `extra_context`, eller en klasse som gir skjemaet som `skjema`) og `logg_ut` (`LogoutView`, bare `POST` fra Django 5).
- `app/templates/base.html` -- feiloppsummeringen leser `skjema`. `LoginView` gir `form`, så malen eller viewet må gi skjemaet videre som `skjema`. Ingen Django-meldinger vises i dag. Legg til `templates/felles/meldinger.html` (`role="status"`) øverst i `<main>`, under feiloppsummeringen. Story 1.4 trenger den også.
- `app/templates/kontoer/registrer.html` -- feltmarkeringen er kopiert tre ganger. Trekk den ut til `templates/felles/felt.html` (etikett, felt, hjelpetekst `<auto_id>_helptext`, feilblokk `<auto_id>_error`) og bruk den i begge skjemaene. Avkrysningen kan beholde sin egen markering. Testene i `kontoer/tests/test_registrering.py` må fortsatt gå gjennom uendret.
- `app/templates/felles/topplinje.html` + `static/css/komponenter.css` (`.topplinje-*`) -- appnavnet er en `<span>`. For innloggede: lenken «Min konto» og et `POST`-skjema med knappen «Logg ut», som ser ut som en lenke, med minst 44 px trykkflate og uten hamburgermeny (UX-DR3). Appnavnet gjøres ikke om til lenke (2.2).
- `app/kjerne/mellomvare.py` -- legg til `UtloptOktMellomvare`, se Design Notes. Registreres i `MIDDLEWARE` rett etter `MessageMiddleware`.
- `app/config/settings.py` -- `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`, `MIDDLEWARE`.
- `app/kontoer/tests/test_registrering.py:475-478` -- `test_min_konto_krever_innlogging` sammenligner med `settings.LOGIN_URL`, som nå er et URL-navn. Bruk `resolve_url`/`reverse`.
- `app/templates/kjerne/start.html` -- lenken «Registrer deg». Legg til «Logg inn».
- `_bmad-output/implementation-artifacts/deferred-work.md` -- punktet om `felles/felt.html` (1.1) og om `LOGIN_URL` (2.2) løses her. Skriv en statuslinje på begge.

## Tasks & Acceptance

**Execution:**
- [ ] `app/kjerne/meldinger.py` -- `INNLOGGING_FEILET`, `OKT_UTLOPT` -- AD-20, UX-DR34
- [ ] `app/templates/felles/felt.html` + `kontoer/registrer.html` -- felles feltmarkering, som også brukes i registreringen -- deferred-work (1.1, B3)
- [ ] `app/kontoer/skjemaer.py`, `views.py`, `urls.py`, `templates/kontoer/logg_inn.html` -- Logg inn og Logg ut, og lenkene mellom Logg inn og Registrer -- FR-13, #60
- [ ] `app/kjerne/mellomvare.py`, `config/settings.py` -- `UtloptOktMellomvare` og innstillingene -- FR-13, UX-DR34
- [ ] `app/templates/felles/meldinger.html`, `base.html`, `felles/topplinje.html`, `static/css/komponenter.css`, `kjerne/start.html` -- meldinger, topplinjen og startsiden -- UX-DR3
- [ ] Tester: `app/kontoer/tests/test_innlogging.py` (hele matrisen), `kjerne/tests/` (mellomvaren og topplinjen for besøkende og innloggede), og oppdatert `test_registrering.py` -- FR-13, FR-14
- [ ] `docs/testplan.md`, `deferred-work.md`, `README.md` -- manuelle sjekker av Logg inn og Logg ut, også med tastatur og tilbakeknappen

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` med `config.settings_test` gir ingen endringer.
- Given en innlogget bruker, when hen logger ut og trykker tilbakeknappen, then viser nettleseren ikke Min konto fra hurtigbufferen (manuell sjekk i testplanen).

## Design Notes

**Utløpt økt:** Når en `sessionid` ikke finnes i databasen, sletter `SessionMiddleware` kaka i svaret på den første forespørselen. Innloggingssiden ser den derfor aldri. Meldingen må legges inn på den første forespørselen:
```python
class UtloptOktMellomvare:          # etter MessageMiddleware
    def __call__(self, request):
        kake = request.COOKIES.get(settings.SESSION_COOKIE_NAME)
        utlopt = bool(kake) and not request.session.exists(kake)
        svar = self.get_response(request)
        if utlopt and svar.status_code == 302 and svar.url.startswith(resolve_url(settings.LOGIN_URL)):
            messages.info(request, meldinger.OKT_UTLOPT)
        return svar
```
Meldingen lagres i kaka for meldinger (`FallbackStorage`), ikke i økten, så den overlever at økten er tom.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

## Spec Change Log

## Review Triage Log
