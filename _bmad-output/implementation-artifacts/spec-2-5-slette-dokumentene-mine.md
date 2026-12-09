---
title: 'Story 2.5: Slette dokumentene mine'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '80d0932ed53eeca245f015e62c0d2ed741f2ca23'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-2-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan ikke slette CV-en og resultatet uten å slette hele kontoen. Siden for dekrypteringsfeil ber brukeren slette dokumentene, men har ingen knapp for det.

**Approach:** «Slett mine dokumenter» i Min konto og på siden for dekrypteringsfeil går til bekreftelsessiden `/min-konto/slett-dokumenter/`, laget med `felles/bekreftelse.html`. `POST` dit kaller `dokumenter.tjenester.slett_cv`, som sletter CV-raden med `.only("pk")`, og `CASCADE` tar `Analyse`, `Brev` og `CVForbedring`. Kontoen beholdes. Krav: FR-16, NFR-2, SM-9. UX-DR28, UX-DR34. Styres av AD-2, AD-8, AD-9, AD-19.

## Boundaries & Constraints

**Always:**
- Viewet ligger i `dokumenter/` (`dokumenter:slett_dokumenter`), selv om adressen begynner med `/min-konto/`. Min konto og siden for dekrypteringsfeil lenker med `{% url %}` og importerer ikke `dokumenter` (AD-2).
- Bekreftelsessiden følger «Slett konto» fra 1.4: `GET` sletter ingenting, teksten er «Er du sikker? CV-en, annonsen og resultatet slettes, og det kan ikke angres.», rød knapp og «Avbryt» til Min konto (UX-DR28).
- `slett_cv(bruker)` sletter med `CV.objects.filter(bruker=bruker).only("pk").delete()` og leser aldri de krypterte feltene, så den virker når dataene ikke kan dekrypteres (AD-9). Verken `GET` eller `POST` leser CV-en.
- Slettingen tåler å bli sendt to ganger og uten CV: ingen 404 eller 500 (#63 E12).
- `never_cache`, `require_http_methods(["GET", "HEAD", "POST"])` og `login_required`, med metoden sjekket før innloggingen. Etter sletting Post/Redirect/Get med Django-meldingen `DOKUMENTER_SLETTET = "Dokumentene dine er slettet."` fra `kjerne/meldinger.py` (UX-DR34). Data bare med `request.user`.

**Never:**
- Ikke slette kontoen eller logge ut. Ikke endre `siste_steg` (issue #125). Ingen JavaScript utover `data-en-gang` som `bekreftelse.html` alt har.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Min konto | `GET /min-konto/` | Seksjonen «Slett mine dokumenter» med lenke til `/min-konto/slett-dokumenter/` | N/A |
| Bekreftelse | `GET /min-konto/slett-dokumenter/` med CV | Teksten, rød knapp og «Avbryt» til `/min-konto/`. CV-en finnes fortsatt | N/A |
| Slett | `POST` med CV, `Analyse`, `Brev` og `CVForbedring` | 302 til `/cv/`. Ingen av radene finnes for brukeren, kontoen finnes, brukeren er innlogget, og steg 1 viser meldingen over opplastingen | N/A |
| Uten CV | `POST` uten CV, eller to ganger etter hverandre | Samme omdirigering og melding | ingen 404 eller 500 |
| Uleselig | CV lagret med en annen `KRYPTERINGSNOKKEL`, `GET /cv/`, så `POST /min-konto/slett-dokumenter/`, så `GET /cv/` | Siden for dekrypteringsfeil, så sletting, så steg 1 uten CV | N/A |
| To brukere | Emma sletter | Jonas sin CV og analyse finnes | N/A |
| Dekrypteringsfeil-siden | Innlogget på `/dokumenter-kan-ikke-leses/` | Knappen «Slett mine dokumenter» til bekreftelsessiden | N/A |
| Dekrypteringsfeil-siden, besøkende | Ikke innlogget på `/dokumenter-kan-ikke-leses/` | Ingen knapp | N/A |
| Uten innlogging | `GET`/`POST /min-konto/slett-dokumenter/` | 302 til Logg inn | ingenting slettes |
| Feil metode | `PUT /min-konto/slett-dokumenter/`, også uten innlogging | 405 | N/A |

**Beslutninger (Haakon, 2026-12-08):**
1. Etter slettingen sendes brukeren til steg 1 (`/cv/`) uten CV, med meldingen over opplastingen.
2. Knappen på siden for dekrypteringsfeil vises bare for innloggede (`user.is_authenticated`).
3. Den røde knappen på bekreftelsessiden heter «Slett mine dokumenter», som lenken.
4. Spec-en beholdes samlet, selv om den er litt over 1 600 tokens.

</frozen-after-approval>

## Code Map

- `app/dokumenter/tjenester.py` -- `lagre_cv`, `lagre_cv_tekst`, `hent_cv`. Legg til `slett_cv(bruker) -> None`.
- `app/dokumenter/views.py`, `urls.py` -- legg til `slett_dokumenter` og `path("min-konto/slett-dokumenter/", …, name="slett_dokumenter")`.
- `app/kontoer/views.py` (`slett_konto`), `templates/kontoer/slett_konto.html`, `templates/kontoer/min_konto.html` -- mønsteret fra 1.4. Min konto får seksjonen «Slett mine dokumenter» (h2, én setning, grå lenkeknapp) over «Slett konto». `kontoer` importerer ikke `dokumenter`.
- `app/templates/felles/bekreftelse.html` -- `tekst`, `knapp`, `fare`, `avbryt_url`.
- `app/templates/kjerne/dokumenter_uleselige.html`, `app/kjerne/views.py` -- siden for dekrypteringsfeil (`require_safe`, uten `login_required`). Kommentaren sier at knappen kommer i 2.5. `kjerne` importerer ikke `dokumenter`.
- `app/kjerne/meldinger.py` -- `KONTO_SLETTET` finnes. Legg til `DOKUMENTER_SLETTET` og `DOKUMENTER_SLETT_BEKREFTELSE` (teksten på bekreftelsessiden).
- `app/kjerne/mellomvare.py` -- `DekrypteringsfeilMellomvare` sender til siden for dekrypteringsfeil. Ikke endre.
- `app/tests/test_arkitektur.py` -- `dokumenter` importerer aldri `analyse`, også i testene. Testene med `Analyse`, `Brev` og `CVForbedring` ligger i `analyse/tests/`.

## Tasks & Acceptance

**Execution:**
- [x] `app/kjerne/meldinger.py` -- `DOKUMENTER_SLETTET`, `DOKUMENTER_SLETT_BEKREFTELSE` -- UX-DR28, UX-DR34
- [x] `app/dokumenter/tjenester.py` -- `slett_cv` -- FR-16, AD-8, AD-9
- [x] `app/dokumenter/views.py`, `urls.py`, `templates/dokumenter/slett_dokumenter.html` -- bekreftelsessiden og slettingen -- FR-16, UX-DR28
- [x] `app/templates/kontoer/min_konto.html`, `templates/kjerne/dokumenter_uleselige.html` -- lenkene -- AD-2, AD-9
- [x] Tester: `dokumenter/tests/` (tjenesten, viewet, uleselig CV, to brukere, metoder, innlogging, dobbel sletting) og `analyse/tests/` (`Analyse`, `Brev` og `CVForbedring` slettes, kontoen finnes) -- hele matrisen
- [x] `docs/testplan.md`, `README.md` (Min konto), `deferred-work.md` og issue #63 E12 -- dokumentasjon

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` gir ingen endringer.
- Given en bruker med CV og analyse, when brukeren sletter dokumentene, then finnes ingen `CV`-, `Analyse`-, `Brev`- eller `CVForbedring`-rad for brukeren, kontoen finnes, og neste besøk på `/cv/` viser opplastingen.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

- `slett_cv` er én linje: `CV.objects.filter(bruker=bruker).only("pk").delete()`. Viewet `slett_dokumenter` leser ikke CV-en i `GET` eller `POST`, så siden virker når dataene ikke kan dekrypteres.
- Teksten i Min konto under «Slett mine dokumenter» er Claudes forslag: «CV-en, annonsen og resultatet slettes, men kontoen beholdes.» Gruppa bør se over ordlyden.
- Knappen på siden for dekrypteringsfeil er en grå lenkeknapp (`knapp--sekundaer`), som i Min konto. Rødt brukes bare på bekreftelsessiden.
- Testene: `dokumenter/tests/test_slett_dokumenter.py` (viewet, Min konto, siden for dekrypteringsfeil, tilgang og metoder), nye tester for `slett_cv` i `dokumenter/tests/test_tjenester.py`, og `analyse/tests/test_slett_dokumenter.py` (kjeden og to brukere med analyse).
- Etter gjennomgangen: to `POST` før neste `GET /cv/` (dobbeltklikk uten JavaScript, to faner) la meldingen inn to ganger. Viewet legger den nå bare inn når den ikke alt ligger i kø (`storage.used = False`, så ingenting brukes opp). SM-9-testen (`test_cv_en_finnes_ikke_som_bytes_i_databasen_etterpa` i `analyse/tests/test_slett_dokumenter.py`) gjenbruker `databasen_som_bytes` fra `tests/test_slett_konto_data.py`.
- Issue #63 E12 er ikke kommentert eller lukket ennå. Det gjøres når PR-en lages.

## Spec Change Log

- 2026-12-09 (PR #141, etter Henriks gjennomgang): Bekreftelsesteksten har fått «Kontoen din beholdes.» til slutt, fordi siden kan nås fra siden for uleselige dokumenter uten at man har vært innom Min konto. Haakon godkjente ordlyden. Teksten under «Boundaries» er ikke endret, fordi den delen er låst etter godkjenningen.

## Review Triage Log

Gjennomgang 1 (2026-12-08, full rute: Blind Hunter, Edge Case Hunter og Verification Gap). 12 funn: 7 rettet, 1 utsatt og 4 avvist. Verification Gap fant ingen hull.

| Funn | Påstand | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| B3/E1 | To `POST` før neste `GET /cv/` (dobbeltklikk uten JavaScript, to faner) gir «Dokumentene dine er slettet.» to ganger, og testen sjekker bare `in` | medium | Stemmer. Meldingen legges nå bare inn når den ikke alt står i køen, og testen leser siden mellom og etter de to sendingene | patch |
| B2 | `ingenting_igjen()` spør gjennom kjeden og ville ikke sett rader som ble liggende hvis `CASCADE` ble byttet ut | low | Stemmer. Testen sjekker nå radene med primærnøkkel | patch |
| B1 | SM-9 vises til, men ingen test søker etter bytes i databasefila etter slettingen, slik 1.4 gjør | low | Stemmer. Test lagt til etter mønsteret i `tests/test_slett_konto_data.py` | patch |
| B7 | Testplanen har ingen rad for tilbakeknappen etter slettingen | low | Stemmer. Rad lagt til, som for 1.4 | patch |
| B8 | Den manuelle sjekken med uleselige dokumenter kan etterlate nye uleselige data | low | Stemmer. Raden sier nå at `.env` legges tilbake før noe lastes opp | patch |
| B9 | README sier fortsatt at den eneste utveien ved uleselige dokumenter er å slette `.env` og databasen | low | Stemmer. README nevner nå knappen på siden for dekrypteringsfeil | patch |
| B5/E2 | Dokumentasjonsoppgaven er krysset av, men #63 E12 er ikke kommentert | low | Stemmer. Kommenteres i #63 når PR-en lages | patch |
| B10 | Testen av at slettingen ikke leser krypterte felt, sjekker bare tabellen for CV | low | Står alt i `deferred-work.md`. Modellene i `analyse` har ingen krypterte felt ennå | defer |
| B11 | «Avbryt» går til Min konto også når brukeren kom fra siden for dekrypteringsfeil | low | Spec-en bestemmer det, som for «Slett konto». Nevnes for gruppa | reject |
| B4 | Spec-en er `in-review`, sprintstatus er `in-progress` | false | Settes til `review` i steg 5 | reject |
| B6 | KI-logg mangler | false | Lages i steg 5 | reject |
| V1 | Verification Gap: samme statusavvik som B4 | false | Som B4 | reject |
