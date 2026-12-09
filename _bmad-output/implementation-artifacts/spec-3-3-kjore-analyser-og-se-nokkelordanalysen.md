---
title: 'Story 3.3: Kjøre «Analyser» og se nøkkelordanalysen (steg 3)'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'd14764614907662857ddfd95f3835b41c296197e'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Analyser» i steg 2 validerer bare skjemaet (story 3.2). Ingenting lagres, og steg 3 (`/resultat/`) finnes ikke, så brukeren får aldri se nøkkelordanalysen, og story 4.2, 4.3 og 6.2 kan ikke starte.

**Approach:** `Analyse` får feltene for annonse, ønskede nøkkelord og nøkkelordresultat (migrering 0003 på 0002). «Analyser» kjører `nokkelord.finn_nokkelord` og `nokkelord.match` i `analyse.tjenester`, erstatter den gamle analysen og sender til steg 3 med Post/Redirect/Get. Steg 3 viser nøkkelordkortet. Steg 2 fylles inn fra analysen (flyttet fra 3.2). Krav: FR-2, FR-4, FR-11, FR-14, FR-15, FR-19, FR-20, NFR-3, NFR-7, SM-8. UX: UX-DR5, UX-DR7, UX-DR17, UX-DR32, UX-DR35, UX-DR36. Styres av AD-2, AD-7, AD-8, AD-9, AD-10, AD-12, AD-20, AD-22.

## Boundaries & Constraints

**Always:**
- Annonsen, de ønskede nøkkelordene og resultatet ligger i krypterte felt (`kjerne/felt.py`). Resultatet lagres med `model_dump(mode="json")` og leses med `Nokkelordresultat.model_validate()` (AD-9).
- Bare `analyse.tjenester` skriver `Analyse` og kaller `nokkelord` (AD-2). Views importerer verken `nokkelord` eller `ki`.
- Den gamle `Analyse` slettes (med `Brev` og `CVForbedring` gjennom `CASCADE`, `.only("pk")`), og den nye lages i samme korte `transaction.atomic` (AD-8, AD-12).
- Alt hentes med `request.user`, og ingen URL har en ID (AD-10). Annonsen havner aldri i økten, URL-en, meldinger eller logger.
- Nøkkelordene vises med Djangos automatiske escaping, aldri `|safe`. Farge er aldri eneste kjennetegn (NFR-3, UX-DR36).
- Tekster brukeren ser, kommer fra `kjerne/meldinger.py` (AD-20).

**Never:**
- Ingen KI-kall, ingen `ki_las`, og ingen felt for gap-analyse, forklaring eller `ki_status` (Epic 4).
- `Analyse.sprak` og migreringen 0002 endres ikke (issue #110).
- Ingen endring i `nokkelord/`, ordlisten eller fasiten.
- Ingen «Lag søknad», «Vis forslag til CV-en» eller KI-varsel i steg 3 ennå (5.4, 6.2, 4.2).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Analyser | Gyldig annonse med Python og SQL, CV med Python | `Analyse` lagret, 302 til `/resultat/`. Steg 3 viser «1 av 2 funnet», Python funnet og SQL mangler | N/A |
| Ny analyse | `Analyse` med `Brev` finnes | Gammel analyse og brev er borte, ny analyse finnes | N/A |
| Ugyldig skjema | Annonse på 50 tegn, analyse finnes | Steg 2 på nytt med feil, som i 3.2 | Den gamle analysen beholdes |
| Ingen nøkkelord | Annonse uten kjente ord, ingen ønskede | Steg 3 viser «Fant ingen kjente nøkkelord i annonsen. Du kan legge til egne nøkkelord i steg 2.» med lenke til `/analyse/`, ingen måler | N/A |
| Ønskede nøkkelord | `onskede="Jira"`, CV uten Jira | Jira står blant de som mangler | N/A |
| Eksempel A i testmodus | Eksempel A, annonsen til A | Python og Git funnet, SQL og førerkort klasse B mangler (fasiten) | N/A |
| Egen CV i testmodus | Egen CV, `falsk_ki` uten svar | Steg 3 vises, og ingen KI-kall er gjort | N/A |
| Uten analyse | `GET /resultat/` med bare CV / uten CV | 302 til `/analyse/` / `/cv/` | N/A |
| Tilbake til steg 2 | Analyse finnes, `GET /analyse/` | Annonsen, språket og de ønskede nøkkelordene (komma og mellomrom mellom) er fylt inn | N/A |
| To brukere | Hver sin analyse | Bruker 1 ser bare sine nøkkelord på `/resultat/` | N/A |
| Rettet CV | Endret CV-tekst i steg 1 etter analysen | Analysen er borte, `/resultat/` sender til `/analyse/` | N/A |
| Innlogging | Analyse finnes, logg inn på nytt | Havner på `/resultat/`, fremdriftslinjen lenker til steg 1 og 2 | N/A |
| Metoder | `POST /resultat/` | 405, også for besøkende | N/A |

</frozen-after-approval>

## Code Map

- `app/analyse/models.py` -- legg til `annonse = KryptertTekstFelt(default="")`, `onskede_nokkelord = KryptertJSONFelt(default=list)` og `nokkelordresultat = KryptertJSONFelt(default=tomt_nokkelordresultat)`. `tomt_nokkelordresultat()` er en funksjon på modulnivå som gir `{"funnet": [], "mangler": [], "andel": 0.0}`, så rader fra før og testene som lager `Analyse(cv=cv)`, virker. Oppdater docstringen.
- `app/analyse/migrations/0003_*.py` -- ny, `dependencies = [("analyse", "0002_brev_og_sprak")]`. Lag den med `makemigrations` og gi den en docstring som 0002.
- `app/analyse/tjenester.py` -- legg til `kjor_analyse(bruker, annonse, sprak, onskede) -> Analyse` og `steg3_kontekst(bruker) -> dict | None`. `steg2_startverdier` fyller inn `annonse`, `sprak` og `onskede_nokkelord` (`", ".join(...)`) fra analysen. Bruk `import nokkelord` og kall `nokkelord.finn_nokkelord` / `nokkelord.match`.
- `app/analyse/views.py` -- `annonse`: gyldig `POST` kaller `kjor_analyse` og sender til `STEG[2].sti`. Legg til `resultat` (`GET`/`HEAD`, `never_cache`, `login_required`). Uten `Analyse`: til `sti_til_siste_steg`.
- `app/analyse/urls.py` -- `path("resultat/", views.resultat, name="resultat")`.
- `app/kjerne/fremdrift.py` -- steg 3 får `reverse_lazy("analyse:resultat")`.
- `app/kjerne/meldinger.py` -- `INGEN_NOKKELORD = "Fant ingen kjente nøkkelord i annonsen. Du kan legge til egne nøkkelord i steg 2."`.
- `app/templates/analyse/resultat.html` -- ny. `h1` «Slik matcher CV-en annonsen». En kommentar markerer plassen der gap-analysen kommer (4.2). `<section class="kort">` med `kort-topp` (`h2` «Nøkkelord» og `felles/ki_merke.html` med `telt_automatisk=True`), teksten «N av M funnet», måleren og to lister med brikker: «Finnes i CV-en» og «Mangler i CV-en». Gjenbruk `.kort`, `.kort-topp` og `.ki-merke`.
- `app/static/css/komponenter.css` -- `.maler` (8 px stolpe, `--farge-aksent`, `forced-colors`-kant) og `.brikke` / `.brikke--mangler` (`--hjorne-full`, stiplet kant og mangler-farge).
- `app/analyse/tests/test_views.py` -- `/` med `Analyse` sender allerede til `STEG[2].sti`. Sjekk at testen fortsatt passer.
- `app/tests/test_slett_konto_data.py:54` -- mønster for å lese SQLite-fila som bytes (`connection.connection.backup`).
- `app/conftest.py` -- `falsk_ki` for testen uten KI-kall.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/models.py`, `app/analyse/migrations/0003_*.py` -- feltene -- AD-8, AD-9, FR-15.
- [x] `app/kjerne/meldinger.py`, `app/analyse/tjenester.py` -- `kjor_analyse`, `steg3_kontekst` og utfyllingen i steg 2 -- AD-7, AD-8, AD-22.
- [x] `app/analyse/views.py`, `app/analyse/urls.py`, `app/kjerne/fremdrift.py` -- Post/Redirect/Get og steg 3 -- UX-DR35, AD-10.
- [x] `app/templates/analyse/resultat.html`, `app/static/css/komponenter.css` -- nøkkelordkortet -- UX-DR17, UX-DR36.
- [x] `app/analyse/tests/test_steg3.py` -- én test per rad i matrisen, pluss: sortering og escaping av et ønsket nøkkelord med `<b>`, krypterte felt (ingen klartekst i SQLite-fila for annonse, ønskede nøkkelord og resultat), resultatet leses tilbake som `Nokkelordresultat`, `never_cache`, måleren har bredden fra andelen. Oppdater testene i `test_steg2.py` som sier at et gyldig skjema blir stående i steg 2, og at annonsen ikke fylles inn fra analysen.
- [x] `README.md`, `docs/testplan.md` (steg 3 i nettleseren: 320 px, mørk modus, tvungne farger, tilbakeknappen etter «Analyser»), `epics.md` (merknaden fra 3.2 er gjort), sprintstatus -- dokumentasjon.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given `makemigrations --check`, when den kjøres, then finnes ingen nye endringer.

## Design Notes

Valg Claude tok, som Haakon kan endre ved godkjenningen:
- Annonsen lagres slik skjemaet renser den (LF og uten mellomrom først og sist). De ønskede nøkkelordene lagres som lista fra skjemaet.
- Steg 3 har ikke KI-varselet før gap-analysen kommer (4.2), fordi siden ikke har KI-tekst ennå.
- Brikkene står i to lister med overskrift (`h3`), så skjermlesere hører hva som finnes og hva som mangler. Den stiplede kanten er i tillegg. Brikkene som finnes, har bare kant (`keyword-chip` i DESIGN.md).
- Måleren er et `<div>` med `aria-hidden="true"`, fordi teksten «N av M funnet» over den sier det samme. Bredden står i `style="width: …%"` (`widthratio`). Endret etter gjennomgangen (B6): først hadde den `role="img"`, og da ble teksten lest to ganger.
- Steg 3 har «Tilbake» til steg 2 nederst (EXPERIENCE.md, «Tilbake / hovedknapp»), lagt til etter gjennomgangen (B4).

## Verification

**Commands:**
- `cd app && .venv/Scripts/pytest` -- expected: hele samlingen består uten nettverk.
- `cd app && .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: ingen endringer.

## Implementation Notes

- Bygget direkte i økten fra spec-en (ingen underagent), fordi all konteksten allerede var lastet.
- Migreringen heter `0003_annonse_og_nokkelord.py`. `tomt_nokkelordresultat` ligger i `analyse/models.py`, så migreringen kan peke på den.
- `kjor_analyse` leser CV-teksten inne i `transaction.atomic`, sammen med slettingen og lagringen, så en ny CV eller rettet tekst i en annen fane ikke kan komme imellom. Nøkkelordanalysen er ren Python og rask, så transaksjonen er fortsatt kort (AD-12). Uten CV gir den `None`, og viewet sender til det siste steget som kan nås.
- `steg3_kontekst` leser bare `nokkelordresultat` (`.only`).
- `test_analysen_finnes_ikke_i_klartekst` bruker `django_db(transaction=True)`, som `tests/test_slett_konto_data.py`. Uten den hang kopieringen av databasen, fordi testtransaksjonen holdt en lås.
- I `test_steg2.py` er testene for at et gyldig skjema blir stående i steg 2, byttet ut med tester for Post/Redirect/Get og for at et ugyldig skjema beholder analysen. Testen av utfyllingen fra analysen sjekker nå annonsen og nøkkelordene.

## Spec Change Log

## Review Triage Log

Tre underagenter (Blind Hunter = B, Edge Case Hunter = E, Verification Gap = V) gikk gjennom diffen hver for seg. Claude sjekket hvert funn mot koden og sorterte dem.

| Funn | Hva | Vurdering | Hva ble gjort |
|---|---|---|---|
| B1 | KI-loggen mangler | avvist | Skrives etter gjennomgangen, i samme PR |
| B2 | Sprintstatusen er `in-progress` | avvist | Settes til `review` når storyen er ferdig |
| B3 | Utdaterte docstringer i `forms.py` og `context_processors.py` | rettet | Oppdatert |
| B4 | Steg 3 mangler «Tilbake» (EXPERIENCE.md) | rettet | Sekundærknapp til steg 2 nederst |
| B5 | Brikkene som finnes, har grønn kant og fyll, ikke som `keyword-chip` i DESIGN.md | rettet | Bare `--farge-kant` |
| B6 | Måleren leses to ganger av skjermlesere | rettet | `aria-hidden="true"` i stedet for `role="img"` |
| B7 | Rader fra før 0003 viser «Fant ingen kjente nøkkelord» | avvist | Før story 3.3 lagde ingen kode i appen en `Analyse` (bare `kjor_analyse` gjør det), så slike rader finnes ikke. At standardverdien kan leses, testes (V1) |
| B8 | Testene sjekker ikke `CVForbedring` og `HEAD` | rettet | Lagt til |
| B9 / V2 | Greinen `kjor_analyse` → `None` i viewet er ikke testet | rettet | Test der CV-en slettes underveis |
| B10 / E5 | `test_annonsen_havner_ikke_…` godtar både 200 og 302 og sjekker ikke meldingene i svaret | rettet | Forventet status per tilfelle, meldingene fra svaret |
| B11 | `steg3_kontekst` regner ut `siste_steg` | avvist | Fremdriftslinjen trenger verdien uansett, og AD-22 sier at den bare regnes ut i `siste_steg` |
| B12 | Testplanen har ingen rad for skjermleser | rettet | Rad lagt til |
| B13 | Testen med to brukere går bare én vei | rettet | Begge veier, og ingen lenke har en ID |
| E1 | `finn_nokkelord` kan ta rundt et sekund for en lang annonse, mens skrivelåsen holdes | rettet | Kjøres før transaksjonen |
| E2 | Et ugyldig lagret resultat gir 500 | avvist | Bare `kjor_analyse` skriver feltet, med `model_dump`. En 500 er riktig signal om en feil i koden |
| E3 | Et langt nøkkelord uten mellomrom gir vannrett rulling | rettet | `overflow-wrap: anywhere` og `max-width: 100%`, og rad i testplanen |
| E4 | Ingen grense for lengden på et ønsket nøkkelord | utsatt | Finnes alt som issue #146 |
| V1 | Ingen test viser `/resultat/` med standardverdien | rettet | `test_analyse_uten_resultat_viser_ingen_nokkelord` |
| V3 | Utdatert kommentar i `test_brev.py` | rettet | Fjernet |

Gjennomgang 2 (2026-12-09): Henrik i PR #147, med `bmad-review`. Claude sjekket funnene mot koden og sorterte dem, og Haakon godkjente forslaget.

| Funn | Hva | Vurdering | Hva ble gjort |
|---|---|---|---|
| H1 | To rader i testplanen står som «Venter på Epic 3», og oppskriften for 5.3 og 7.1 lager `Analyse` for hånd | rettet | Radene sier hvordan analysen lages med «Analyser» og står som «ikke kjørt». Oppskriften henter analysen fra «Analyser» |
| H2 | B7 på nytt: lokale databaser har `Analyse` laget for hånd | rettet (i testplanen) | Avsnitt i testplanen for 3.3: trykk «Start ny søknad» etter `migrate`. Ingen kode, fordi det bare gjelder lokale databaser fra testoppskriften |
| H3 | Ingen test av lenken til steg 4 i steg 3 | rettet | `test_fremdriftslinjen_lenker_til_steg_4_med_brev` |
| H4 | Slettes analysen mellom spørringene i `steg3_kontekst`, gir steg 3 500 | rettet | `max(3, siste_steg(bruker))`, med test |
| H5 | «Analyser» uten endringer sletter brevet | avvist | Akseptansekriteriet i `epics.md` sier at en ny analyse sletter den gamle, og varselet står over knappen. At varselet ikke er koblet til knappen med `aria-describedby`, er utsatt i `deferred-work.md` |
| H6 | `hent_brev` dekrypterer annonsen og resultatet uten å bruke dem | rettet | `.defer()` på de tre feltene, med test der de ikke kan dekrypteres |
| H7 | Tekstene i steg 3 står i malen, ikke i `meldinger.py` | avvist | AD-20 gjelder feiltekster, og meldingen for tomt resultat står i `meldinger.py`. Overskrifter og lenketekster står i malene, som i steg 1, 2 og 4. Linjen under «Always» i spec-en mente det samme |
| H8 | Måleren regner ut bredden på nytt i stedet for å bruke `andel` | rettet | `widthratio resultat.andel 1 100` |
| H9 | Ingen test av 0003 mot rader som finnes fra før | utsatt | Kommentert i issue #113, som gjelder det samme for 0002 |

