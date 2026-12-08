---
title: 'Story 2.5: Slette dokumentene mine'
type: 'feature'
created: '2026-12-08'
status: 'ready-for-dev'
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
- [ ] `app/kjerne/meldinger.py` -- `DOKUMENTER_SLETTET`, `DOKUMENTER_SLETT_BEKREFTELSE` -- UX-DR28, UX-DR34
- [ ] `app/dokumenter/tjenester.py` -- `slett_cv` -- FR-16, AD-8, AD-9
- [ ] `app/dokumenter/views.py`, `urls.py`, `templates/dokumenter/slett_dokumenter.html` -- bekreftelsessiden og slettingen -- FR-16, UX-DR28
- [ ] `app/templates/kontoer/min_konto.html`, `templates/kjerne/dokumenter_uleselige.html` -- lenkene -- AD-2, AD-9
- [ ] Tester: `dokumenter/tests/` (tjenesten, viewet, uleselig CV, to brukere, metoder, innlogging, dobbel sletting) og `analyse/tests/` (`Analyse`, `Brev` og `CVForbedring` slettes, kontoen finnes) -- hele matrisen
- [ ] `docs/testplan.md`, `README.md` (Min konto), `deferred-work.md` og issue #63 E12 -- dokumentasjon

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` gir ingen endringer.
- Given en bruker med CV og analyse, when brukeren sletter dokumentene, then finnes ingen `CV`-, `Analyse`-, `Brev`- eller `CVForbedring`-rad for brukeren, kontoen finnes, og neste besøk på `/cv/` viser opplastingen.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

## Spec Change Log

## Review Triage Log
