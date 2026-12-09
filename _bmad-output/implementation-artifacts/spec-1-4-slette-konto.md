---
title: 'Story 1.4: Slette konto'
type: 'feature'
created: '2026-12-07'
status: 'done'
baseline_commit: '56456a771a2408f5ee90f6ea3b81685597616535'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan ikke slette kontoen sin, og personverntekst i Min konto lover at det går (FR-17, NFR-2, SM-9).

**Approach:** Min konto får «Slett konto», som går til en egen bekreftelsesside på `/min-konto/slett-konto/` (`kontoer:slett_konto`) laget med `templates/felles/bekreftelse.html`. `GET` viser siden. `POST` kaller `kontoer/tjenester.py`, som logger ut, sletter alle øktene til brukeren og sletter `Bruker`, så `CASCADE` tar CV → Analyse → Brev/CVForbedring (AD-8, AD-11). Deretter kommer brukeren til Logg inn med «Kontoen din er slettet.».

**Beslutninger (Haakon 2026-12-07):**
- **1B:** Min konto har nederst, under personverntekst, en seksjon med h2 «Slett konto», setningen «Kontoen din og alt som er lagret, slettes for godt.» og en lenke til `kontoer:slett_konto` som ser ut som en grå knapp (`knapp knapp--sekundaer`) med teksten «Slett konto». Rødt brukes bare på bekreftelsessiden.
- **2A:** Bekreftelsessiden har tittel og h1 «Slett konto», teksten «Er du sikker? Dette kan ikke angres. Kontoen din, CV-en og alt annet som er lagret, slettes.» og den røde knappen «Slett konto».
- Spec-en beholdes samlet (omtrent 2 300 tokens).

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
- [x] `app/kjerne/meldinger.py` -- legg til `KONTO_SLETTET`, og tekstene for siden og lenken hvis malene ikke har dem -- AD-20
- [x] `app/kontoer/tjenester.py` -- `slett_konto(request)`: lagre brukeren, i `transaction.atomic` slett øktene med samme `_auth_user_id` og `Bruker`, og kall `logout(request)` etter transaksjonen (endret etter B1) -- AD-11, AD-2
- [x] `app/kontoer/views.py` og `urls.py` -- `slett_konto`, `min-konto/slett-konto/`: `GET` viser siden, `POST` kaller tjenesten, legger inn meldingen og sender til `kontoer:logg_inn` -- FR-17
- [x] `app/templates/kontoer/slett_konto.html` -- tittel og h1, og `{% include "felles/bekreftelse.html" %}` med `fare=True` og `avbryt_url` til Min konto -- UX-DR28
- [x] `app/templates/kontoer/min_konto.html` -- seksjonen «Slett konto» etter beslutning 1B -- UX-DR28
- [x] `app/kontoer/tests/test_slett_konto.py` -- radene i matrisen som bare trenger `Bruker` og økter: vis siden, slett med melding (`follow=True`), ikke innlogget, avbryt, økt i en annen nettleser, annen bruker, registrere på nytt, PUT gir 405, `no-store`
- [x] `app/tests/test_slett_konto_data.py` -- CASCADE for CV → Analyse → Brev/CVForbedring, udekrypterbar CV, og e-posten som bytes i en kopi av databasen (også CV-teksten)
- [x] `docs/testplan.md` -- seksjonen «Story 1.4» med manuelle sjekker: hele flyten, Avbryt, bare tastatur, 320 px, mørk modus og tilbakeknappen etter sletting

**Acceptance Criteria:**
- Gitt at kontoen er slettet, når brukeren trykker tilbakeknappen til Min konto, så sendes brukeren til Logg inn (`no-store` og `login_required`).
- Gitt hele testsamlingen, når den kjøres, så er alt grønt, og `makemigrations --check` finner ingen endringer.

## Implementation Notes

- `kontoer/tjenester.py` er ny: `slett_konto(request)`. Tekstene på sidene står i malene, som i de andre malene. Bare `KONTO_SLETTET` er lagt i `kjerne/meldinger.py`.
- `kontoer/tests/test_min_konto.py` ble endret, selv om den ikke sto i oppgavelisten. Testen fra 1.3 sammenlignet hele sideteksten, og seksjonen «Slett konto» endret den. Etter gjennomgangen sjekker den bare at maldelen står nøyaktig én gang.
- Bytetesten i `app/tests/test_slett_konto_data.py` ble sjekket med `secure_delete = OFF` i en midlertidig kopi, og da feilet den.
- Testplanen for 1.1 og 1.3 nevner fortsatt at sletting «kommer i story 1.4». Merknaden i `personvern.html` om å sjekke teksten igjen etter 1.4 står også igjen, fordi spec-en sier at personverntekst ikke skal endres her.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-07): Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V). 16 funn, der noen gjelder det samme: 5 rettinger, 1 utsatt, resten avvist.

| Funn | Påstand | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| B1/E1/V1 | `logout` kjøres før `bruker.delete()`. Feiler slettingen, er brukeren logget ut, men kontoen finnes. Tilbakerullingen er ikke testet | medium | Stemmer: økten i minnet er tømt før tilbakerullingen. Øktene og brukeren slettes nå i transaksjonen, og `logout` kommer etterpå. Ny test med `Bruker.delete` som feiler. Den testen gikk også gjennom med den gamle rekkefølgen, så Claude la til en test som kaller tjenesten direkte og sjekker at økten i minnet ikke tømmes (feiler med den gamle rekkefølgen, sjekket med mutasjon) | patch |
| B2/E2 | Alle øktene lastes inn i minnet og slettes én om gangen | low | Enkel retting: `.iterator()` og én `delete()`. Full skanning er begrunnet i docstringen | patch |
| B5 | Ingen test av at innlogging feiler etter sletting | low | Billig test, og den dekker raden «Hele flyten» i testplanen | patch |
| B10 | Testen av Min konto sammenligner hele sideteksten og må endres i 2.5 | low | Stemmer. Sjekker nå at teksten og hver overskrift fra maldelen står nøyaktig én gang | patch |
| V2/B6 | Begrunnelsen for at meldingen legges inn etter utloggingen er unøyaktig, og docstringen om `secure_delete` lover for mye | low | Stemmer: med `FallbackStorage` ligger meldingen normalt i kaka. Kommentarene er rettet, og docstringen sier at garantien gjelder selve databasefila | patch |
| B3 | Testen av udekrypterbare data dekker bare `CV` | low | Stemmer, men de andre modellene har ennå ingen krypterte felt. Ført i `deferred-work.md` | defer |
| B4 | Hjelperen `okter_for` dekoder øktene slik tjenesten gjør | low | Testen med to nettlesere og den nye tilbakerullingstesten sjekker kjente øktnøkler, uavhengig av hjelperen | reject |
| B7 | Sprintstatus og spec-en stemmer ikke | false | Begge oppdateres i steg 5 | reject |
| B8 | KI-logg mangler | false | Lages før pull requesten | reject |
| B9 | Sletting krever ikke passordet igjen | low | Ikke krevd i FR-17 eller UX-DR28. Bekreftelsessiden og CSRF hindrer sletting ved et uhell. Nevnt for gruppa i KI-loggen. **Issue #106 (2026-12-09):** gruppa (Ole og Henrik sa ja til Haakons forslag) bestemte å beholde dette. Sletting krever ikke passordet igjen | reject, bekreftet i #106 |
| E3 | `slett_konto` med anonym bruker kaster `NotImplementedError` | false | Viewet har `login_required`, så tjenesten nås aldri uten innlogging | reject |
| E4 | En innlogging samtidig med slettingen kan etterlate en økt | low | Svært sjeldent. Økten inneholder ingen e-post og virker ikke uten brukeren | reject |

Etter gjennomgangen fra Ole i PR #104 (2026-12-08). Alle fire er rettet:

| Funn | Påstand | Rettet slik |
|---|---|---|
| Ole 1 | Dobbeltklikk eller to faner gir to `POST`, og den andre gir meldingen om utløpt økt | `felles/bekreftelse.html` har `data-en-gang`, og `skjema.js` stopper en ny innsending. `kontoer:slett_konto` er lagt i `SIDER_UTEN_MELDING` i `kjerne/mellomvare.py`, så en ny `POST` med død økt gir ingen melding. Testen feiler uten rettingen |
| Ole 2 | `PUT` uten innlogging gir 302, ikke 405 | `require_http_methods` står nå over `login_required`. Testen dekker innlogget og ikke innlogget |
| Ole 3 | `transaction.atomic()` på SQLite kan gi «database is locked» | `"transaction_mode": "IMMEDIATE"` i `DATABASES`, med test |
| Ole 4 | Oppgavelisten og Design Notes beskriver den gamle rekkefølgen, og tabellen lå under Verification | Rettet her |

## Design Notes

Slettingen i tjenesten, i grove trekk:

```python
bruker = request.user
pk = str(bruker.pk)
with transaction.atomic():
    nokler = [
        okt.session_key
        for okt in Session.objects.iterator()
        if okt.get_decoded().get("_auth_user_id") == pk
    ]
    Session.objects.filter(session_key__in=nokler).delete()
    bruker.delete()
logout(request)
```

Feiler slettingen, rulles alt tilbake, og brukeren er fortsatt logget inn (endret etter B1).

`messages.success(request, KONTO_SLETTET)` kommer i viewet etter kallet. Etter `logout` har `request` en ny, tom økt. `FallbackStorage` legger meldingen i kaka, og bruker økten bare når kaka blir for stor.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alt grønt
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»
