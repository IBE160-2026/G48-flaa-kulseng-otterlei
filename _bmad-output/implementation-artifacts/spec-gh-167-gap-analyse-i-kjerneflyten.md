---
title: 'Issue #167: Gap-analysen i kjerneflyten (oppfølging av story 5.8)'
type: 'chore'
created: '2026-12-10'
status: 'done'
baseline_commit: '8d768b11e0d7c39b7860d2d5c859030e37427a6c'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-8-kjerneflyten-fra-start-til-slutt-i-testmodus.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Story 5.8 ble bygget før gap-analysen (story 4.2, #154) var flettet. Testene for kjerneflyten sjekker derfor ikke kortet «Krav i annonsen» i steg 3. README sier fortsatt at «Gap-analysen i steg 3 kommer med story 4.2», og raden i testplanen nevner den ikke (issue #167, `deferred-work.md`).

**Approach:** De to flyttestene i `test_kjerneflyt.py` sjekker også gap-analysen i steg 3 mot `A/svar/gap_analyse__nb.json` og `fasit.json` for eksempel A. «Prøv kjerneflyten» i README og raden «Flyten i nettleseren etter README» i testplanen beskriver det sensor ser av gap-analysen.

**Beslutninger:**
- **SM-1 i KI-modus** (punkt 4 i #167) kjøres av Henrik med API-nøkkelen etter denne PR-en, og ikke av Claude. Raden i testplanen får bare en ny merknad: den venter ikke lenger på 4.2.
- **Den utdaterte setningen om annen CV** i samme avsnitt i README («steg 3 har bare «Tilbake» … (til story 4.3)») rettes til det 4.3 gjør nå: forklaringen fra FR-11 og «Prøv eksempel A». Den beskriver noe som ikke stemmer lenger (Claude, 2026-12-10).
- **KI-forklaringen og CV-forslagene i README:** Punkt 4 i «Prøv kjerneflyten» nevner også «Hva betyr nøkkelordanalysen?» (4.6) og knappen «Vis forslag til CV-en» (6.2), med én setning hver. Testene endres bare for gap-analysen, fordi 4.6 og 6.2 har egne tester (Henrik, 2026-12-10).

## Boundaries & Constraints

**Always:**
- Testene bruker bare URL-ene og HTML-en, som i 5.8. Forventede verdier leses fra eksempelparet (`hent_eksempelpar`, `svarfil`) og `meldinger.KRAV_DEKKET`, ikke skrevet inn for hånd.
- Gap-sjekken legges i `sjekk_steg_3_og_lag_soknad`, så begge flytene får den.
- README og testplanen sier det samme som testene sjekker.

**Never:**
- Ingen endring i koden i appen, i `ki/` eller i de lagrede svarene. Finner testen en feil i appen, stopper arbeidet, og den meldes til Henrik.
- Ikke `falsk_ki`, `force_login` eller `bruk_eksempelpar`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Gap-analysen i steg 3, begge flytene | Etter «Analyser» med CV og annonse fra eksempel A | KI-varselet og kortet «Krav i annonsen» med «2 av 4 krav dekket». Radene står i rekkefølgen Python, Git (Matcher), SQL, Førerkort klasse B (Mangler), med begrunnelsen fra svarfila. Kravene som matcher og mangler, er de samme som i `krav_matcher` og `krav_mangler` i fasiten | Feiler med en tydelig melding hvis kortet mangler |

</frozen-after-approval>

## Code Map

- `app/analyse/tests/test_kjerneflyt.py:198` -- `sjekk_steg_3_og_lag_soknad`. Legg gap-sjekken etter `uten_fr11` og før brikkene. Oppdater docstringen øverst, som sier at steg 3 ikke har gap-analysen.
- `app/analyse/tests/test_gap_analyse.py:79` -- `kravrader(html)` gir `(krav, status)` i rekkefølgen på siden. Kopier den (sammen med en hjelper for begrunnelsen), fordi testfilene ikke importerer fra hverandre.
- `app/templates/analyse/resultat.html:106-125` -- KI-varselet, `<h2 id="krav-tittel">Krav i annonsen</h2>`, `<p class="krav-dekket">`, `kravrad kravrad--{status}`, `kravrad-krav` og `kravrad-begrunnelse`.
- `app/analyse/tjenester.py:536-538,573` -- sortert stabilt med de som matcher først, og `meldinger.KRAV_DEKKET.format(dekket=…, totalt=…)`.
- `app/ki/eksempelpar.py:59` -- `svarfil(PAR, "gap_analyse", sprak="nb")`. `Fasit.krav_matcher` og `krav_mangler` (`:185`) er lister med `.krav`.
- `README.md:68-81` -- «Prøv kjerneflyten». Punkt 4 får gap-analysen. Avsnittet etter lista har setningen som skal bort og den utdaterte setningen om 4.3.
- `docs/testplan.md:408,414,415` -- «Hva» for 5.8, «Forventet» i «Flyten i nettleseren etter README» og merknaden i «SM-1 i KI-modus».
- `_bmad-output/implementation-artifacts/deferred-work.md:195` -- punktet fra 5.8. Får en `status:`-linje som de andre løste punktene (f.eks. linje 112): delvis løst, bare SM-1 i KI-modus gjenstår.

## Tasks & Acceptance

**Execution:**
- [x] `app/analyse/tests/test_kjerneflyt.py` -- gap-sjekken i steg 3 i begge flytene, og docstringen -- SM-1, FR-5, issue #167.
- [x] `README.md` -- punkt 4 i «Prøv kjerneflyten» og avsnittet etter -- NFR-1, SM-10.
- [x] `docs/testplan.md` -- «Hva», «Forventet» og merknaden for SM-1 -- PRD §9.
- [x] `_bmad-output/implementation-artifacts/deferred-work.md` -- `status:` på punktet fra 5.8 -- issue #167.

**Acceptance Criteria:**
- Given at `{% if har_gap %}` i `resultat.html` er satt til en falsk verdi en kort stund, when flyttestene kjøres, then feiler begge med meldingen om kortet (prøven tilbakestilles).
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.

## Implementation Notes

- `sjekk_gap_analyse(html)` i `test_kjerneflyt.py` kalles i `sjekk_steg_3_og_lag_soknad` etter `uten_fr11` og overskriften, før brikkene. Den sjekker overskriften «Krav i annonsen» (med meldingen om kortet hvis den mangler), KI-varselet, `KRAV_DEKKET` regnet ut fra svarfila, radene (krav, status) og begrunnelsene i samme rekkefølge som svarfila sortert stabilt med de som matcher først, og at kravene som matcher og mangler, er de samme som i fasiten. `kravrader` er kopiert fra `test_gap_analyse.py`, og `begrunnelser` er ny.
- Prøven fra akseptansekriteriet: med `{% if False and har_gap %}` i `resultat.html` feilet begge flyttestene med meldingen om kortet. Malen ble tilbakestilt med `git checkout`.
- README: i tillegg til setningen om annen CV (beslutningen) var også setningen om CV-en til A med en annen annonse utdatert. Den sa at kortet «Lag søknad» vises, men siden PR #154 ber steg 3 om annonsen til eksempelet og viser ikke kortet (`test_eksempel_a_med_annen_annonse_gir_meldingen_fra_testmodus`, `test_eksempel_cv_med_annen_annonse_ber_om_annonsen_til_eksempelet`). Den er rettet i samme avsnitt, og gruppa bør bekrefte det.
- `pytest` (hele samlingen fra `app/`): 1468 bestått og 2 xfail. `test_kjerneflyt.py`: 3 bestått.
- Etter gjennomgangen: underagenten rettet de seks punktene med rute `patch`. Kortet sjekkes nå med `<p class="krav-dekket">`, som bare finnes i gap-grenen, KI-varselet må stå før kortet, `kravrader` kalles én gang, README sier hva testen sjekker og ikke sjekker, «Forventet» i testplanen nevner forklaringen og CV-forslagene, og merknaden om SM-1 står i «Hva». `pytest` (hovedøkten): 1468 bestått og 2 xfail.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-10): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V, ingen funn). Hele samlingen før gjennomgangen: 1468 bestått, 2 xfail.

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| B4/E1 Sjekken av overskriften skiller ikke gap-kortet fra kortet med FR-11-meldingen (samme `<h2 id="krav-tittel">`), så med `IKKE_I_TESTMODUS_ANNEN_ANNONSE` feiler testen uten den tydelige meldingen | low | Stemmer (`resultat.html:126-131`). `uten_fr11` sjekker bare `IKKE_I_TESTMODUS`. Testen feiler fortsatt, men på `krav-dekket` uten melding. Rettingen er å sjekke `<p class="krav-dekket">` med meldingen. | patch |
| B5/E2 KI-varselet kommer også fra `har_forklaring`, så sjekken er ikke knyttet til gap-analysen, og meldingen lover en plassering som ikke sjekkes | low | Stemmer (`resultat.html:106`). Rettingen er å sjekke at varselet står før `id="krav-tittel"`, som i `test_gap_analyse.py:129`. | patch |
| B2 README sier at «den samme flyten» kjøres automatisk, men testen sjekker ikke forklaringen og CV-forslagene som punkt 4 nå nevner | low | Stemmer. Én setning i README rettes til å si hva testen sjekker. | patch |
| B3 «Forventet» i raden «Flyten i nettleseren etter README» nevner ikke forklaringen og knappen som README punkt 4 nevner | low | Stemmer, og spec-en sier at README og testplanen skal si det samme. | patch |
| B10 Resultatkolonnen for SM-1 brukes til en lang merknad | low | Stemmer. Resultatet blir «ikke kjørt», og merknaden flyttes til «Hva». | patch |
| B7 `kravrader(html)` kalles to ganger | low | Stemmer. Direkte retting. | patch |
| B8/E3 Assertionene etter overskriften har ingen melding | low | pytest viser begge sidene for `==`-sammenligningene. Den eneste `in html`-sjekken (`krav-dekket`) får melding i rettingen av B4/E1. | avvist |
| B6 Testen regner ut rekkefølgen med samme regel som appen | low | Den faste rekkefølgen sjekkes allerede i `test_eksempel_a_gir_det_lagrede_svaret` (`test_gap_analyse.py:151`), og spec-en sier at verdiene ikke skal skrives inn for hånd. | avvist |
| B1 KI-logginnlegget mangler | false | Skrives av hovedøkten ved fullføringen, som for 5.8. | avvist |
| B9 Det står ikke om PR-en lukker #167 | false | Det avgjøres i PR-beskrivelsen. #167 holdes åpen til Henrik har kjørt SM-1. | avvist |
| B11 Ingen test dekker den nye README-teksten om annen CV | false | Begge grenene er dekket av `test_lag_soknad.py:335` og `test_gap_analyse.py:356`, og E bekreftet dem mot malen. | avvist |
| E4 Regex-en i `kravrader` kan gå over til neste rad hvis en rad mangler `kravrad-krav` | false | Hver `<li class="kravrad">` i malen har alltid `kravrad-krav` (`resultat.html:116-119`), og hjelperen er kopiert uendret fra `test_gap_analyse.py`. | avvist |

## Verification

**Commands:**
- `cd app && .venv/bin/pytest analyse/tests/test_kjerneflyt.py` -- expected: de tre testene består.
- `cd app && .venv/bin/pytest` -- expected: alt består.

**Manual checks (if no CLI):**
- Følg «Prøv kjerneflyten» i README i nettleseren i testmodus. Steg 3 viser det punkt 4 sier.
