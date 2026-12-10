---
title: 'Story 6.2: Vise CV-forslagene i steg 3'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'a5db854eab63ddbd07959e3c11bda0454182b098'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-4-2-gap-analyse-i-steg-3-med-lagrede-svar.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** KI-operasjonen `cv_forbedring` og de lagrede svarene finnes (6.1), men `CVForbedring` er et tomt skjelett, og brukeren kan ikke be om eller se CV-forslag i steg 3.

**Approach:** Migrering 0005 gir `CVForbedring` et kryptert felt med forslagene. Ny tjeneste `lag_cv_forbedring(bruker)` kjører KI-kallet slik `kjor_analyse` gjør i 4.2, og `POST /resultat/cv-forbedring/` lagrer og sender tilbake til `/resultat/`, der forslagene vises i et eget kort under nøkkelordkortet. Krav: FR-11, FR-14, FR-18, NFR-3 – NFR-7. UX: UX-DR15, UX-DR18, UX-DR29 – UX-DR32, UX-DR35, UX-DR36. Styres av AD-2, AD-8 – AD-10, AD-12, AD-15, AD-17, AD-20, AD-22.

## Boundaries & Constraints

**Always:**
- Rekkefølge i `lag_cv_forbedring`: les analysen og CV-teksten (uten transaksjon), lag `mangler = samle_mangler(gap, nokkelordresultat)` (tom `GapAnalyse` når `gap_analyse` er `None`), kjør `ki.hent_klient().cv_forbedring(cv_tekst, annonse, sprak, mangler)` i `ki_las(bruker.pk)`, så én kort `transaction.atomic` som henter analysen på nytt og overskriver bare `CVForbedring` (AD-8, AD-12).
- `IkkeITestmodus` gir `BrukerFeil(meldinger.IKKE_I_TESTMODUS)`, andre `KIFeil` gir `BrukerFeil(ki_feilmelding(feil))`, og en opptatt lås gir `KI_OPPTATT`. Ingenting lagres. Viewet viser steg 3 på nytt med status 200 og feilen via `skjema.add_error(None, …)` (AD-20).
- Forslagene lagres som `[f.model_dump(mode="json") for f in svar.forslag]` og leses med `CVForslag.model_validate()` (AD-9).
- Et forslag der `normaliser(del_av_cv)` er tom eller ikke finnes i `normaliser(cv.tekst)`, vises med en merknad (Ole 2026-12-07, issue #97). Regelen for KI-innhold: en oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok. Merknaden er derfor en oppfordring til å sjekke, ikke en påstand om at forslaget er oppdiktet.
- KI-tekst vises med escaping, aldri `|safe`, i en liste med `lang` etter `Analyse.sprak`. Merknaden har `lang="nb"`.
- Knappen har `data-ki` og den felles ventetilstanden (NFR-6, UX-DR30). Den vises ikke når `ki_status="ikke_i_testmodus"` (UX-DR32).

**Never:**
- Ingen endring i `ki/` (prompten, klientene, lagrede svar). Prompten følger allerede regelen over.
- Ingen «Lag søknad», valg av svarform eller nytt brev (5.4), ingen KI-forklaring (4.6).
- Views importerer ikke `ki` (AD-2). Ingen ID i URL-er (AD-10).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Første gang | Analyse uten forslag | Sekundærknappen «Vis forslag til CV-en» under nøkkelordkortet | N/A |
| Lage forslag | `falsk_ki` gir 2 forslag | 302 til `/resultat/`. Kortet «Forslag til CV-en» med «Laget av KI», `lang`, `del_av_cv` og `forslag` per forslag. `mangler` i kallet er `samle_mangler` | N/A |
| Eksempel A i testmodus | Ekte `TestmodusKlient` | Forslagene fra `cv_forbedring__nb.json` vises | N/A |
| Har forslag | `CVForbedring` finnes, også med `Brev` | Forslagene vises uten KI-kall, knappen er sekundær med «Lag nye forslag» | N/A |
| Lage nye | Trykk igjen | Bare `CVForbedring` overskrives, analysen og brevet er urørt | N/A |
| Sitat ikke i CV-en | `del_av_cv` står ikke i CV-teksten, eller er tom | Forslaget vises med merknaden | N/A |
| KI-feil | `KITidsavbrudd`, `KIUtilgjengelig`, `KIUgyldigSvar` / `KIForbruksgrense` / `KIUgyldigNokkel` | Steg 3 med 200 og `KI_FEILET` / `KI_FORBRUKSGRENSE` / `KI_UGYLDIG_NOKKEL` i feiloppsummeringen | Ingenting lagres, gamle forslag beholdes |
| Lås opptatt | Låsen holdes | `KI_OPPTATT`, ingen KI-kall | Ingenting lagres |
| Egen CV i testmodus | `falsk_ki(feil=IkkeITestmodus())` | Ingen knapp. Et `POST` gir `IKKE_I_TESTMODUS` | Ingenting lagres |
| Analysen borte under kallet | Ny analyse eller ny CV-tekst i en annen fane | Ingenting lagres, 302 til siste steg | N/A |
| Uten analyse | `POST` uten `Analyse` | 302 til siste steg, ingen KI-kall | N/A |
| To brukere | Bruker 2 har forslag | Bruker 1 ser dem aldri | N/A |

**Beslutninger (Ole, 2026-12-09):**
- Knappen er en sekundærknapp i begge tilstander. Bare teksten skifter, fra «Vis forslag til CV-en» til «Lag nye forslag». Da blir «Lag søknad» fra 5.4 eneste hovedknapp i steg 3 (DESIGN.md: én hovedknapp per steg).
- Merknaden når sitatet ikke finnes i CV-en, er `CV_SITAT_IKKE_FUNNET` i `kjerne/meldinger.py`: «Vi fant ikke dette ordrett i CV-en din. Sjekk at forslaget bygger på det du faktisk har skrevet.»
- Når `Analyse.gap_analyse` er `None`, lages `mangler` med en tom `GapAnalyse(krav=[])`, så bare nøkkelordene som mangler, kommer med.
- Svarer KI med en tom forslagsliste, vises kortet med `CV_FORSLAG_INGEN`: «KI fant ingen forslag til CV-en for denne annonsen.», og knappen heter «Lag nye forslag» (godkjent av Ole 2026-12-09 etter at Claude foreslo det under byggingen).
- Spec-en holdes samlet (omtrent 2 300 tokens), selv om den er over grensen på 1 600: den har ett mål, og spec-en for 4.2 var like stor.

</frozen-after-approval>

## Code Map

- `app/analyse/models.py` -- `CVForbedring.forslag = KryptertJSONFelt(default=list)`. Oppdater docstringen (story 6.2, migrering 0005).
- `app/analyse/migrations/0005_*.py` -- ny, på `0004_gap_analyse_og_ki_status`.
- `app/analyse/tjenester.py` -- ny `lag_cv_forbedring(bruker) -> CVForbedring | None` etter mønsteret i `kjor_analyse`. Gjenbruk `ki_feilmelding`, `ki_las`, `BrukerFeil`. `steg3_kontekst`: les `CVForbedring` og CV-teksten, gi `cv_forslag` (liste med `del_av_cv`, `forslag`, `i_cv`), `har_cv_forslag`, merknaden og knappeteksten. `samle_mangler` fra `ki.mangler`, `normaliser` fra `kjerne.tekst`, `CVForslag` fra `ki.modeller`. Oppdater docstringen.
- `app/analyse/views.py` -- ny `cv_forbedring`: `never_cache`, `require_POST`, `login_required`. Uten analyse eller med `None` fra tjenesten: redirect til `sti_til_siste_steg`. `BrukerFeil`: `skjema = forms.Form(data={})`, `is_valid()`, `add_error(None, feil.melding)`, render `resultat.html` med `steg3_kontekst` + `skjema`, status 200 (feiloppsummeringen i `base.html` leser `skjema`). Docstringen.
- `app/analyse/urls.py` -- `resultat/cv-forbedring/`, navn `analyse:cv_forbedring`.
- `app/kjerne/meldinger.py` -- knappetekstene, korttittelen og merknaden.
- `app/templates/analyse/resultat.html` -- kort «Forslag til CV-en» og skjemaet under nøkkelordkortet, over knapperaden med «Tilbake». Bruk `felles/ki_merke.html` og `felles/ki_varsel.html` (varselet bare én gang). `felles/knapperad.html` gir alltid `knapp--hoved`, så knappen skrives i malen som `knapp knapp--sekundaer` med `data-ki`, `aria-describedby="cv-ventetid"` og ventetiden under, som i knapperaden.
- `app/static/css/komponenter.css` -- liste med forslag og merknad i `small`/`text-muted`, gjenbruk kravrad-stilen der den passer.
- `app/analyse/tests/test_gap_analyse.py` -- mønsteret for testene (`falsk_ki`, oppsett av analyse).
- `app/conftest.py` -- `FalskKlient.cv_forbedring` finnes. Ikke endre.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/models.py` + migrering 0005 -- feltet -- AD-8, AD-9.
- [x] `app/analyse/tjenester.py` -- `lag_cv_forbedring` og utvidet `steg3_kontekst`.
- [x] `app/analyse/views.py`, `urls.py`, `kjerne/meldinger.py` -- viewet og tekstene.
- [x] `app/templates/analyse/resultat.html` + CSS -- kortet, merknaden og knappen.
- [x] `app/analyse/tests/test_cv_forbedring.py` -- ny, hele matrisen.
- [x] `README.md` (mappeoversikten), `docs/testplan.md`, `sprint-status.yaml`, `deferred-work.md` (B5 avgjort) -- oppdater.
- [x] `docs/ki-logg/2026-12-09-story-6-2.md` + tabellen -- med tomt felt for gruppens vurderinger, som Ole skriver selv.

**Acceptance Criteria:**
- Given hele testsuiten, when `pytest` kjøres fra `app/` uten nettverk, then alle tester passerer.
- Given `makemigrations --check`, when den kjøres, then er det ingen endringer som mangler migrering.

## Implementation Notes

- Claude skrev koden selv i økten, uten underagent for implementeringen, som i 4.2. Underagentene brukes bare i gjennomgangen.
- Migreringen heter `0005_cv_forslag.py`. Feltet heter `forslag` og har en liste med `{del_av_cv, forslag}`, ikke hele `CVForbedringer`-objektet.
- `steg3_kontekst` gir `cv_forslag` som `None` før første kall og en liste etterpå. En tom liste fra KI gir kortet med `CV_FORSLAG_INGEN` («KI fant ingen forslag til CV-en for denne annonsen.») og knappen «Lag nye forslag». Claude foreslo det under byggingen, fordi spec-en ikke sa noe om tom liste, og siden ellers ville vist «Lag nye forslag» uten noe kort. Ole godkjente teksten, og den står nå under «Beslutninger».
- KI-varselet står øverst når gap-analysen eller CV-forslagene vises, så det også kommer med på rader fra før 4.2 som har forslag.
- `felles/knapperad.html` er ikke endret. Knappen står i et eget skjema (`cv-forslag-skjema`) med ventetiden under, venstrestilt.
- Etter gjennomgangen (Ole 2026-12-09): bare `cv-forslag-tekst` har `lang` etter språket, ikke hele lista. Det avviker fra ordlyden «i en liste med `lang`» i Boundaries, fordi utdraget er et sitat fra CV-en (punkt 7 i tabellen). Viewet tar også `GET` og sender til `/resultat/`, og et vellykket kall sender til `/resultat/#cv-forslag-tittel`.
- Viewet viser feilen med et tomt, bundet `forms.Form(data={})`, fordi `add_error` på et ubundet skjema feiler (`cleaned_data` finnes ikke).

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V). Claude sjekket funnene mot koden, og Ole bestemte ruten for hvert punkt etter Claudes anbefaling.

| # | Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| 1 | B10a/V1 Ingen test av KI-varselet når bare CV-forslagene slår det på | medium | Fjernes `har_cv_forslag` fra betingelsen, består alle testene, og KI-tekst kan vises uten varsel (NFR-4). | patch: `test_ki_varselet_star_ogsa_uten_gap_analyse` (gap `None` og tom) |
| 2 | V2 Ingen CSRF-test for skjemaet | medium | Uten `{% csrf_token %}` får alle ekte brukere 403, og ingen test feiler. | patch: to tester med `Client(enforce_csrf_checks=True)` |
| 3 | V3 Ingen test av at `forslag` er kryptert | medium | Et vanlig `JSONField` ville bestått alle testene, og CV-utdrag ville ligget i klartekst (AD-9). | patch: `test_forslagene_er_kryptert_i_databasen` |
| 4 | V4 KI-feil etter at analysen ble slettet er ikke testet | low | Grenen `kontekst is None` i viewet hindrer en 500-feil, men ingen test dekket den. | patch: ny test |
| 5 | E1/V-annet `CV.DoesNotExist` i `_cv_forslag` | low | CV slettet i en annen fane mellom spørringene ga 500 i steg 3. | patch: `.filter().first()` og `None` |
| 6 | B5 GET på `/resultat/cv-forbedring/` etter en feil gir 405 | low | Etter en KI-feil står brukeren på adressen, og Enter i adressefeltet ga 405. | patch: GET sender til `/resultat/` |
| 7 | B3 Utdraget får `lang` etter søknadens språk | low | Utdraget er et sitat fra CV-en, som kan være på et annet språk. | patch: `lang` bare på forslaget |
| 8 | B10b KI-feil-testen sjekker ikke at analysen og brevet er urørt | low | Kriteriet krever det, men testen lagde ikke noe brev. | patch: brev og analyse sjekkes i testen |
| 9 | B8/B9/B10c Testplanen og docstringen | low | Raden for 6.1 sa «Venter på story 6.2», og 6.2-delen manglet tastatur, 360 px og mørk modus (NFR-7). | patch: testplanen og docstringen |
| 10 | B6 Brukeren havner øverst i steg 3 etter trykket | low | Forslagene står under to kort, og h1 får fokus. | patch (Ole): omdirigering til `/resultat/#cv-forslag-tittel` |
| 11 | B4/E2 Forslag forkastes uten beskjed når analysen byttes ut under kallet | low | Sjeldent (to faner), utsatt også i 4.2, og en melding trenger ny tekst. | defer |
| 12 | E3 Testmodus-analyse skjuler knappen i KI-modus | low | Bare ved bytte fra testmodus til KI-modus med en gammel analyse. Samme rot som utsatt punkt fra 4.2. | defer |
| 13 | V5 `never_cache` er ikke testet | low | Ingen view i `analyse` har en slik test. Passer som felles test. | defer |
| 14 | B1 Sitat over linjeskift gir merknaden | low | Stemmer, men regelen er den samme som i evalueringsrapporten (E3 i 6.1 ble avvist på samme grunnlag), og merknaden ber bare brukeren sjekke. | avvist |
| 15 | B2 Sitatsjekken finnes to steder | low | En felles funksjon ville fått `analyse` til å importere evalueringskoden for rapporten. Begge følger samme regel (`bool(utdrag) and utdrag in ...`). | avvist |
| 16 | B7 `default=list` gir et misvisende kort for gamle rader | false | Ingen kode skrev `CVForbedring` før 6.2, så det finnes ingen gamle rader. | avvist |
| 17 | B12 Ventetiden er fast tekst, og betingelsen for varselet er uklar | low | Samme faste tekst står i `felles/knapperad.html`. Edge Case Hunter bekreftet at `and` binder sterkere enn `or`, så betingelsen virker. | avvist |
| 18 | B11/B13 KI-logg og spec-endringen mangler i diffen | false | KI-loggen skrives etter gjennomgangen, og spec-en ble holdt utenfor diffen med vilje. Begge kommer med i PR-en. | avvist |

## Verification

**Commands:**
- `cd app && pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: ingen endringer

**Manual checks:**
- Eksempel A i nettleseren (testmodus): «Jobber …» på knappen, forslagene i steg 3, «Lag nye forslag» etterpå. Egen CV: ingen knapp.
