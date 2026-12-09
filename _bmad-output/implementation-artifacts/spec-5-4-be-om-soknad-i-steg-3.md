---
title: 'Story 5.4: Be om søknad i steg 3'
type: 'feature'
created: '2026-12-09'
status: 'done'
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
- [x] `app/kjerne/meldinger.py`, `app/analyse/forms.py` -- `BrevSkjema` -- FR-4, AD-20.
- [x] `app/analyse/tjenester.py` -- `lag_brev`, `_gap_analyse`, oversettingen av `KIFeil` og kortet i `steg3_kontekst` -- AD-3, AD-8, AD-12.
- [x] `app/analyse/views.py` -- `POST` på `brev` -- UX-DR35.
- [x] `app/templates/analyse/resultat.html` -- kortet -- UX-DR19, UX-DR30.
- [x] `app/analyse/tests/test_lag_soknad.py` -- én test per rad i matrisen, også at valgene står etter en KI-feil, og at `mangler` er nøkkelordene som mangler.
- [x] `docs/testplan.md` -- seksjon for 5.4 (venting, uten JavaScript, tastatur og 320 px, KI-modus). `epics.md` -- merknad under 5.4 og 4.2 om gap-analysen. Sprintstatus, KI-logg.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given testmodus og eksempel A med annonsen fylt inn, when Henrik trykker «Analyser» og «Lag søknad», then vises brevet i steg 4.

## Implementation Notes

- **Base:** #144 og #147 ble flettet til `main` 2026-12-09 kl. 14:00 og 14:01, mens storyen ble bygget. `main` inneholder hele basen (`a292d01`), så PR-en går rett mot `main` og trenger ikke stables.
- Underagenten skrev koden fra spec-en. `steg3_kontekst(bruker, skjema=None)` lager `BrevSkjema` med valgene fra det siste `Brev`, og sier om kortet vises (`lag_soknad`). `lag_brev` stopper egen CV i testmodus før KI-kallet med den samme sjekken (`_kan_lage_brev`), og gir `None` hvis analysen er slettet eller erstattet mens KI jobbet.
- `Brev.svarform` ble først lagret fra svaret til KI-klienten. Etter gjennomgangen (B6) lagres valget fra skjemaet.
- `ki_feil_til_bruker_feil(feil)` er den felles oversettingen. `_gap_analyse(analyse)` er stedet 4.2 kobler seg på.
- `SVARFORM_UGYLDIG` og `TONE_UGYLDIG` er tekster underagenten valgte, fordi UX-dokumentene ikke har noen.
- `test_brev.py`: testen som ventet 405 på `POST` til steg 4, er skrevet om. `test_lag_soknad.py` har 30 tester, også en ekte kjøring i testmodus fra eksempel A gjennom «Analyser» og «Lag søknad» til steg 4 for begge svarformene. Testene setter `TESTMODUS` med `override_settings`, fordi arkitekturtesten bare tillater `settings.TESTMODUS` i `kjerne/testmodus.py`.
- KI-logginnlegget og sprintstatusen skrives av hovedøkten.
- Underagenten stoppet under rettingene etter gjennomgangen, fordi brukergrensen var nådd. Hovedøkten sjekket at rettingene var gjort, og fjernet tomme linjer etter en plassholdertest underagenten hadde fjernet selv.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V). Hele samlingen før gjennomgangen: 1298 bestått, 2 xfail.

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| V1 Ingen test viser at KI-kallet i `lag_brev` skjer utenfor transaksjonen (AD-12) | medium | Funnet fra V er allerede bekreftet: KI-kallet kan flyttes inn i `transaction.atomic` uten at en test feiler. | patch |
| B6 `Brev.svarform` lagres fra KI-svaret, ikke fra valget | low | Stemmer. `ki/modeller.py` sier at koden setter svarformen ut fra `Innstillinger`. Rettingen er å lagre argumentet `svarform`. | patch |
| B13 Ingen test av `HEAD` på `/resultat/brev/` etter byttet fra `require_safe`, og tomme `ids` i én parametrisering | low | `HEAD` er dekket av `test_head_godtas` i `test_brev.py` fra 5.3. De tomme `ids` stemmer. | patch (`ids`) |
| B5 Merknadene i `epics.md` står midt i kjeden av Gitt/Når/Så | low | Stemmer for 5.4 (mellom «Så kaller den» og «Og lagrer») og 4.2. Flyttes til slutten av blokken. | patch |
| B10 Testplanen har ingen manuell sjekk av feilveien i KI-modus | low | Stemmer. Rad lagt til (ugyldig nøkkel). | patch |
| B11 Seksjonen for 5.4 står mellom 3.3 og 4.4 i testplanen | low | Stemmer. Flyttes etter 5.7. | patch |
| B2/B3/B4 KI-loggen mangler commits, testresultat, den tredje beslutningen og gjennomgangen, og én setning har feil årsak | low | Stemmer. Rettes i innlegget, og hashene føres inn etter commit. | patch |
| B9 KI-feil logges ikke, så gruppa ser ikke hvorfor et kall feilet i KI-modus | low | Stemmer, men logging gjelder alle KI-operasjonene (4.2, 6.2) og AD-10. Det bør avgjøres for alle samtidig. | defer |
| B12/E3 Ugyldig `POST` med egen CV i testmodus gir lenker i feiloppsummeringen til felt som ikke vises | low | Stemmer, men krever en `POST` laget for hånd, siden kortet ikke vises. Rettingen gir en ny gren. | avvist |
| E1 Uten JavaScript gir et dobbeltklikk `KI_OPPTATT` i nettleseren, mens det første kallet lagrer brevet | low | Stemmer i teorien. Med JavaScript stopper `skjema.js` andre trykk. Uten JavaScript og med dobbeltklikk er det sjelden, og rettingen gir en ny gren. | avvist |
| E2 Analysen erstattes mens KI jobber, og brukeren sendes tilbake uten melding | low | Stemmer, men krever «Analyser» i en annen fane i løpet av KI-kallet. Rettingen gir en ny melding og gren. | avvist |
| B7 Tidsluke mellom `exists()` og `create` gir `IntegrityError` | false | `DATABASES` har `transaction_mode: IMMEDIATE` (`config/settings.py:157`). Transaksjonen tar skrivelåsen ved starten, så en sletting i en annen fane kan ikke komme imellom. | avvist |
| B8 `steg3_kontekst` og `lag_brev` leser CV-en fra ulike kilder | false | Brukeren har én `CV`, og `Analyse.cv` er den samme raden (`OneToOne`). | avvist |
| B1 Sprintstatusen står på `in-progress`, mens spec-en er `in-review` | false | Steg 5 i `bmad-build` setter storyen til `review` før commit. | avvist |

## Verification

**Commands:**
- `cd app && .venv/bin/pytest` -- expected: alt består.
- `cd app && .venv/bin/python manage.py makemigrations --check --dry-run` -- expected: ingen endringer.

**Manual checks (if no CLI):**
- Steg 1 til 4 med eksempel A i testmodus i nettleseren, med «Jobber …» på «Lag søknad».
