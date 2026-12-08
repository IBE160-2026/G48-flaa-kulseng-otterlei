---
title: 'Story 2.3: Rette CV-teksten og bruke en lagret CV'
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

**Problem:** Steg 1 (2.2) viser CV-teksten i et felt som ikke kan lagres. Brukeren kan ikke rette innlesingsfeil, og en bruker som kommer tilbake med en lagret CV, får ikke spørsmålet «Vil du bruke cv.pdf?».

**Approach:** Lag `dokumenter.tjenester.lagre_cv_tekst` og et skjema for CV-teksten. Steg 1 viser «Vil du bruke <filnavn>?» med teksten redigerbar, «Bruk denne og gå videre» og «Last opp ny», og varselet når en `Analyse` finnes. Til Epic 3 finnes, sender «Bruk denne og gå videre» tilbake til steg 1 med «CV-teksten er lagret». Krav: FR-2. UX-DR9, UX-DR11, UX-DR35. Styres av AD-2, AD-6, AD-8, AD-15, AD-20, AD-22.

## Boundaries & Constraints

**Always:**
- `lagre_cv_tekst(bruker, tekst) -> CV` er eneste sted som lagrer rettet tekst. Den sjekker teksten etter `strip()`: tom eller over `CV_TEKST_MAKS` gir `BrukerFeil`, og ingenting lagres. Er teksten lik den lagrede etter `kjerne.tekst.normaliser()`, endres ingenting. Ellers slettes `Analyse` (og med den resten av kjeden) og teksten lagres, i én transaksjon (AD-8).
- `dokumenter` ser analysen bare gjennom den omvendte relasjonen `cv.analyse` og importerer aldri `analyse` (AD-2, AD-22). Analysen slettes og sjekkes uten å lese krypterte felt (`.only("pk")`, `exists()`).
- Én synlig form per tilstand i steg 1, og den heter `skjema` i konteksten, så feiloppsummeringen i `base.html` virker uendret (#63 B8b).
- Feilkontrakten fra 2.2: views fanger bare `BrukerFeil`, viser siden på nytt med `add_error(None, …)` og status 200, og brukerens tekst står fortsatt i feltet. Vellykket lagring er Post/Redirect/Get til `/cv/` med Django-meldingen `CV_TEKST_LAGRET`. Alle tekster i `kjerne/meldinger.py` (AD-20).
- `login_required` og `never_cache`. Metoden sjekkes før innloggingen. Data hentes bare med `request.user`, og ingen URL har ID (AD-10). CV-teksten havner aldri i økt, meldinger, logger eller URL-er (AD-9).

**Never:**
- Ikke endre `analyse.tjenester.siste_steg` eller `/` (de tilpasses 5.3 i issue #125). Ikke eksempelknapper (2.4) eller sletting (2.5). Ikke views for steg 2.
- Ikke JavaScript for å vise filfeltet, og ingen tilstand i økten.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Ingen CV | `GET /cv/` | Som 2.2: «Hvilken CV vil du bruke?» og filfeltet | N/A |
| Lagret CV | `GET /cv/` | h1 «Vil du bruke <filnavn>?», tekstfeltet med etiketten «Sjekk at teksten ble riktig», «Bruk denne og gå videre» og «Last opp ny». Ikke filfeltet | N/A |
| Last opp ny | `GET /cv/?ny=1` med CV | «Hvilken CV vil du bruke?», filfeltet og «Tilbake» til `/cv/`. CV-en slettes ikke før en ny fil er lastet opp | Feil ved opplasting viser denne tilstanden igjen |
| Rettet tekst | `POST /cv/tekst/` | Teksten lagres, 302 til `/cv/` og «CV-teksten er lagret.» | N/A |
| Uendret etter `normaliser()` | Samme tekst med `\r\n` | Ingenting skrives, analysen finnes fortsatt, samme melding | N/A |
| Endret med analyse | `Analyse` finnes | Analysen og kjeden slettes, teksten lagres | N/A |
| Varsel | `Analyse` finnes, `GET /cv/` | «Dette erstatter analysen og utkastet du har nå.» over knapperaden | N/A |
| Tom tekst | bare mellomrom | 200, «Noe må rettes» med `CV_TEKST_TOM_RETTET` | ingenting lagres |
| For lang | 30 001 tegn etter `strip()` | 200 med `CV_TEKST_FOR_LANG`, teksten står i feltet | ingenting lagres |
| Ingen CV | `POST /cv/tekst/` | 302 til `/cv/` | ingenting lagres |
| Feil metode | `GET`/`PUT /cv/tekst/`, også uten innlogging | 405 | N/A |
| To brukere | bruker 2 poster tekst | bare bruker 2s CV endres | N/A |

**Beslutninger (Haakon, 2026-12-08):**
1. «Last opp ny» er en lenke til `/cv/?ny=1`, som viser filfeltet og «Tilbake». Ingen JavaScript, og bare ett skjema vises om gangen.
2. Tom rettet tekst gir `CV_TEKST_TOM_RETTET = "Skriv inn CV-teksten, eller last opp en ny fil."`.
3. Bekreftelsen er `CV_TEKST_LAGRET = "CV-teksten er lagret."`.
4. Spec-en beholdes samlet, selv om den er over 1 600 tokens.

</frozen-after-approval>

## Code Map

- `app/dokumenter/tjenester.py` -- `lagre_cv`, `hent_cv` fra 2.2. Legg til `lagre_cv_tekst` og `har_analyse(cv) -> bool`. Analysen nås uten import som `CV.analyse.related.related_model.objects.filter(cv=cv)` (den omvendte `OneToOne`, `related_name="analyse"` i `analyse/models.py:15-17`).
- `app/dokumenter/skjemaer.py` -- `CVOpplastingSkjema`. Legg til `CVTekstSkjema` med `tekst` (`CharField`, `Textarea(rows=20, class="felt")`, etiketten «Sjekk at teksten ble riktig», `required` → `CV_TEKST_TOM_RETTET`). Ingen `max_length` (lengden sjekkes i tjenesten).
- `app/dokumenter/views.py` -- `cv` (`GET`/`HEAD`/`POST` opplasting, `_for_stor`). Velg tilstand: `ny` eller ingen CV → opplasting, ellers tekstskjemaet med `initial={"tekst": cv.tekst}`. Ny view `cv_tekst` (`never_cache`, `require_POST`, `login_required`).
- `app/dokumenter/urls.py` -- legg til `cv/tekst/` → `cv_tekst`.
- `app/templates/dokumenter/cv.html` -- to tilstander. Tekstfeltet rendres med `felles/felt.html` (Djangos `Textarea` har linjeskift etter `<textarea>`, så første linjeskift bevares). Fjern `h2#cv-tekst-tittel` og `aria-labelledby` fra 2.2.
- `app/templates/felles/knapperad.html` -- `tilbake_url` gir «Tilbake». Legg til valgfri `sekundaer_tekst` (standard «Tilbake»), så «Last opp ny» kan bruke den.
- `app/kjerne/meldinger.py` -- `CV_TEKST_FOR_LANG` finnes. Legg til `CV_TEKST_TOM_RETTET`, `CV_TEKST_LAGRET` og `ANALYSEN_ERSTATTES = "Dette erstatter analysen og utkastet du har nå."`.
- `app/kjerne/tekst.py` -- `normaliser`, ikke endre.
- `app/dokumenter/tests/test_views.py:129, 154, 186, 190` og `analyse/tests/test_views.py:86, 96` -- sjekker overskriftene og `aria-labelledby` fra 2.2. Skrives om til de nye tilstandene.
- `app/tests/test_arkitektur.py` -- forbyr at filer i `dokumenter/`, også testene, importerer `analyse`. Testene med `Analyse` ligger i `analyse/tests/`, som i 2.2.

## Tasks & Acceptance

**Execution:**
- [ ] `app/kjerne/meldinger.py` -- tre nye tekster -- AD-20
- [ ] `app/dokumenter/tjenester.py` -- `lagre_cv_tekst`, `har_analyse` -- FR-2, AD-8
- [ ] `app/dokumenter/skjemaer.py` -- `CVTekstSkjema` -- UX-DR9
- [ ] `app/dokumenter/views.py`, `urls.py` -- tilstandene i `cv`, ny `cv_tekst` -- UX-DR9, UX-DR35
- [ ] `app/templates/dokumenter/cv.html`, `felles/knapperad.html` -- se Design Notes -- UX-DR9, UX-DR11
- [ ] Tester: `dokumenter/tests/test_tjenester.py`, `test_views.py`, `analyse/tests/test_tjenester.py` (analysen slettes eller beholdes), `analyse/tests/test_views.py` (varselet) -- hele matrisen, at tekstfeltet viser nøyaktig `"\n" + escape(tekst)`, `never_cache` på begge views, og at teksten ikke står i meldingen eller i Location
- [ ] `docs/testplan.md`, `deferred-work.md` (#63 B8b løst med én form per tilstand, eksempelknappene i 2.4), `README.md` hvis den beskriver steg 1 -- dokumentasjon

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, og `makemigrations --check` gir ingen endringer.
- Given en bruker som har lagret rettet tekst, when hen logger inn på nytt, then viser steg 1 «Vil du bruke <filnavn>?» med den rettede teksten.

## Design Notes

**Lagring:** `ny = tekst.replace("\r\n", "\n").replace("\r", "\n").strip()`. Sjekk tom og lengde på `ny`. Er `normaliser(ny) == normaliser(cv.tekst)`, returner uten å skrive. Ellers, i `transaction.atomic()`: slett analysen med `.only("pk").delete()`, sett `cv.tekst = ny` og `save(update_fields=["tekst"])`.

**Steg 1 med CV:** `h1` «Vil du bruke {{ cv.filnavn }}?», `<form method="post" action="{% url 'dokumenter:cv_tekst' %}">` med tekstfeltet, varselet (`<p>` rett over knapperaden, bare når `har_analyse`) og knapperaden med hovedknappen «Bruk denne og gå videre» og sekundærlenken «Last opp ny» til `?ny=1`.

## Verification

**Commands:**
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python -m pytest -q` -- expected: alle bestått
- `cd app && DJANGO_SETTINGS_MODULE=config.settings_test .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»

## Implementation Notes

## Spec Change Log

## Review Triage Log
