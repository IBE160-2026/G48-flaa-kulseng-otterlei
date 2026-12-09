---
title: 'Story 4.6 (del 2): KI-forklaringen av nøkkelordanalysen i steg 3'
type: 'feature'
created: '2026-12-09'
status: 'in-progress'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '0f6991da884f27fad35b1398e283f0232a9b77fe'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-6-2-vise-cv-forslagene-i-steg-3.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** KI-laget kan forklare nøkkelordresultatet (del 1), men «Analyser» kaller aldri `nokkelord_forklaring`, `Analyse` har ikke noe felt for forklaringen, og steg 3 viser den ikke.

**Approach:** Migrering 0006 gir `Analyse.forklaring` (kryptert JSON) og `ki_status="forklaring_feilet"`. `kjor_analyse` kjører forklaringen som tredje steg i samme `ki_las` når gap-analysen har lyktes. Steg 3 viser den i `<details>` «Hva betyr nøkkelordanalysen?» i nøkkelordkortet, og en feil gir «Forklaringen kunne ikke lages» med [Prøv forklaringen igjen] (`POST /resultat/forklaring/`), etter mønsteret fra 4.2 og 6.2. Krav: FR-10, FR-11, FR-21, NFR-3 – NFR-6. UX: UX-DR15, UX-DR17, UX-DR30, UX-DR31. Styres av AD-2, AD-7, AD-8, AD-9, AD-10, AD-12, AD-20.

## Boundaries & Constraints

**Always:**
- `nokkelord.match` kjøres før KI-kallet på CV-teksten som sendes, og samme `resultat` går til `nokkelord_forklaring` og lagres. Transaksjonen sjekker som før at CV-teksten er uendret (AD-7, AD-8, AD-12).
- Forklaringen kjøres bare når gap-analysen ga svar. `IkkeITestmodus` i gap-analysen gir ingen forklaring (FR-11). En `KIFeil` i forklaringen (også `IkkeITestmodus`) lagrer analysen med gap-analysen, `forklaring=None` og `ki_status="forklaring_feilet"`.
- Lagres med `model_dump(mode="json")` og leses med `Forklaring.model_validate()` (AD-9).
- «Prøv forklaringen igjen» kjører bare forklaringen, i `ki_las`, utenfor transaksjonen, og overskriver bare `forklaring` og `ki_status`. Gap-analysen og nøkkelordene endres ikke. Feil gir `BrukerFeil` og steg 3 med status 200 og feiloppsummeringen, som i 6.2 (AD-20).
- KI-tekst med escaping, aldri `|safe`, med `lang` etter `Analyse.sprak`. «Laget av KI» i `<details>`. Merknaden har `lang="nb"`.
- Knappen er sekundær, med `data-ki` og ventetiden (UX-DR30).

**Never:**
- Ingen endring i `ki/` (klientene, prompten, de lagrede svarene, evalueringen).
- Ingen endring i `lag_cv_forbedring`, brevet eller eksporten, utover at `hent_brev` ikke leser `forklaring`.
- Views importerer ikke `ki` (AD-2). Ingen ID i URL-er (AD-10).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Analyser | `falsk_ki` gir gap og forklaring | Kallene er `gap_analyse`, så `nokkelord_forklaring` med `resultat` lik det som lagres. `ki_status="ok"` | N/A |
| Steg 3 med forklaring | Forklaring med 1 omformulering | `<details>` uten `open`, summary «Hva betyr nøkkelordanalysen?», «Laget av KI», forklaringen og omformuleringen med `lang` | N/A |
| Eksempel A i testmodus | Ekte `TestmodusKlient` | Forklaringen fra `nokkelord_forklaring__nb.json` vises | N/A |
| Egne nøkkelord, eksempelpar i testmodus | A med `onskede_nokkelord=["docker"]` | Den lagrede forklaringen med `TESTMODUS_EGNE_NOKKELORD` | N/A |
| Egen CV i testmodus | Gap gir `IkkeITestmodus` | Ett kall (`gap_analyse`). Ingen forklaring og ingen knapp | N/A |
| Forklaringen feiler | Gap ok, forklaring `KITidsavbrudd` | Analysen lagres med gap, `forklaring_feilet`. Steg 3: kravene, nøkkelordene, «Forklaringen kunne ikke lages» og knappen | N/A |
| Prøv igjen lykkes | `forklaring_feilet`, `falsk_ki` gir forklaring | 302 til `/resultat/#nokkelord-tittel`, `ok`, forklaringen vises. Gap og nøkkelord uendret | N/A |
| Prøv igjen feiler | `KITidsavbrudd` / `KIForbruksgrense` / `KIUgyldigNokkel` | Steg 3 med 200, meldingen i feiloppsummeringen, melding og knapp står | Ingenting lagres |
| Lås opptatt | Låsen holdes | `KI_OPPTATT`, ingen KI-kall | Ingenting lagres |
| Prøv igjen uten feil | `ki_status="ok"` eller ingen analyse | 302 til siste steg, ingen KI-kall | N/A |
| Analysen byttet under kallet | Ny analyse i en annen fane | Ingenting lagres, 302 til siste steg | N/A |
| Ingen nøkkelord i annonsen | `funnet` og `mangler` tomme | Ingen forklaring kjøres, `ok` | N/A |
| Gammel rad | `forklaring=None`, `ok` | Ingen `<details>`, ingen knapp | N/A |
| `GET` på `/resultat/forklaring/` | – | 302 til `/resultat/` | N/A |

**Beslutninger (Ole, 2026-12-09):**
- Omformuleringene står i en liste uten egen overskrift, med nøkkelordet i fet skrift foran forslaget. Ingen ny tekst i `kjerne/meldinger.py` for dette.
- «Prøv forklaringen igjen» bygges nå, som akseptansekriteriene sier, selv om den står som punkt 3 på kuttlisten i EXPERIENCE.md.
- Spec-en holdes samlet (rundt 2 400 tokens), fordi den har ett mål, som spec-ene for 4.2 og 6.2.
- Vurderingsfeltet i KI-logginnlegget står tomt. Det er Oles felt, og Ole skriver det selv.

</frozen-after-approval>

## Code Map

- `app/analyse/models.py` -- `KIStatus.FORKLARING_FEILET = "forklaring_feilet"` (17 tegn, `max_length=20` holder). `Analyse.forklaring = KryptertJSONFelt(null=True, blank=True, default=None)`. Docstringen (story 4.6, migrering 0006).
- `app/analyse/migrations/0006_forklaring.py` -- ny, på `0005_cv_forslag`: feltet og de nye valgene.
- `app/analyse/tjenester.py` -- `kjor_analyse` (linje ~270): `match` flyttes før `ki_las`, forklaringen kjøres etter gap-analysen inne i låsen, og transaksjonen bruker samme `resultat`. Ny `lag_forklaring(bruker) -> Analyse | None` etter mønsteret i `lag_cv_forbedring`. `steg3_kontekst`: legg `onskede_nokkelord` og `forklaring` til `only()` og gi `forklaring` (`Forklaring` eller `None`), `har_forklaring`, `forklaring_feilet`, `egne_nokkelord_merknad` (`er_testmodus()` og `onskede_nokkelord`) og tekstene. `hent_brev`: `analyse__forklaring` i `defer()`. Oppdater docstringen. Gjenbruk `ki_feilmelding`, `ki_las`, `BrukerFeil`.
- `app/analyse/views.py` -- ny `forklaring` som kopi av `cv_forbedring` (`never_cache`, GET sender til `/resultat/`, `BrukerFeil` med `forms.Form(data={})`), omdirigering til `/resultat/#nokkelord-tittel`. Docstringen.
- `app/analyse/urls.py` -- `resultat/forklaring/`, navn `analyse:forklaring`. Docstringen.
- `app/kjerne/meldinger.py` -- `FORKLARING_FEILET` og `TESTMODUS_EGNE_NOKKELORD` finnes. Nye: `FORKLARING_TITTEL` («Hva betyr nøkkelordanalysen?») og `FORKLARING_PROV_IGJEN` («Prøv forklaringen igjen»).
- `app/templates/analyse/resultat.html` -- i nøkkelordkortet, under brikkene: `<details class="forklaring">` eller meldingen med et `POST`-skjema til `analyse:forklaring` (sekundærknapp, `data-ki`, `aria-describedby`, ventetid, som `cv-forslag-skjema`). `har_forklaring` legges til betingelsen for KI-varselet. Malkommentaren.
- `app/static/css/komponenter.css` -- `summary` med minst 44 px høyde og synlig fokus, liste med omformuleringer (nøkkelordet i `<strong>`, uten overskrift). Gjenbruk `cv-forslag`-stilene der de passer.
- `app/conftest.py` -- `FalskKlient._svar`: er verdien i `svar` et unntak, kastes det. Da kan gap lykkes og forklaringen feile i samme test. Docstringen.
- `app/analyse/tests/test_gap_analyse.py` -- testene som gir `falsk_ki(svar={"gap_analyse": ...})` og kjører «Analyser», får også `nokkelord_forklaring`, og `klient.kall` i den første testen får to kall.
- `app/analyse/tests/test_forklaring.py` -- ny, hele matrisen. Mønster: `test_cv_forbedring.py` (CSRF med `enforce_csrf_checks`, kryptert i databasen, to brukere).

## Tasks & Acceptance

**Execution:**
- [ ] `app/conftest.py` -- unntak som svar -- så gap og forklaring kan styres hver for seg.
- [ ] `app/analyse/models.py` + migrering 0006 -- feltet og statusen -- AD-8, AD-9.
- [ ] `app/analyse/tjenester.py` -- tredje steg i `kjor_analyse`, `lag_forklaring`, `steg3_kontekst`, `hent_brev`.
- [ ] `app/analyse/views.py`, `urls.py`, `kjerne/meldinger.py` -- viewet og tekstene.
- [ ] `app/templates/analyse/resultat.html` + CSS -- `<details>`, merknaden, meldingen og knappen.
- [ ] `app/analyse/tests/test_forklaring.py` + `test_gap_analyse.py` -- hele matrisen, og de gamle testene oppdatert.
- [ ] `README.md` (mappeoversikten for `analyse/`, linje ~123), `docs/testplan.md`, `sprint-status.yaml` (4.6 `review`), `deferred-work.md` (punktet om appdelen får `status: Løst`) -- oppdater.
- [ ] `docs/ki-logg/2026-12-09-story-4-6-del-2.md` + tabellen -- med tomt vurderingsfelt, som er Oles og som Ole skriver selv.

**Acceptance Criteria:**
- Given hele testsuiten, when `pytest` kjøres fra `app/` uten nettverk, then alle tester passerer.
- Given `makemigrations --check`, when den kjøres, then er det ingen endringer som mangler migrering.
- Given steg 3 med forklaring, when siden lastes, then er `<details>` lukket og nås med tastatur.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Design Notes

Valg Claude har gjort, fordi brukeren knapt merker dem:
- Forklaringen kjøres ikke når annonsen ga null nøkkelord. Det er ingenting å forklare, og et kall koster penger.
- Merknaden om egne nøkkelord står når appen er i testmodus og analysen har ønskede nøkkelord. Den regnes ut når siden vises, ikke lagres, som `testmodus` ellers i malene.
- Etter vellykket «Prøv igjen» hopper siden til nøkkelordkortet (`#nokkelord-tittel`), som etter CV-forslagene i 6.2. `<details>` er fortsatt lukket, som UX-DR17 sier.
- Gap-analysen og forklaringen kjøres etter hverandre i samme lås, så «Analyser» tar lengre tid i KI-modus. Ventetiden på knappen er uendret («vanligvis 10–30 sekunder»).

## Verification

**Commands:**
- `cd app && pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: ingen endringer

**Manual checks:**
- Eksempel A i nettleseren (testmodus): «Analyser», åpne «Hva betyr nøkkelordanalysen?» med tastatur, sjekk «Laget av KI» og at den er lukket når siden lastes. Med egne nøkkelord: merknaden. Egen CV: ingen forklaring.
