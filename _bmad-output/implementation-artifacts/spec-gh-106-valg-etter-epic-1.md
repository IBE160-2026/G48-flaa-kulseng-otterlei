---
title: 'Issue #106: valgene gruppa tok etter gjennomgangene av Epic 1'
type: 'bugfix'
created: '2026-12-09'
status: 'done'
baseline_commit: '1053770aba80ea385d3a62479f9dbe14a86d0474'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-2-logge-inn-og-ut.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-3-min-konto-med-personverninformasjon.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Fire funn fra gjennomgangene av Epic 1 ble avvist eller latt stå og samlet i issue #106. Ole og Henrik sa ja til Haakons forslag for alle fire (2026-12-09):
- **E6 (1.2):** En utdatert CSRF-nøkkel gir Djangos engelske 403-side («CSRF verification failed»). Det skjer for eksempel når brukeren har logget inn i en annen fane, fordi Django da lager en ny nøkkel (`rotate_token`). Utlogging lager ingen ny nøkkel.
- **Lenketekst (1.2):** Hele setningen «Har du ikke en konto? Registrer deg» er lenke.
- **B7 (1.3):** Personverntekst i Min konto har ingen egen overskrift.
- **B9 (1.4):** Sletting av konto krever ikke passordet igjen. Dette beholdes.

**Approach:**
- **E6:** En egen norsk side for CSRF-feil (`CSRF_FAILURE_VIEW`), med status 403 og en lenke tilbake.
- **Lenketekst:** Bare «Registrer deg» blir lenke. Haakon bestemte at også «Logg inn» på Registrer blir det samme mønsteret.
- **B7:** Overskriften «Personvern» over teksten i Min konto, og overskriftene i teksten blir h3 der.
- **B9:** Beslutningen skrives inn i planen.
- PR-en lukker #106.

**Beslutninger (Haakon, 2026-12-09):**
- Tekstene på CSRF-siden:
  - Tittel: «Siden var for gammel»
  - Forklaring: «Skjemaet ble ikke sendt. Det skjer for eksempel når du har logget inn i en annen fane.»
  - Råd: «Det du skrev inn, ble ikke lagret. Gå tilbake og prøv igjen.»
  - Lenken «Tilbake til Søknadshjelpen» går til `/` (`analyse:start`), ikke til `Referer`.
- «Har du allerede en konto? Logg inn» på Registrer får samme retting: bare «Logg inn» er lenke.

## Boundaries & Constraints

**Always:**
- Tekstene på CSRF-siden står i `kjerne/meldinger.py` (AD-20).
- Siden svarer med status 403 og bruker `base.html`, så topplinjen og «Logg ut» virker.
- Personverntekst står fortsatt bare i `kontoer/personvern.html` (AD-15), og personvernsiden beholder h2.

**Never:**
- Ikke vis Djangos `reason` (den tekniske årsaken) til brukeren.
- Ikke slå av eller svekk CSRF-sjekken.
- Ikke krev passord for sletting (B9).
- Ikke endre selve personverntekst (det gjør #141).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Utdatert nøkkel, besøkende | `POST /logg-inn/` uten gyldig CSRF-nøkkel | 403, norsk side med tittel, forklaring og lenke tilbake. Ingen engelsk tekst fra Django | Ingenting lagres |
| Utdatert nøkkel, innlogget | `POST` til et skjema som innlogget, uten gyldig nøkkel | Samme side, med topplinjen for innloggede. «Logg ut» på siden virker, fordi siden gir en ny nøkkel | Ingenting lagres eller slettes |
| Gyldig nøkkel | Vanlig innsending | Uendret | N/A |

</frozen-after-approval>

## Code Map

- `app/config/settings.py` -- `MIDDLEWARE` (l. 108). Legg til `CSRF_FAILURE_VIEW = "kjerne.views.csrf_feil"`.
- `app/kjerne/views.py` -- Har `dokumenter_uleselige` som mønster: tekster fra `meldinger` og `render` til en mal i `templates/kjerne/`. Signaturen Django krever er `(request, reason="")`. Django logger allerede avvisningen (`django.security.csrf`).
- `app/kjerne/meldinger.py` -- Har `OKT_UTLOPT` (l. 115) og `DOKUMENTER_ULESELIGE_*`. De nye `CSRF_FEIL_*` legges ved siden av.
- `app/templates/kjerne/dokumenter_uleselige.html` -- Mal å følge for `csrf_feil.html`.
- `app/templates/kontoer/logg_inn.html:23` og `registrer.html:34` -- Lenkene.
- `app/templates/kontoer/min_konto.html:17` -- `{% include "kontoer/personvern.html" %}`.
- `app/templates/kontoer/personvern.html` -- Fem `<h2>`. Brukes også av `personvern_side.html`.
- Tester som må endres:
  - `kontoer/tests/test_innlogging.py:91`
  - `kontoer/tests/test_registrering.py:343`
  - `kontoer/tests/test_slett_konto.py:111` (`<h2>Slette alt</h2>` i Min konto blir h3)
- `kontoer/tests/test_slett_konto.py:145` -- Mønster for en test med `Client(enforce_csrf_checks=True)`.
- Ikke endre:
  - `kjerne/mellomvare.py`, fordi utløpt økt har sin egen melding og CSRF-sjekken kommer før viewet
  - personverntekst (#141)

## Tasks & Acceptance

**Execution:**
- [x] `app/kjerne/meldinger.py` -- `CSRF_FEIL_TITTEL`, `CSRF_FEIL_ARSAK` og `CSRF_FEIL_RAD` -- AD-20.
- [x] `app/kjerne/views.py` + `app/templates/kjerne/csrf_feil.html` -- `csrf_feil(request, reason="")` med status 403. Malen har h1, forklaring, råd og en lenke til `analyse:start` -- E6.
- [x] `app/config/settings.py` -- `CSRF_FAILURE_VIEW` -- E6.
- [x] `app/templates/kontoer/logg_inn.html` og `registrer.html` -- Bare handlingen er lenke.
- [x] `app/templates/kontoer/personvern.html` + `min_konto.html` -- Overskriftsnivået kommer fra en variabel med h2 som standard. Min konto får `<h2>Personvern</h2>` og h3 i teksten -- B7.
- [x] `app/kjerne/tests/test_csrf_feil.py` -- Matrisen over: status, tekstene, lenken, ingen engelsk tekst fra Django, at topplinjen virker, og innstillingen.
- [x] Testene for lenkene og Min konto i `kontoer/tests/` -- Ny lenketekst. Min konto har «Personvern» som h2 og h3 under. Personvernsiden har fortsatt h2.
- [x] Planen:
  - `EXPERIENCE.md` (State Patterns): en rad for skjema som er for gammelt.
  - Triagetabellene i spec 1.2 (E6), 1.3 (B7) og 1.4 (B9): beslutningen fra #106.
  - `docs/testplan.md`: en manuell rad med to faner.

**Acceptance Criteria:**
- Gitt at Logg inn er åpen i to faner, når brukeren logger inn i den ene og så sender skjemaet i den andre, så vises den norske siden med lenken tilbake, og Djangos engelske side vises ikke.
- Gitt Min konto, når en skjermleser lister overskriftene, så står de fem overskriftene fra personverntekst som h3 under «Personvern».

## Implementation Notes

- **Overskriftsnivået:** `kontoer/personvern.html` leser `overskriftsniva` med `{% with niva=overskriftsniva|default:"h2" %}`. Min konto tar inn maldelen med `overskriftsniva="h3"`. Personvernsiden sender ingenting og får h2 som før.
- **CSRF-siden:** `csrf_feil` bruker `render` med `status=403`. `{% csrf_token %}` i «Logg ut» lager en gyldig nøkkel, og `CsrfViewMiddleware` setter kaka i svaret, så utloggingen virker fra siden. Viewet har ingen `never_cache`, fordi siden ikke viser brukerdata (topplinjen viser ikke e-posten), og 403-svar lagres ikke i hurtigbufferen uten egne hoder.
- **Testene:** `kjerne/tests/test_csrf_feil.py` tester to faner med Logg inn direkte: to nøkler hentes, innloggingen med den første lager en ny nøkkel (`rotate_token`), og den andre gir den norske siden. `kontoer/tests/test_min_konto.py` har to nye tester som lister overskriftene i rekkefølge i Min konto og på personvernsiden.
- **Testplanen:** den nye raden står i seksjonen for story 1.2 som «ikke kjørt». Raden «Vellykket registrering» i 1.1 nevner fortsatt den gamle lenketeksten. Den er ikke endret, fordi den viser en sjekk som allerede er kjørt.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-09). B = Blind Hunter, E = Edge Case Hunter, V = Verification Gap.

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| KI-logg mangler (B) | false | Den kommer i steg 5, i samme PR. | avvist |
| Planen er ikke oppdatert for B7 (B) | low | Stemmer: `EXPERIENCE.md` sier ikke at teksten står under «Personvern». Lenkemønsteret står i spec 1.2. | patch: én setning i `EXPERIENCE.md` |
| Testplanen dekker ikke overskriftene i Min konto (B) | low | Stemmer for AC 2 (skjermleser). Raden «Vellykket registrering» er en kjørt sjekk med den gamle lenketeksten og står som historikk. | patch: ny rad under 1.3 |
| Teksten passer ikke når informasjonskapsler er blokkert eller Origin er feil (B, E) | low | Stemmer, men det er sjelden. Uten informasjonskapsler virker ikke innloggingen i appen heller. Å rette det betyr en ny tekst, og tekstene er Haakons beslutning. | avvist, tatt opp med Haakon |
| «Gå tilbake og prøv igjen» kan gi en side fra hurtigbufferen med den gamle nøkkelen (B, E) | low | Stemmer for skjemaer uten `never_cache`, men da kommer brukeren til samme side igjen, og lenken til `/` gir en ny side. Teksten er Haakons beslutning. | avvist, tatt opp med Haakon |
| Utløpt økt og utdatert nøkkel samtidig gir ikke meldingen om utløpt økt (E) | low | Stemmer, men slik var det også med Djangos side. Utlogging og en utløpt økt gir ingen ny CSRF-nøkkel, så de to skjer nesten aldri samtidig. | avvist |
| `overskriftsniva` godtar alle verdier (B, E) | low | Bare to maler bruker maldelen, og testene sjekker begge nivåene. | avvist |
| Grunnen til at `never_cache` mangler, er ikke testet (B) | low | Stemmer. | patch: e-posten står ikke på siden |
| `DJANGOS_TEKST` fanger ikke tekstene om Origin og Referer (B) | low | Stemmer: `REASON_BAD_ORIGIN` og `REASON_NO_REFERER` har ikke «CSRF». V sa at alle tekstene har det, men det stemmer ikke. | patch: «checking failed» og en test med feil Origin |
| Overskriftsregexen tåler ikke attributter (B) | low | Stemmer. | patch |
| Utdatert setning om startsiden i spec 1.2 (B) | false | Det er en merknad fra da story 1.2 ble bygget, og den står som historikk. | avvist |
| Spec-en mangler 1.4 i `context` og har en tom triagetabell (B) | — | Rettingen ville vært å endre spec-en for denne bygget. | avvist |
| Verification Gap | — | Ingen hull. Påstanden om `reason` er rettet over. | — |

## Verification

**Commands:**
- `cd app && .venv/Scripts/pytest -q -p no:cacheprovider` -- expected: alt består
- `cd app && .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: ingen endringer

**Manual checks:**
- To faner med Logg inn: logg inn i den ene og send skjemaet i den andre. Den norske siden vises, og lenken virker.
