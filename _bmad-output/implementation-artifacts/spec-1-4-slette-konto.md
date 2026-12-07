---
title: 'Story 1.4: Slette konto'
type: 'feature'
created: '2026-12-07'
status: 'draft'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan ikke slette kontoen sin, og personverntekst i Min konto lover at det går (FR-17, NFR-2, SM-9).

**Approach:** Min konto får «Slett konto», som går til en egen bekreftelsesside på `/min-konto/slett-konto/` (`kontoer:slett_konto`) laget med `templates/felles/bekreftelse.html`. `GET` viser siden. `POST` kaller `kontoer/tjenester.py`, som logger ut, sletter alle øktene til brukeren og sletter `Bruker`, så `CASCADE` tar CV → Analyse → Brev/CVForbedring (AD-8, AD-11). Deretter kommer brukeren til Logg inn med «Kontoen din er slettet.».

## Boundaries & Constraints

**Always:**
- `login_required` og `never_cache` på viewet, bare `GET`, `HEAD` og `POST`. Ingen ID i adressen. Viewet sletter bare `request.user` (AD-10).
- Meldingen `KONTO_SLETTET = "Kontoen din er slettet."` står i `kjerne/meldinger.py` og legges inn *etter* utloggingen, fordi utloggingen tømmer økten (AD-20).
- `GET` og [Avbryt] sletter ingenting. [Avbryt] er en lenke til `kontoer:min_konto`.
- Slettingen skjer i `transaction.atomic`. Alle økter i `django_session` der `_auth_user_id` er brukerens ID, slettes, også fra andre nettlesere.
- Slettingen leser aldri de krypterte feltene, så den virker når CV-en ikke kan dekrypteres (AD-9). Ingen `pre_delete`/`post_delete`-mottakere på CV eller Analyse.
- `kontoer` importerer ingen andre apper, heller ikke i testene (AD-2, `test_kontoer_importerer_ingen_andre_apper`). Tester som trenger `CV` eller `Analyse`, ligger i `app/tests/`.

**Never:**
- Ingen dialogvindu eller JavaScript (EXPERIENCE.md:104).
- Ingen «myk» sletting eller deaktivering: raden i `Bruker` skal bort.
- Ingen ny migrering. Ingen endring av personverntekst i denne storyen.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vis siden | Innlogget, `GET` | 200, bekreftelsessiden. Ingenting slettet | — |
| Slett | Innlogget, `POST` med CSRF | Bruker, CV, Analyse, Brev og økter borte. 302 til `kontoer:logg_inn`, og Logg inn viser `KONTO_SLETTET` | — |
| Ikke innlogget | `GET` eller `POST` | 302 til Logg inn med `next`. Ingenting slettet | — |
| Avbryt | Lenken [Avbryt] | Går til Min konto. Ingenting slettet | — |
| Udekrypterbar CV | CV lagret med en annen nøkkel, `POST` | Slettingen virker, ingen `Dekrypteringsfeil` | — |
| Økt i en annen nettleser | To klienter innlogget som samme bruker, den ene sletter | Den andre klienten er ikke lenger innlogget, og raden i `django_session` er borte | — |
| E-posten etterpå | Etter sletting | E-posten finnes ikke som bytes i en kopi av databasen, og kan registreres på nytt | — |
| Annen bruker | To brukere, den ene sletter | Den andre brukeren og CV-en hennes finnes fortsatt | — |
| Feil metode | `PUT` | 405 | — |

</frozen-after-approval>

## Open Questions

1. Hvordan ser «Slett konto» ut i Min konto? Den legges uansett nederst, under personverntekst, i en egen seksjon med overskriften «Slett konto» (h2) og én setning: «Kontoen din og alt som er lagret, slettes for godt.»
   - **A:** En lenke som ser ut som en rød knapp (`knapp knapp--fare`). Faren er tydelig allerede i Min konto.
   - **B:** En lenke som ser ut som en grå knapp (`knapp knapp--sekundaer`). Rødt brukes bare for knappen som faktisk sletter, på bekreftelsessiden (DESIGN.md:183).
2. Hvilke tekster skal bekreftelsessiden ha? Forslag: tittel og h1 «Slett konto», teksten «Er du sikker? Dette kan ikke angres. Kontoen din, CV-en og alt annet som er lagret, slettes.», og den røde knappen «Slett konto».
   - **A:** Forslaget som det står.
   - **B:** Forslaget, men knappen heter «Ja, slett kontoen». Det skiller den tydeligere fra lenken i Min konto.

## Code Map

- `app/templates/felles/bekreftelse.html` -- finnes. `<form method="post" class="bekreftelse">` med `{% csrf_token %}`, og variablene `tekst`, `knapp`, `fare` (rød knapp) og `avbryt_url`. Har ingen h1, så siden må ha egen tittel og h1 og ta inn maldelen. Testet i `kjerne/tests/test_sideramme.py:202`
- `app/static/css/komponenter.css` -- `.knapp` (293), `.knapp--hoved` (313), `.knapp--sekundaer` (319), `.knapp--fare` (325), `.bekreftelse .knapperad` (574). Ingen ny CSS skal trengs
- `app/kontoer/views.py` -- `registrer`, `LoggInnView`, `logg_ut`, `min_konto` og `personvern`. Docstringen (22-24) sier at sletting går gjennom `tjenester.py`
- `app/kontoer/urls.py` -- `app_name = "kontoer"`
- `app/kontoer/tjenester.py` -- finnes ikke. Ny: `slett_konto(request)`
- `app/kontoer/models.py` -- `Bruker` (39). Ingen endring
- `app/dokumenter/models.py:21` -- `CV`: `OneToOneField(AUTH_USER_MODEL, CASCADE, related_name="cv")`, med `filnavn`/`tekst` som `KryptertTekstFelt` og `fil` som `KryptertBinaerFelt`
- `app/analyse/models.py` -- `Analyse` (14, OneToOne → CV), `Brev` (27) og `CVForbedring` (40, OneToOne → Analyse), alle med CASCADE
- `app/kjerne/felt.py:40` -- dekrypterer i `from_db_value`. Djangos `Collector` henter CV-rader med `.only(...)` når det ikke finnes signalmottakere, så de krypterte kolonnene leses ikke
- `app/kjerne/meldinger.py` -- `INNLOGGING_FEILET` (65), `OKT_UTLOPT` (66). Legg til `KONTO_SLETTET`
- `app/kjerne/database.py:8` -- `secure_delete` er på for hver tilkobling
- `app/kjerne/tests/test_kryptering.py:146` -- mønster for å søke etter bytes. Testdatabasen ligger i minnet, så den kopieres til fil med `connection.connection.backup(...)`. `:164` viser hvordan en udekrypterbar verdi lages med `override_settings(KRYPTERINGSNOKKEL=ny_nokkel())`
- `app/tests/test_arkitektur.py:143` -- `test_kontoer_importerer_ingen_andre_apper` skanner også `kontoer/tests/`
- `app/config/settings.py:172` -- `SESSION_ENGINE` er db. Øktene har ingen fremmednøkkel til brukeren, så de må dekodes (`get_decoded()["_auth_user_id"]`)
- `app/templates/kontoer/min_konto.html` -- seksjonen «Slett konto» kommer etter `{% include "kontoer/personvern.html" %}`

## Tasks & Acceptance

**Execution:**
- [ ] `app/kjerne/meldinger.py` -- legg til `KONTO_SLETTET`, og tekstene for siden og lenken hvis malene ikke har dem -- AD-20
- [ ] `app/kontoer/tjenester.py` -- `slett_konto(request)`: i `transaction.atomic`, lagre brukeren, `logout(request)`, slett øktene med samme `_auth_user_id` og slett `Bruker` -- AD-11, AD-2
- [ ] `app/kontoer/views.py` og `urls.py` -- `slett_konto`, `min-konto/slett-konto/`: `GET` viser siden, `POST` kaller tjenesten, legger inn meldingen og sender til `kontoer:logg_inn` -- FR-17
- [ ] `app/templates/kontoer/slett_konto.html` -- tittel og h1, og `{% include "felles/bekreftelse.html" %}` med `fare=True` og `avbryt_url` til Min konto -- UX-DR28
- [ ] `app/templates/kontoer/min_konto.html` -- seksjonen «Slett konto» etter svaret på spørsmål 1 -- UX-DR28
- [ ] `app/kontoer/tests/test_slett_konto.py` -- radene i matrisen som bare trenger `Bruker` og økter: vis siden, slett med melding (`follow=True`), ikke innlogget, avbryt, økt i en annen nettleser, annen bruker, registrere på nytt, PUT gir 405, `no-store`
- [ ] `app/tests/test_slett_konto_data.py` -- CASCADE for CV → Analyse → Brev/CVForbedring, udekrypterbar CV, og e-posten som bytes i en kopi av databasen (også CV-teksten)
- [ ] `docs/testplan.md` -- seksjonen «Story 1.4» med manuelle sjekker: hele flyten, Avbryt, bare tastatur, 320 px, mørk modus og tilbakeknappen etter sletting

**Acceptance Criteria:**
- Gitt at kontoen er slettet, når brukeren trykker tilbakeknappen til Min konto, så sendes brukeren til Logg inn (`no-store` og `login_required`).
- Gitt hele testsamlingen, når den kjøres, så er alt grønt, og `makemigrations --check` finner ingen endringer.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

Slettingen i tjenesten, i grove trekk:

```python
with transaction.atomic():
    bruker = request.user
    pk = str(bruker.pk)
    logout(request)
    for okt in Session.objects.all():
        if okt.get_decoded().get("_auth_user_id") == pk:
            okt.delete()
    bruker.delete()
```

`messages.success(request, KONTO_SLETTET)` kommer i viewet etter kallet. Etter `logout` har `request` en ny, tom økt, og `FallbackStorage` legger meldingen i kaka.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alt grønt
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»
