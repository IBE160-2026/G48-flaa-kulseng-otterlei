---
title: 'Story 4.2 og 4.3: Gap-analyse i steg 3 og egen CV i testmodus'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'edcc08a87d02c04765679bdbe2081af4b5cc7fad'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Analyser» lager bare nøkkelordanalysen (story 3.3). Brukeren ser aldri hvilke krav i annonsen CV-en dekker, og brev (5.4) og CV-forslag (6.2) har ingen gap-analyse å bygge på.

**Approach:** «Analyser» kaller `ki.hent_klient().gap_analyse()` i `ki_las`, utenfor transaksjonen, og lagrer svaret kryptert på `Analyse` med `ki_status` (migrering 0004). Steg 3 viser kravlista over nøkkelordkortet. Story 4.3 kommer i samme PR, slik epics.md krever: egen CV i testmodus gir `ki_status="ikke_i_testmodus"` og forklaringen med «Prøv eksempel A». Krav: FR-5, FR-10, FR-11, NFR-1 – NFR-6. UX: UX-DR15, UX-DR16, UX-DR29 – UX-DR32. Styres av AD-3, AD-5, AD-6, AD-8, AD-9, AD-10, AD-12, AD-15, AD-17, AD-20.

## Boundaries & Constraints

**Always:**
- Rekkefølge i `kjor_analyse`: finn nøkkelordene, les CV-teksten (uten transaksjon), kjør `gap_analyse` i `ki_las(bruker.pk)`, og så én kort `transaction.atomic` som leser CV-en på nytt, kjører `match`, sletter gammel `Analyse` og lager ny (AD-8, AD-12).
- `IkkeITestmodus` lagrer analysen med `gap_analyse=None` og `ki_status="ikke_i_testmodus"`. Andre `KIFeil` lagrer ingenting og gir `BrukerFeil` med teksten fra `kjerne/meldinger.py`. Viewet viser den med `skjema.add_error(None, ...)` (AD-20).
- Gap-analysen lagres med `model_dump(mode="json")` og leses med `GapAnalyse.model_validate()` (AD-9).
- KI-tekst vises med escaping, aldri `|safe`, i en blokk med `lang` etter `Analyse.sprak` (NFR-3, UX-DR15).

**Never:**
- Ingen `nokkelord_forklaring` eller `forklaring_feilet` (4.6), ingen «Lag søknad» (5.4), ingen CV-forslag (6.2).
- Ingen endring i `ki/` (klientene, promptene, lagrede svar) eller i `nokkelord/`.
- Views importerer ikke `ki` (AD-2).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Gap-analyse | `falsk_ki` for A: Python, Git matcher; SQL, Førerkort klasse B mangler (i blandet rekkefølge) | 302 til `/resultat/`. «2 av 4 krav dekket», ✓ «Matcher» først, så ! «Mangler», med begrunnelsene, «Laget av KI», `lang`, KI-varselet øverst | N/A |
| Eksempel A i testmodus | Ekte `TestmodusKlient`, CV og annonse fra A | `ki_status="ok"`, kravene fra `gap_analyse__nb.json` vises | N/A |
| KI-feil | `KITidsavbrudd`, `KIUtilgjengelig`, `KIUgyldigSvar` | Steg 2 med status 200, annonsen i feltet, `KI_FEILET` i feiloppsummeringen | Gammel analyse beholdes uendret |
| Forbruksgrense / nøkkel | `KIForbruksgrense` / `KIUgyldigNokkel` | `KI_FORBRUKSGRENSE` / `KI_UGYLDIG_NOKKEL` | Som over |
| Lås opptatt | Låsen holdes allerede for brukeren | `KI_OPPTATT` i feiloppsummeringen, ingen KI-kall | Ingenting lagres |
| Egen CV i testmodus (4.3) | `falsk_ki(feil=IkkeITestmodus())` | Nøkkelordene vises. I stedet for kravlista står `IKKE_I_TESTMODUS` med lenke til README, og hovedknappen er «Prøv eksempel A» (POST til `/eksempel/A/`, ender i steg 1 med A) | N/A |
| CV endret under kallet | CV-teksten er en annen i transaksjonen enn den som ble sendt | Ingenting lagres, sender til siste steg | N/A |
| Gammel rad | `Analyse` uten gap (`ki_status="ok"`, `gap_analyse=None`) | Steg 3 viser nøkkelordene uten kravkort | N/A |

</frozen-after-approval>

## Code Map

- `app/analyse/models.py` -- `Analyse.gap_analyse = KryptertJSONFelt(null=True, blank=True, default=None)` og `ki_status` (`CharField`, `KIStatus` med `ok` og `ikke_i_testmodus`, standard `ok`). Docstringen.
- `app/analyse/migrations/0004_*.py` -- ny, på `0003_annonse_og_nokkelord`, med docstring.
- `app/analyse/tjenester.py` -- `kjor_analyse` og `steg3_kontekst` (utvid `only()`). Bruker `ki.hent_klient()` gjennom modulen, `kjerne.las.ki_las`, `kjerne.feil.BrukerFeil`.
- `app/analyse/views.py` -- `annonse`: fang `BrukerFeil`, `skjema.add_error(None, feil.melding)`.
- `app/kjerne/meldinger.py` -- `README_KI_MODUS` (lenke til `#testmodus-og-ki-modus` på GitHub) og `KRAV_DEKKET`-formatet.
- `app/templates/analyse/annonse.html` -- `ki=True` på knapperaden, fjern kommentaren om data-ki.
- `app/templates/analyse/resultat.html` -- KI-varsel og kravkort der malkommentaren står, eller testmodus-forklaringen og «Prøv eksempel A».
- `app/static/css/komponenter.css` -- kravrad etter DESIGN.md (22 px rundt ikon, fet krav, merke, begrunnelse i `small`/`text-muted`, tynne skillelinjer).
- `app/analyse/tests/test_steg3.py` -- `test_egen_cv_i_testmodus_...` forventer nå ett `gap_analyse`-kall.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/models.py` + migrering 0004 -- feltene -- AD-8.
- [x] `app/analyse/tjenester.py` -- ny flyt i `kjor_analyse`, `_ki_feilmelding(feil)`, `steg3_kontekst` med `krav` sortert matcher først (stabilt), `antall_dekket`, `ikke_i_testmodus`.
- [x] `app/analyse/views.py` + `annonse.html` -- KI-feil og «Jobber …».
- [x] `app/templates/analyse/resultat.html` + CSS -- kravkortet og 4.3-tilstanden.
- [x] `app/analyse/tests/test_gap_analyse.py` -- ny, hele matrisen, pluss at README har overskriften lenken peker på.
- [x] `README.md`, `docs/testplan.md`, `sprint-status.yaml` -- oppdater for 4.2 og 4.3.

**Acceptance Criteria:**
- Given hele testsuiten, when `pytest` kjøres fra `app/`, then alle tester passerer uten nettverk.

## Implementation Notes

- Claude skrev koden selv i økten, uten underagent for implementeringen. Underagentene ble bare brukt i gjennomgangen.
- `ki_feilmelding(feil)` ble offentlig (uten `_`), og meldingene ble fire konstanter: `README_KI_MODUS_TEKST`, `README_KI_MODUS_URL`, `README_KI_MODUS_OVERSKRIFT` og `PROV_EKSEMPEL_A`, pluss `KRAV_DEKKET`.
- Tre tester fra story 3.3 ble endret: knappen «Analyser» har nå `data-ki` (`test_steg2.py`), egen CV i testmodus gjør nå ett KI-kall (`test_steg3.py`), og AD-10-sjekken i `test_steg3.py` tar bort README-lenken til GitHub før den ser etter tall i lenkene.
- «Prøv eksempel A» vises bare i testmodus, fordi `/eksempel/A/` gir 404 i KI-modus.
- Sjekket i nettleseren (Playwright, testmodus): eksempel A gir «2 av 4 krav dekket» med Python og Git først, og egen CV gir forklaringen, «Se README» og «Prøv eksempel A».

## Spec Change Log

- 2026-12-09, Haakons gjennomgang av PR #154: (1) «Dette erstatter CV-en din og analysen.» over «Prøv eksempel A», koblet med `aria-describedby` (ny variabel `beskrevet_av` i `felles/knapperad.html`). (2) En eksempel-CV med en annonse som ikke hører til eksempelet, gir `IKKE_I_TESTMODUS_ANNEN_ANNONSE` uten README-lenke og uten «Prøv eksempel A». Ole godkjente teksten. (3) Test av at gap-analysen er kryptert. Mindre funn som ble rettet, med Oles ja: test av AD-12, `gap_analyse` i testen for steg 4, ventetiden vises ikke i testmodus, ny kommentar og nytt navn på to tester. Dobbelt trykk uten JavaScript er utsatt. `ki_feilmelding` blir i `analyse/tjenester.py`. KEEP: resten av flyten i `kjor_analyse` er uendret.

## Review Triage Log

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| Tom gap-analyse gir «0 av 0 krav dekket» (B, E) | low | Skjer hvis KI gir `krav=[]`. | patch: `har_gap = bool(krav)`, ny test |
| AD-10-testen ble svakere (B, E) | medium | Regexen sjekket bare lenker som starter med `/`. | patch: fjern bare `README_KI_MODUS_URL` før sjekken |
| README-testen lager ikke ankeret fra overskriften (B) | low | Overskrift og URL kunne gli fra hverandre. | patch: ankeret regnes fra overskriften |
| Planfiler og KI-logg mangler (B, E) | — | Var ikke gjort ennå da diffen ble laget. | gjort i egne commits |
| Én stor commit (B) | low | Sant, men koden henger sammen. Dokumentasjonen kommer i egne commits. | avvist |
| Ingen melding når CV-en endres under KI-kallet (B, E) | low | Sjeldent (to faner). Brukeren havner i steg 2 der analysen er slettet av den nye CV-en. En melding krever ny tekst i UX. | defer |
| Gammel `ikke_i_testmodus`-analyse i KI-modus viser testmodus-tekst (B, E) | low | Bare når appen byttes fra testmodus til KI-modus med en analyse fra før. | defer |
| Lagret JSON som ikke passer `GapAnalyse` gir 500 (E) | false | Bare `kjor_analyse` skriver feltet, med `model_dump` av en validert modell. | avvist |
| Feil som ikke er `KIFeil` gir 500 (E) | false | `ClaudeKlient` og `TestmodusKlient` gjør alle feil om til `KIFeil` (AD-3). | avvist |
| Fremtidige `ki_status`-verdier vises ikke (E) | false | Bare `ok` og `ikke_i_testmodus` finnes. 4.6 legger til sin egen visning. | avvist |
| Eldre forespørsel kan overskrive nyere analyse (E) | false | Låsen slippes før lagringen, men to analyser etter hverandre er begge gyldige, og den siste vinner (AD-8). | avvist |
| Navn i spec-en avviker fra koden (B, E) | low | Retting ville vært å endre spec-en. Forklart i Implementation Notes. | avvist |
| Testene sjekker mindre enn navnene sier (B) | low | Filnavnet er nok til å vise at CV-en til A er lagret, og `test_eksempel.py` tester resten. | avvist |
| Verification Gap | — | Ingen funn. | — |

## Design Notes

CV-en leses to ganger: først for KI-kallet, så i transaksjonen. Er teksten endret i mellomtiden, ville gap-analysen gjelde en gammel tekst (AD-8, FR-8), så ingenting lagres og brukeren sendes til siste steg (der den nye CV-en allerede har slettet analysen). Dette er Claudes valg, fordi spec-en ellers ikke sier hva som skal skje.

## Verification

**Commands:**
- `cd app && pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: ingen endringer

**Manual checks:**
- Eksempel A i nettleseren: «Jobber …» på «Analyser», kravlista i steg 3. Egen CV: forklaringen og «Prøv eksempel A».
