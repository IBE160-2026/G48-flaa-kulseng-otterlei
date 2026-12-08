---
title: 'Story 5.7: Start ny søknad'
type: 'feature'
created: '2026-12-08'
status: 'done'
baseline_commit: '2b32f4971f219d3b490a9fb9886e74b164d3b2e2'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukeren kan ikke søke på en ny stilling. Analysen og brevet fra forrige søknad blir liggende, og steg 4 er det siste steget (FR-16, UX-DR25).

**Approach:** Nederst i steg 4, utenfor eksportskjemaet, kommer lenken «Start ny søknad» (sekundærknapp) til `/ny-soknad/` (`analyse:ny_soknad`). `GET` viser bekreftelsen med `templates/felles/bekreftelse.html`. `POST` kaller den nye `analyse.tjenester.slett_analyse(bruker)`, som sletter `Analyse`. `CASCADE` tar `Brev` og `CVForbedring`, og `CV` beholdes (AD-8). Deretter sendes brukeren til `/cv/` (steg 1).

**Beslutning (Henrik 2026-12-08):** Planen er godkjent uten endringer (omtrent 1 800 tokens): hovedknapp og ikke rød knapp, ingen melding etter slettingen, og 404 på `/cv/` til story 2.2 er flettet.

## Boundaries & Constraints

**Always:**
- **Viewet** har `never_cache`, `login_required` og `require_http_methods(["GET", "HEAD", "POST"])`, som `kontoer.views.slett_konto`. Alt hentes med `request.user`, og adressen har ingen ID (AD-10).
- **Bekreftelsessiden:** h1 og tittel «Start ny søknad» («Start ny søknad – Søknadshjelpen»), teksten «Analysen og utkastet slettes. CV-en beholdes.», knappen «Start ny søknad» som hovedknapp (ikke `fare`, fordi den røde knappen bare er for å slette konto og dokumenter, UX-DR28), og «Avbryt» til `sti_til_siste_steg(bruker)`.
- **Uten `Analyse`** gir `GET` en videresending til `sti_til_siste_steg` (AD-22). `POST` sletter det som finnes (ingenting, eller analysen) og sender alltid til `/cv/`, så et dobbelt trykk ikke gir feil.
- **`slett_analyse`** står i `analyse/tjenester.py` og sletter bare analysene til brukeren (`Analyse.objects.filter(cv__bruker=bruker).delete()`).
- **Stien `/cv/`** hentes fra `kjerne.fremdrift.STEG[0].sti`, ikke skrevet inn på nytt.

**Never:**
- `GET` og `HEAD` sletter ingenting.
- Lenken i steg 4 ligger ikke inne i eksportskjemaet og sender ikke med den redigerte teksten.
- `CV` og andre brukeres data slettes ikke.
- Ingen melding med Django-meldinger. «Vil du bruke …?» i steg 1 er story 2.2 sin.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Bekreftelse | innlogget med `Analyse` og `Brev`, `GET /ny-soknad/` | 200, teksten, «Start ny søknad», «Avbryt» til `/resultat/brev/`. Ingenting slettet | N/A |
| Bekreft | `POST /ny-soknad/` | 302 til `/cv/`. `Analyse`, `Brev` og `CVForbedring` er borte, og `CV` finnes | N/A |
| Andre brukere | en annen bruker har `Analyse` og `Brev` | den andre brukerens rader finnes etter `POST` | N/A |
| Uten analyse, `GET` | bare `CV` | 302 til `sti_til_siste_steg` (`/analyse/`) | N/A |
| Uten analyse, `POST` | bare `CV`, eller ingenting | 302 til `/cv/`, ingen feil | N/A |
| Ikke innlogget | anonym `GET` eller `POST` | 302 til Logg inn. Ingenting slettet | N/A |
| Annen metode | `PUT` eller `DELETE` | 405 | N/A |

</frozen-after-approval>

## Code Map

- `app/analyse/tjenester.py` -- `siste_steg`, `sti_til_siste_steg` og docstringen øverst. `slett_analyse` kommer her.
- `app/analyse/views.py` -- `brev` er mønsteret for dekoratorer og videresending. `ny_soknad` kommer her, og docstringen oppdateres.
- `app/analyse/urls.py` -- legg til `path("ny-soknad/", views.ny_soknad, name="ny_soknad")` og oppdater docstringen.
- `app/kontoer/views.py:86-96` og `app/templates/kontoer/slett_konto.html` -- mønsteret for en bekreftelsesside. `{% url ... as ... %}` virker ikke for `sti_til_siste_steg`, så `avbryt_url` sendes fra viewet.
- `app/templates/felles/bekreftelse.html` -- tar `tekst`, `knapp`, `fare` og `avbryt_url`, og har `data-en-gang` mot dobbeltklikk. Endres ikke.
- `app/templates/analyse/brev.html` -- skjemaet til `eksport:brev` slutter på linje 86. Lenken legges etter `</form>` i en egen `.knapperad`, før `{% endblock %}`. Kommentaren øverst oppdateres.
- `app/kjerne/fremdrift.py` -- `STEG[0].sti` er `/cv/`.
- `app/analyse/models.py` -- `Brev` og `CVForbedring` er `OneToOne` til `Analyse` med `CASCADE`.
- `app/analyse/tests/test_brev.py` -- mønsteret for å lage `CV` → `Analyse` → `Brev` i databasen, og hjelperne `hent` og `eksportskjemaet`.
- `app/kontoer/tests/test_slett_konto.py` -- mønsteret for tester av en bekreftelsesside, blant annet `respons.templates`.
- `/cv/` finnes ikke før story 2.2. Til da gir videresendingen etter `POST` 404 i nettleseren, slik videresendingen fra steg 4 også gjør. Testene sjekker bare `Location`.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/tjenester.py` -- `slett_analyse(bruker) -> None` -- FR-16, AD-8
- [x] `app/analyse/views.py`, `app/analyse/urls.py` -- `ny_soknad` etter matrisen -- AD-10, AD-22
- [x] `app/templates/analyse/ny_soknad.html` -- bekreftelsessiden med `felles/bekreftelse.html` -- UX-DR25
- [x] `app/templates/analyse/brev.html` -- «Start ny søknad» nederst, utenfor eksportskjemaet
- [x] `app/analyse/tests/test_ny_soknad.py` -- matrisen, `slett_analyse` alene, at siden bruker `felles/bekreftelse.html`, og at `no-store` står i `Cache-Control`
- [x] `app/analyse/tests/test_brev.py` -- lenken finnes i steg 4, går til `/ny-soknad/` og ligger ikke i noe skjema
- [x] `docs/testplan.md`, `sprint-status.yaml` -- manuelle sjekker (tastatur, Avbryt, dobbeltklikk) og 5.7 til `review`

**Acceptance Criteria:**
- Gitt steg 4, når siden vises, så står «Start ny søknad» nederst, etter kortet «Last ned», som en lenke til `/ny-soknad/` utenfor alle skjemaer.
- Gitt bekreftelsen, når brukeren trykker «Avbryt», så kommer brukeren til steg 4, og ingenting er slettet.

## Implementation Notes

Valg som ikke står i spec-en (Claude, gruppa må bekrefte):

- Dekoratorene står i samme rekkefølge som i `slett_konto`, med `require_http_methods` før `login_required`. Derfor gir `PUT` og `DELETE` 405 også når brukeren ikke er logget inn.
- Steget leses én gang med `siste_steg` (etter gjennomgangen). Stien kommer fra `STEG`. Viewet sjekker om analysen finnes med `siste_steg < 3`, og spør ikke `Analyse` direkte (AD-2).
- Er brukeren i steg 3 (analyse uten brev), går «Avbryt» til `/resultat/`. Den adressen gir 404 til Epic 3 er bygget.
- Endringer i tekstfeltet går tapt når brukeren trykker «Start ny søknad», også ved «Avbryt». Det står i hjelpeteksten i steg 4 («Endringene dine lagres ikke»).
- At steg 1 skal vise «Vil du bruke …?» etter «Start ny søknad», er skrevet inn i issue #110 for story 2.2.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V, ingen hull). Etter sammenslåing 13 funn: 5 rettet og 8 avvist.

| # | Funn | Kilde | Vurdering | Begrunnelse | Rute |
|---|------|-------|-----------|-------------|------|
| 1 | Steget leses to ganger (`sti_til_siste_steg` og `siste_steg`), så det blir opptil 6 spørringer, og svarene kan sprike | B, E | low | Rettingen er direkte | patch: les `siste_steg` én gang |
| 2 | Docstringen i `views.py` sier at views bare kaller tjenestene, men viewet importerer `STEG` | B | low | Rettingen er direkte | patch |
| 3 | README nevner ikke `slett_analyse()` og `/ny-soknad/` | B | low | Mappeoversikten skal følge koden. Rettingen er direkte. | patch |
| 4 | Testen for at lenken står nederst bruker den første `</form>` | B | low | Et skjema til (5.6) ville gjort testen meningsløs. Rettingen er direkte. | patch |
| 5 | Testen for dobbelt trykk sjekker ikke at analysen er slettet etter første `POST` | B | low | Rettingen er direkte | patch |
| 6 | «Vil du bruke …?» fra kriteriet i epics.md er ikke ført videre | B | low | Hører til story 2.2. Ført inn i issue #110. | avvist (issue #110) |
| 7 | «Avbryt» fra steg 3 går til `/resultat/`, som gir 404 | E | false | Spec-en sier `sti_til_siste_steg` (AD-22). Siden nås bare fra steg 4 i appen, og alle videresendinger gir 404 til Epic 2 og 3 er bygget. | avvist |
| 8 | En samtidig skriving av `Brev` kan feile når analysen slettes | E | false | Ingen kode skriver `Brev` eller `CVForbedring` ennå. `lag_brev` (5.4) skal kjøre KI-kallet i `ki_las`. | avvist |
| 9 | KI-logg mangler | B | false | Skrives i PR-steget | avvist |
| 10 | Beslutningen står i den låste delen av spec-en | B | false | Workflowen sier at svar fra mennesket skal skrives inn der som beslutninger | avvist |
| 11 | Beslutningslinjen er vanskelig å lese | B | low | Rettingen er å endre den låste delen av spec-en | avvist |
| 12 | Redigert tekst går tapt ved «Avbryt», uten advarsel | B | low | Hjelpeteksten i steg 4 sier at endringene ikke lagres. En `beforeunload`-advarsel ville kreve JavaScript utenfor storyen. Ført i Implementation Notes. | avvist |
| 13 | Hjelperne i testene er kopiert fra `test_brev.py` | B | low | Virker. Å flytte dem til `conftest.py` er ikke nødvendig nå. | avvist |

## Verification

**Commands:**
- `cd app && .venv/bin/python -m pytest -q` -- alle tester grønne
- `cd app && .venv/bin/python manage.py check` -- ingen feil

**Manual checks:**
- I nettleseren: trykk «Start ny søknad» i steg 4, så «Avbryt» (steg 4 med brevet), og så «Start ny søknad» på bekreftelsen. Adressen blir `/cv/` (404 til story 2.2), og i `manage.py shell` finnes `CV`, men ingen `Analyse`.
