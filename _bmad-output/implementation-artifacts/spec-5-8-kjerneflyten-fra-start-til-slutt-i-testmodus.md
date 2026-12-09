---
title: 'Story 5.8: Kjerneflyten fra start til slutt i testmodus'
type: 'feature'
created: '2026-12-09'
status: 'done'
baseline_commit: '820c5993dfc512bc83f4cb9bf4f624412114b6f9'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Ingen test går gjennom hele kjerneflyten slik sensor gjør: registrere, laste opp CV, lime inn annonsen, «Analyser» og «Lag søknad». De eksisterende testene hopper over registrering og opplasting (`force_login`, `bruk_eksempelpar`). README sier heller ikke hvordan sensor går gjennom flyten i testmodus (SM-1, SM-10, NFR-1).

**Approach:** En ny testfil kjører flyten med Djangos testklient og de ekte tjenestene i testmodus (`TestmodusKlient`, ikke `falsk_ki`). Én test laster opp `A/cv.pdf`, og én bruker eksempelknappen A med annonsen som fylles inn i steg 2. README får en kort oppskrift for sensor, og testplanen får en rad for SM-1 i KI-modus. Akseptansekriteriene står under story 5.8 i `epics.md`.

**Beslutninger:**
- **Stablet på #163 (5.6), som bygger på #162 (5.4):** «Lag søknad» finnes bare der. PR-en får `feature/5-6-nytt-brev` som base (Henrik, 2026-12-09).
- **Uten gap-analysen:** 4.2 (#154) er ikke flettet, og `_gap_analyse` gir en tom analyse. Testene sjekker nøkkelordene og brevet nå. At testen også skal sjekke gap-analysen i steg 3 når #154 er flettet, føres i `deferred-work.md` og en issue (Henrik, 2026-12-09).
- **SM-1 i KI-modus etter 4.2:** Raden i testplanen står som «ikke kjørt». Henrik kjører den med API-nøkkelen når 4.2 er flettet, så gap-analysen er med (Henrik, 2026-12-09).
- **Hele spec-en beholdes** (omtrent 1850 tokens): testene, README og testplanen hører til samme story (Henrik, 2026-12-09).

## Boundaries & Constraints

**Always:**
- Testene bruker bare URL-ene, med feltene malene sender. Ingen tjenester eller modeller kalles direkte.
- Claude kalles aldri: `ki.ClaudeKlient` byttes med noe som feiler testen hvis det brukes, i tillegg til `pytest-socket`.
- Forventede verdier leses fra eksempelparet (`fasit.json`, `annonse.txt`, `svar/brev__nb__formell__fullt_utkast.json`) gjennom `ki.eksempelpar`, ikke skrevet inn for hånd.
- Steg 3 og 4 har ikke `meldinger.IKKE_I_TESTMODUS`, og steg 3 har kortet «Lag søknad». Ellers feiler testen tydelig.

**Never:**
- Ingen endring i koden i appen, i `ki/` eller i de lagrede svarene. Finner testen en feil i appen, stopper arbeidet, og den meldes til Henrik.
- Ikke `falsk_ki`, `force_login` eller `bruk_eksempelpar` i de to testene.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Flyten med opplasting | Ny database, testmodus. Registrer, logg ut og inn, last opp `A/cv.pdf`, send teksten fra feltet uendret, lim inn `A/annonse.txt`, «Analyser», «Lag søknad» (formell, fullt utkast) | Steg 3: Git og Python under «Finnes i CV-en», SQL og førerkort klasse B under «Mangler i CV-en». Steg 4: «Utkastet er klart» og `brevtekst` fra den lagrede JSON-en i feltet | Feiler med meldingen hvis `IKKE_I_TESTMODUS` vises |
| Flyten med eksempelknappen | Som over, men eksempelknappen A i steg 1 og annonsen som allerede står i steg 2 | Samme steg 3 og steg 4 | Som over |
| Claude-vakten | `ki.ClaudeKlient` byttet ut | Ingen kall | Testen feiler hvis den kalles |

</frozen-after-approval>

## Code Map

- `app/kontoer/tests/test_registrering.py:30`, `test_innlogging.py:39` -- registrering (`email`, `passord`, `personvern=on`, minst 8 tegn) og innlogging (`username`, `password`). Utlogging: `POST kontoer:logg_ut`.
- `app/dokumenter/views.py:127-145` -- opplasting til `/cv/` (`fil`), så `POST {"tekst"}` til `dokumenter:cv_tekst` med teksten fra feltet uendret (`tekst_i_feltet`, `analyse/tests/test_eksempel.py:72`), så hashen treffer.
- `app/analyse/views.py:95-101` -- `POST /eksempel/A/`. `analyse/tjenester.py:213-233` fyller inn annonsen i steg 2. Regex for feltet: `analyse/tests/test_steg2.py:58`.
- `app/analyse/forms.py:84-154` -- steg 2 (`annonse`, `sprak=nb`, `onskede_nokkelord=""`) og `BrevSkjema` (`svarform=fullt_utkast`, `tone=formell`, `fra=steg3`).
- `app/templates/analyse/resultat.html:50-94` -- brikkene og kortet. Gjenbruk `brikker()` (`test_steg3.py:66`) og `kortet()` (`test_lag_soknad.py:115`).
- `app/templates/analyse/brev.html:73,90` og `analyse/tjenester.py:155` (`brevtekst`) -- forventet tekst i `brevtekst`-feltet.
- `app/ki/__init__.py:18` -- `hent_klient` slår opp `ClaudeKlient` i modulen, så `monkeypatch.setattr(ki, "ClaudeKlient", …)` virker.
- `README.md:62` -- `### Testmodus og KI-modus`. Ny underseksjon «Prøv kjerneflyten» rett etter, med stegene for eksempel A og hva sensor skal se.
- `docs/testplan.md` -- ny seksjon for story 5.8 etter 5.7, med raden SM-1 i KI-modus.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/tests/test_kjerneflyt.py` -- de to flytene og Claude-vakten, én test per rad i matrisen -- SM-1, SM-10.
- [x] `README.md` -- «Prøv kjerneflyten» med eksempel A i testmodus -- NFR-1.
- [x] `docs/testplan.md` -- seksjon for 5.8: SM-1 i KI-modus for hånd og flyten i nettleseren etter README -- PRD §9, AD-17.
- [x] `_bmad-output/implementation-artifacts/deferred-work.md` -- punktet om gap-analysen i testen når #154 er flettet. Issuen lages av hovedøkten -- beslutningen over.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given en ny klone fulgt etter README, when sensor går gjennom «Prøv kjerneflyten», then ser sensor de samme brikkene i steg 3 og brevet i steg 4 som testene sjekker.

## Implementation Notes

- Underagenten skrev `test_kjerneflyt.py` med tre tester: `test_flyten_med_opplasting`, `test_flyten_med_eksempelknappen` og `test_claude_vakten_stopper_testen`. Vakten er en autouse-fikstur som bytter `ki.ClaudeKlient` med en funksjon som kaller `pytest.fail`. Den er ikke en `Exception`, så appen kan ikke fange den. Den tredje testen viser at vakten slår til i KI-modus.
- Brikkene sammenlignes som mengder med `fasit.nokkelord`, og brevet med `avsnitt` fra svarfila satt sammen med tomme linjer. Den skjulte verdien `fra` leses fra kortet.
- Underagenten sjekket at testen kan feile: med en setning ekstra i annonsen feilet den med meldingen om at hashen ikke traff eksempelpar A.
- Hovedøkten rettet to ting i dokumentasjonen: brevet begynner med «Hei,» på egen linje (README og testplanen), og avsnittet om installasjon i README sa fortsatt at steg 2 «kommer i Epic 3».
- Issuen om gap-analysen er #167, laget ved fullføringen, fordi steg 3 i `bmad-build` ikke gjør noe mot GitHub.
- Det andre akseptansekriteriet (sensor i nettleseren) er dekket av testene, som går gjennom de samme URL-ene og feltene. Raden «Flyten i nettleseren etter README» i testplanen står som «ikke kjørt» til Henrik har prøvd den.
- `pytest` (hele samlingen, hovedøkten): 1316 bestått og 2 xfail.
- Etter gjennomgangen: underagenten rettet de åtte punktene som fikk rute `patch` (CSRF håndheves med `Client(enforce_csrf_checks=True)` og nøkkelen fra hvert skjema, «Norsk» sjekkes i steg 2, brikkene sammenlignes som sorterte lister, meldingen når kortet mangler, personvern og FR-11 i README, `deferred-work.md` og epic-konteksten). Hovedøkten fjernet `{% csrf_token %}` fra `annonse.html` en kort stund og så at begge flyttestene feilet. `pytest`: 1316 bestått og 2 xfail.
## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V). Hele samlingen før gjennomgangen: 1316 bestått, 2 xfail.

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| V1/B7 Testene håndhever ikke CSRF, så et manglende `{% csrf_token %}` i et skjema i flyten gir 403 i nettleseren mens testene består | medium | Stemmer. `client` har `enforce_csrf_checks=False`, og ingen annen test sjekker tokenet i registrering, innlogging, steg 1, steg 2 eller kortet i steg 3. | patch |
| B6 `analyser()` sender `sprak="nb"` uten å sjekke at «Norsk» er valgt i steg 2 | low | Stemmer. README sier «La «Norsk» stå». Rettingen er å lese det valgte språket fra skjemaet, som i steg 3. | patch |
| E3 Brikkene sammenlignes som mengder, så en brikke som vises to ganger, blir ikke fanget | low | Stemmer. Rettingen er å sammenligne sorterte lister. | patch |
| E1 `uten_fr11` på `GET /resultat/` og `GET /resultat/brev/` kan ikke feile, fordi meldingen bare vises etter `POST` | low | Stemmer i dag. Med en CV som ikke er A, mangler kortet, og feilmeldingen sier ikke at hashen ikke traff. Sjekkene på `GET` beholdes som vern, og meldingen ved manglende kort forklares. | patch |
| B4/E5 README nevner ikke avkrysningen for personvern ved registrering | low | Stemmer. `registrer.html:21` krever den, og sensor får en feil ved første forsøk. | patch |
| E4 README sier at appen «sier fra» med en annen CV, men da vises bare «Tilbake» i steg 3 | low | Stemmer. `resultat.html:88-92` viser bare «Tilbake» når `lag_soknad` er usann (til 4.3). Meldingen kommer bare med CV A og en annen annonse. | patch |
| B11 Punktet i `deferred-work.md` nevner ikke at README og testplanraden må oppdateres når 4.2 er flettet | low | Stemmer. Issue-nummeret føres inn ved fullføringen. | patch |
| B9 `epic-5-context.md` nevner ikke stablingen og at gap-analysen og SM-1 i KI-modus venter på 4.2 | low | Stemmer. Én linje under 5.8. | patch |
| B10/E6/V Raden «Tilbakeknappen» under 5.7 i testplanen sier «404 til Epic 3» | low | Stemmer, men raden fantes før denne storyen (`820c599`). | defer |
| B1 KI-logginnlegget mangler | false | Skrives av hovedøkten ved fullføringen, som for 5.4 og 5.6. | avvist |
| B2 Spec-fila er usporet | false | Den committes sammen med endringene. | avvist |
| B3 Sprintstatusen står på `in-progress` | false | Steg 5 i `bmad-build` setter `review`. | avvist |
| B5 Sitatene av brevet i README sjekkes ikke av noen test | low | Svarene endres bare når `lag_lagrede_svar` kjøres med vilje i KI-modus, og raden i testplanen prøves for hånd. En test som leser README, gir mer kobling enn den sparer. | avvist |
| B8 Vakten dekker bare `ki.ClaudeKlient` | false | V fant ingen andre steder i koden som lager `ClaudeKlient`, og `pytest-socket` stopper nettverkskall. Funnet gjelder en tenkt framtidig import. | avvist |
| E2 Det forventede brevet speiler ikke normaliseringen i `brevtekst` | low | Svarfila er sjekket inn og har ingen tomme avsnitt. En ny fil med tomme linjer gir en synlig feil, ikke en skjult. Å speile normaliseringen dupliserer logikk fra appen. | avvist |
## Verification

**Commands:**
- `cd app && .venv/bin/pytest analyse/tests/test_kjerneflyt.py` -- expected: de nye testene består.
- `cd app && .venv/bin/pytest` -- expected: alt består.

**Manual checks (if no CLI):**
- Følg «Prøv kjerneflyten» i README i nettleseren i testmodus.
