---
title: 'Story 5.4: Be om søknad i steg 3'
type: 'feature'
created: '2026-12-09'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'a292d0198f3e64e965709073d8480ff372b0ef39'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Steg 3 (`/resultat/`, story 3.3) viser nøkkelordanalysen, men brukeren kan ikke be om søknaden. Steg 4 (5.3) finnes, men ingenting lager et `Brev`, så kjerneflyten (SM-1) stopper i steg 3.

**Approach:** Steg 3 får kortet «Hvordan vil du ha søknaden?» med svarform, tone og «Lag søknad» (UX-DR19). `POST /resultat/brev/` kjører `analyse.tjenester.lag_brev(bruker, tone, svarform)`, lagrer `Brev` og sender til steg 4 (Post/Redirect/Get). KI-feil viser steg 3 på nytt med valgene og meldingen. Krav: FR-4, FR-6, FR-7, FR-11, NFR-5, NFR-6. Akseptansekriteriene står under story 5.4 i `epics.md`.

**Beslutninger (Henrik, 2026-12-09):**
- **Uten gap-analysen:** Story 4.2 (Ole) er ikke bygget, så `Analyse` har ingen gap-analyse. `lag_brev` sender `mangler` fra `samle_mangler(GapAnalyse(krav=[]), resultat)`, altså bare nøkkelordene som mangler. Gap-analysen hentes på ett sted i `analyse/tjenester.py`, som 4.2 bytter ut. Avviket føres i `epics.md` under 5.4 og 4.2, og Ole får beskjed i PR-en.
- **Stablet på #147:** Branchen `feature/5-4-be-om-soknad` bygger på `feature/3-3-analyser-nokkelord`. PR-en får den som base, og byttes til `main` når #144 og #147 er flettet.
- **Uten 4.3:** Med egen CV i testmodus vises ikke kortet, og «Tilbake» står alene. «Prøv eksempel A» kommer i story 4.3.

## Boundaries & Constraints

**Always:**
- Views kaller bare `analyse.tjenester` og skjemaer, og importerer aldri `ki` (AD-2). Data hentes med `request.user`.
- KI-kallet går gjennom `ki.hent_klient()` (kalt gjennom modulen) inne i `ki_las(bruker.id)`, utenfor `transaction.atomic`. Lagringen skjer etterpå i en kort transaksjon (AD-12).
- `KIFeil` oversettes til `BrukerFeil` på ett sted: `KIUgyldigNokkel` gir `KI_UGYLDIG_NOKKEL`, `KIForbruksgrense` gir `KI_FORBRUKSGRENSE`, `IkkeITestmodus` gir `IKKE_I_TESTMODUS`, og resten gir `KI_FEILET` (AD-20). 4.2 og 6.2 skal kunne bruke den samme.
- Ved feil lagres eller slettes ingenting, og et tidligere `Brev` står (AD-8).
- `@never_cache`, og metoden sjekkes før innloggingen. Brevteksten er aldri i økten, URL-en, meldinger eller logger. Flagget `nytt_brev` er lov (AD-10).
- Skjemaet virker uten JavaScript. Radioknappene står i `fieldset` med `legend`.

**Never:**
- Ingen migrering, ingen endring i `ki/`, i promptene eller i de lagrede svarene.
- Ingen gap-analyse i steg 3 og ingen «Prøv eksempel A» (4.2 og 4.3). Ikke «Lag nytt brev» i steg 4 (5.6).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Første gang | Analyse uten `Brev` | Kortet med fullt utkast og formell valgt | N/A |
| Senere | `Brev` med kun forslag og uformell | De verdiene er valgt | N/A |
| Lag søknad | Gyldig `POST`, falsk KI gir et brev | `Brev` lagret, `nytt_brev` satt, 302 til `/resultat/brev/` | N/A |
| Erstatter | Gammelt `Brev` finnes | Det nye erstatter det, ett `Brev` | N/A |
| KI-feil | `falsk_ki(feil=KITidsavbrudd())` | Steg 3 med 200, `KI_FEILET` i oppsummeringen, valgene står | Gammelt `Brev` uendret |
| Feiltypene | Ugyldig nøkkel, forbruksgrense, `IkkeITestmodus` | Meldingen for hver type | Ingenting lagres |
| Egen CV i testmodus | Testmodus, CV er ikke A, B eller C | Ingen kort i steg 3. Direkte `POST` gir `IKKE_I_TESTMODUS` | Ingenting lagres |
| Låst | `ki_las` opptatt | `KI_OPPTATT` | Ingenting lagres |
| Uten analyse | `POST` uten `Analyse` | 302 til siste steg | N/A |
| Ugyldig valg | `tone=sint` | Steg 3 med melding ved feltet | Ingen KI-kall |

</frozen-after-approval>

## Code Map

- `app/analyse/tjenester.py` -- `steg3_kontekst(bruker)` (linje 244) får skjemaet og om kortet vises. Ny `lag_brev(bruker, tone, svarform)`, ny `_gap_analyse(analyse)` som gir `GapAnalyse(krav=[])` til 4.2, og en funksjon som oversetter `KIFeil` til `BrukerFeil`. Importer `ki` som modul (`import ki`, `from ki import modeller as ki_modeller`, `from ki.mangler import samle_mangler`). `finn_eksempelpar` og `er_testmodus` er importert fra før.
- `app/analyse/views.py` -- `brev` (5.3) har `@require_safe` og innloggingen før metoden. Den får `GET`, `HEAD` og `POST`, med metoden først. `POST` lager skjemaet, kaller `lag_brev`, setter `request.session["nytt_brev"] = True` og sender videre. `BrukerFeil` gir `skjema.add_error(None, feil.melding)` og `analyse/resultat.html` med status 200.
- `app/analyse/forms.py` -- nytt `BrevSkjema` med `svarform` og `tone` (`RadioSelect`, valgene fra `kjerne.valg`, feiltekster fra `meldinger.py`). Følg `AnnonseSkjema`.
- `app/templates/analyse/resultat.html` -- kortet nederst. Skjemaet heter `skjema`, så feiloppsummeringen i `base.html` virker. Radioknapper som `.valg` i `analyse/annonse.html`. `felles/knapperad.html` med `hovedknapp="Lag søknad"`, `ki=True` og `tilbake_url` til steg 2, i stedet for den frittstående «Tilbake».
- `app/kjerne/meldinger.py` -- tekstene for tone og svarform. `KI_*` og `IKKE_I_TESTMODUS` finnes.
- `app/kjerne/las.py` (`ki_las`), `app/kjerne/feil.py` (`BrukerFeil`), `app/ki/port.py` (feiltypene), `app/ki/mangler.py`, `app/ki/modeller.py` (`Innstillinger`, `Brev`, `GapAnalyse`), `app/conftest.py` (`falsk_ki`). Leses, endres ikke.
- `app/analyse/tests/test_steg3.py`, `test_brev.py` -- mønsteret for testene.

## Tasks & Acceptance

**Execution:**
- [ ] `app/kjerne/meldinger.py`, `app/analyse/forms.py` -- `BrevSkjema` -- FR-4, AD-20.
- [ ] `app/analyse/tjenester.py` -- `lag_brev`, `_gap_analyse`, oversettingen av `KIFeil` og kortet i `steg3_kontekst` -- AD-3, AD-8, AD-12.
- [ ] `app/analyse/views.py` -- `POST` på `brev` -- UX-DR35.
- [ ] `app/templates/analyse/resultat.html` -- kortet -- UX-DR19, UX-DR30.
- [ ] `app/analyse/tests/test_lag_soknad.py` -- én test per rad i matrisen, også at valgene står etter en KI-feil, og at `mangler` er nøkkelordene som mangler.
- [ ] `docs/testplan.md` -- seksjon for 5.4 (venting, uten JavaScript, tastatur og 320 px, KI-modus). `epics.md` -- merknad under 5.4 og 4.2 om gap-analysen. Sprintstatus, KI-logg.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given testmodus og eksempel A med annonsen fylt inn, when Henrik trykker «Analyser» og «Lag søknad», then vises brevet i steg 4.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alt består.
- `cd app && .venv/bin/python manage.py makemigrations --check --dry-run` -- expected: ingen endringer.

**Manual checks (if no CLI):**
- Steg 1 til 4 med eksempel A i testmodus i nettleseren, med «Jobber …» på «Lag søknad».
