---
title: 'Story 3.2: Lime inn annonsen og velge språk og nøkkelord (steg 2)'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '5252d3aab42ceef35e5402224cc3c677972c8dba'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-3-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Steg 2 (`/analyse/`) finnes ikke. «Bruk denne og gå videre» i steg 1 blir stående i steg 1, og brukeren kan ikke lime inn annonsen eller velge språk og nøkkelord, så story 3.3 har ikke noe skjema å bygge på.

**Approach:** Lag steg 2 som en `GET`/`POST`-side i `analyse` med skjemaet `AnnonseSkjema` i `analyse/forms.py`, tegnteller i `static/js/`, personvernpåminnelse og utfylling fra analysen eller eksempelparet. Et gyldig skjema lagres ikke ennå (story 3.3). Krav: FR-3, FR-4, NFR-3, NFR-4, NFR-7, NFR-8. UX: UX-DR7, UX-DR11–14, UX-DR29, UX-DR33, UX-DR35, UX-DR36. Styres av AD-5, AD-6, AD-7, AD-8, AD-10, AD-15, AD-16, AD-20, AD-22.

## Boundaries & Constraints

**Always:**
- Views kaller bare `analyse.tjenester` og importerer aldri `ki` (AD-2). `dokumenter` importerer aldri `analyse` eller `ki`.
- Grensene kommer fra `kjerne/grenser.py`, valgene fra `kjerne/valg.py` og alle tekster brukeren ser fra `kjerne/meldinger.py`.
- Lengden på annonsen telles etter at `\r\n` og `\r` er blitt `\n` og mellomrom først og sist er fjernet.
- Annonsen havner aldri i økten, i URL-en, i meldinger eller i logger (AD-10). Data hentes bare med `request.user`.
- Skjemaet virker uten JavaScript (UX-DR36). Radioknappene står i `fieldset` med `legend`, og alle felt har synlig `<label>`.
- `@never_cache` og `@login_required` på viewet, og metoden sjekkes før innloggingen, som i de andre viewene.

**Never:**
- Ingen migrering og ingen nye felt på `Analyse` (story 3.3). Ingen lagring av skjemaet og ingen kall til `nokkelord` eller `ki`-klienten.
- Ingen endring i `nokkelord/`, `ordliste.json` eller fasiten.
- `start` (`/`) endres ikke: med CV sendes brukeren fortsatt til steg 1 (EXPERIENCE.md).
- Ingen `data-ki` på «Analyser» ennå: knappen starter ikke noe KI-kall før Epic 4.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Gå videre fra steg 1 | CV finnes, «Bruk denne og gå videre» | 302 til `/analyse/` | Ugyldig CV-tekst: steg 1 vises på nytt som før |
| Uten CV | `GET` eller `POST /analyse/` | 302 til `/cv/` | N/A |
| Ny bruker med eksempel-CV | CV-teksten er `les_cv()` på CV-en til A, B eller C, ingen `Analyse` | Annonsen til paret står i feltet, norsk valgt | Endret tekst eller annen CV: tomt felt |
| For kort | Annonse på 99 tegn, eller 120 mellomrom | Steg 2 på nytt, 200, «Annonsen må ha minst 100 tegn.» ved feltet og i oppsummeringen, teksten står i feltet | Ingenting lagres |
| For lang | 15 001 tegn etter `strip()` | «Annonsen kan ha maks 15 000 tegn.» | Ingenting lagres |
| Linjeskift | 15 000 tegn med `\r\n` sendt fra nettleseren | Gyldig (CRLF telles som ett tegn) | N/A |
| Nøkkelord | `"Django, django\nSQL,, "` | `["Django", "SQL"]` | N/A |
| For mange nøkkelord | 21 ulike | Melding ved feltet | Ingenting lagres |
| Ugyldig språk | `sprak=de` | Melding ved feltet | Ingenting lagres |
| Gyldig skjema | Annonse på 100–15 000 tegn | Steg 2 på nytt med verdiene, ingen feil | Ingenting lagres før 3.3 |
| Annen metode | `PUT /analyse/` | 405, også for besøkende | N/A |
| Lagret analyse | `Analyse` med `sprak=en` | Engelsk valgt, varselet «Dette erstatter analysen og utkastet du har nå.» over «Analyser», tomt annonsefelt | N/A |

**Beslutninger (Haakon, 2026-12-09):**
- **Utfylling fra `Analyse`:** 3.2 fyller inn bare språket og viser varselet når en analyse finnes. Annonsen og de ønskede nøkkelordene fylles inn i story 3.3, når feltene finnes. Migreringen blir i 3.3, slik epics.md sier. Avviket føres i epics.md under story 3.2 og 3.3.
- **Fremdriftslinjen:** `analyse` får en context processor som gir `siste_steg` til malene. Verdien regnes ut med `tjenester.siste_steg` bare når en mal bruker den (lat), og bare for innloggede. Steg 1 slutter å sette `siste_steg` selv, så steget regnes ut ett sted (AD-22). Punktet fra 2.2 i `deferred-work.md` merkes som løst for steg 1 og 2.
- Spec-en beholdes hel selv om den er over 1600 tokens: én story, ett mål.
- Gjennomgangen bruker underagenter.

## Code Map

- `app/analyse/views.py` -- legg til `annonse`. Følg mønsteret i `brev` og `ny_soknad` (dekoratorrekkefølge, `sti_til_siste_steg`).
- `app/analyse/urls.py` -- `path("analyse/", views.annonse, name="annonse")`.
- `app/analyse/tjenester.py` -- legg til `steg2_kontekst(bruker, skjema)` og `steg2_startverdier(bruker)`. Bruker `siste_steg`, `meldinger` og `er_testmodus` som finnes. Henter `ki.eksempelpar` her, ikke i viewet (AD-2).
- `app/analyse/forms.py` -- ny. `AnnonseSkjema` med `annonse`, `sprak` og `onskede_nokkelord`.
- `app/ki/eksempelpar.py` -- legg til `finn_eksempelpar(cv_tekst) -> str | None`. Gjenbruk `_cv_fil`, `_les_cv`, `PAR_I_TESTMODUS` og `normaliser`, og husk resultatet med `functools.cache`, som `_par_hasher`. Par D har samme CV som A, så CV-en til D gir «A», aldri «D».
- `app/dokumenter/views.py` -- `cv_tekst` sender til `STEG[1].sti` etter lagringen. `messages.success(CV_TEKST_LAGRET)` beholdes og vises i steg 2. Oppdater docstringen og kommentaren om Epic 3.
- `app/analyse/context_processors.py` -- ny. `fremdrift(request)` gir `{"siste_steg": <kallbar>}` for innloggede (Django kaller kallbare variabler i maler). Registreres i `config/settings.py` ved siden av `kjerne.context_processors.testmodus`. Viewets egen `siste_steg` går foran (brev, eksport og steg 2 setter den fortsatt).
- `app/kjerne/templatetags/sideramme.py` -- `lag_fremdrift` må tåle at `siste_steg` er et tall fra den kallbare. Sjekk at den virker.
- `app/kjerne/fremdrift.py` -- steg 2 får `reverse_lazy("analyse:annonse")` (punktet fra 2.2 i deferred-work).
- `app/kjerne/meldinger.py` -- `ANNONSE_FOR_KORT`, `ANNONSE_FOR_LANG`, `FOR_MANGE_NOKKELORD`, `SPRAK_UGYLDIG`, `PERSONVERN_PAMINNELSE`, `PERSONVERN_LES_MER` og `TESTMODUS_PAMINNELSE`. Tall fra `grenser.py` med mellomrom som tusenskille, som `BREV_FOR_LANGT`.
- `app/templates/analyse/annonse.html` -- ny. Bygget som `dokumenter/cv.html`: `felles/felt.html`, `felles/knapperad.html` («Tilbake» til `/cv/`, «Analyser»).
- `app/static/js/tegnteller.js` -- ny. Lastes med `{% block skript %}`.
- `app/static/css/komponenter.css` -- `.valg` for radioknappene (44 px trykkflate, som `.avkrysning`) og `.tegnteller`.
- `app/analyse/tests/test_views.py` -- `test_med_cv_til_steg_1` og kommentaren om Epic 3 gjelder fortsatt. Tester for steg 1 som venter `/cv/` etter `cv_tekst`, må endres (`dokumenter/tests/`).
- `README.md:124` -- nevn `tegnteller.js` i mappeoversikten. `docs/testplan.md` -- rad for tegntelleren i nettleseren.

## Tasks & Acceptance

**Execution:**
- [x] `app/kjerne/meldinger.py` -- de nye tekstene -- AD-20, UX-DR14, UX-DR33.
- [x] `app/ki/eksempelpar.py` -- `finn_eksempelpar` -- AD-6.
- [x] `app/analyse/forms.py` -- `AnnonseSkjema`. Et eget felt normaliserer linjeskift i `to_python`, før `min_length` og `max_length` sjekkes. `onskede_nokkelord` gir en liste -- FR-3, FR-4, AD-7, AD-15.
- [x] `app/analyse/tjenester.py`, `views.py`, `urls.py` -- steg 2 -- AD-2, AD-22.
- [x] `app/kjerne/fremdrift.py`, `app/dokumenter/views.py` -- stien og «Bruk denne og gå videre». Steg 1 setter ikke lenger `siste_steg` -- AD-22.
- [x] `app/analyse/context_processors.py`, `app/config/settings.py` -- `siste_steg` til malene. Test: steg 1 med CV har lenke til steg 2, uten CV er steg 2 låst, med `Analyse` er steg 3 en lenke -- AD-22, UX-DR7.
- [x] `app/templates/analyse/annonse.html`, `app/static/js/tegnteller.js`, `app/static/css/komponenter.css` -- siden -- UX-DR12–14, UX-DR36.
- [x] `app/analyse/tests/test_steg2.py` -- én test per rad i matrisen, pluss: personvernpåminnelsen i KI-modus (med lenke til Min konto) og i testmodus, `required`/`maxlength`/`minlength` i HTML-en, språk forhåndsvalgt, fremdriftslinjen med steg 2 aktivt, annonsen finnes ikke i økten etter `POST`. `app/ki/tests/` -- `finn_eksempelpar` for A, B og C, D gir «A», endret tekst gir `None`.
- [x] `README.md`, `docs/testplan.md`, `analyse/__init__.py`, sprintstatus, `deferred-work.md`, `epics.md` (merknad under story 3.2 og 3.3 om utfyllingen) og `epic-3-context.md` (`Analyse.sprak` finnes fra 5.3) -- dokumentasjon.

**Acceptance Criteria:**
- Given hele testsamlingen, when `pytest` kjøres fra `app/`, then består alt uten nettverk.
- Given `tests/test_arkitektur.py`, when den kjøres, then importerer verken `analyse.views` eller `dokumenter` noe de ikke får.

## Implementation Notes

- Bygget direkte i økten fra spec-en (ingen underagent), fordi all konteksten allerede var lastet. Haakon godkjente underagenter for gjennomgangen.
- `analyse/forms.py`: `TekstMedLinjeskiftFelt` gjør `\r\n` om til `\n` i `to_python`, så `min_length` og `max_length` teller som nettleseren. Tom annonse gir `ANNONSE_FOR_KORT`. `del_opp_nokkelord` slår også sammen mellomrom inni et nøkkelord («Machine   learning»).
- `analyse/context_processors.py`: `siste_steg` er en `lambda`, som Django kaller når malen bruker den. En test sjekker at Min konto (uten fremdriftslinje) ikke gjør flere spørringer.
- Fieldset-en for språket har `id="id_sprak"`, så lenken i feiloppsummeringen (`#{{ felt.auto_id }}`) har et mål.
- Skjemaet hadde først ikke `novalidate`, som de andre skjemaene. Etter gjennomgang 1 har det `novalidate`, fordi `minlength` og `required` ellers ga nettleserens egne bobler i stedet for feiloppsummeringen og «Annonsen må ha minst 100 tegn.» (B2).
- Et gyldig skjema vises på nytt med teksten som ble sendt, ikke den rensede.
- `ki/tests/conftest.py` tømmer også cachen `_par_cv_tekster`.
- Testene i `dokumenter/tests/test_views.py` og `analyse/tests/test_views.py` som ventet `/cv/` etter «Bruk denne og gå videre», venter nå `/analyse/`. «CV-teksten er lagret.» vises i steg 2.
- Spec-en manglet først seksjonene Implementation Notes, Spec Change Log og Review Triage Log fra malen. De ble lagt til under gjennomgangen.
- `pytest` fra `app/` før gjennomgangen: 1231 består, 1 hoppet over, 2 xfail. `manage.py check` og `makemigrations --check` gir ingen funn.
- Etter gjennomgang 1: `novalidate`, hjelpeteksten «Mellom 100 og 15 000 tegn.» med `aria-describedby`, steget regnes ut én gang i viewet og sendes til `steg2_kontekst(skjema, steg)`, `steg2_startverdier` tåler at CV-en er borte, `\u00a0` som escape i `tegnteller.js`, og sterkere tester (CRLF akkurat på grensen og over, logg og meldinger for AD-10, norsk forhåndsvalgt ved eksempelparet). `pytest` fra `app/`: 1234 består, 1 hoppet over, 2 xfail.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E), Verification Gap (V).

| Funn | Verdikt | Begrunnelse | Rute |
|---|---|---|---|
| B1 KI-logginnlegget mangler | false | KI-loggen skrives etter bygget og legges i samme PR, som CLAUDE.md sier. | avvist |
| B2 `minlength`/`required` uten `novalidate` gir nettleserens bobler i stedet for feiloppsummeringen | medium | Stemmer: en annonse på 50 tegn ble stoppet av nettleseren, så kriteriet om feiloppsummering og «Annonsen må ha minst 100 tegn.» ble ikke oppfylt i nettleseren. `novalidate` lagt til, og attributtene står fortsatt. | patch |
| B3/E2/E3 Utfyllingen fra eksempelparet sjekker ikke testmodus, og manglende eksempelfiler gir 500 | low | Kriteriet setter ingen grense for modus, og i KI-modus er det ufarlig å fylle inn annonsen til en eksempel-CV. Eksempelfilene ligger i repoet og testes. En vakt gir en ny gren uten nytte i vanlig bruk. | avvist |
| B4 `siste_steg` og `Analyse` spørres flere ganger per forespørsel | low | Stemmer: viewet og `steg2_kontekst` regnet ut steget hver for seg, og `har_analyse` spurte på nytt. Nå regnes steget ut én gang og sendes videre, og `har_analyse` er `steg >= 3`. | patch |
| B5/E4 `onskede_nokkelord` har ingen grense for lengde | low | Stemmer, men AD-15 har bare grensen på 20 ord. En ny grense hører hjemme i arkitekturen, og forespørselen er uansett begrenset av `DATA_UPLOAD_MAX_MEMORY_SIZE`. | defer |
| B6 Et gyldig `POST` gir 200 i stedet for Post/Redirect/Get | false | Kriteriet sier at et gyldig skjema blir stående i steg 2 i denne storyen, og Post/Redirect/Get til steg 3 står i kriteriene for 3.3. | avvist |
| B7 Kravet til lengden på annonsen står bare i feilmeldingen | medium | Stemmer, og M-12 i `review-tilgjengelighet.md` krever kravet i hjelpeteksten. Hjelpeteksten er lagt til, og Django kobler den til feltet med `aria-describedby`. | patch |
| B8 AD-10-testen sjekker `Location` på et svar med status 200 og ikke logg eller meldinger | low | Stemmer. Testen sjekker nå økten, meldingene og loggen (`caplog`), for et gyldig og et ugyldig skjema. | patch |
| B9 CRLF-testen ga 14 999 tegn, og 15 001 med CRLF var ikke testet | low | Stemmer. Testen treffer nå akkurat 15 000, og ett tegn til gir `ANNONSE_FOR_LANG`. | patch |
| B10/E5 Telleren teller UTF-16 og mellomrom først og sist, og tjeneren kodepunkter etter `strip()` | low | Valgt med vilje (Design Notes): telleren teller som `maxlength` i nettleseren. Tjeneren er aldri strengere enn telleren. | avvist |
| B11 Bokstavelig hardt mellomrom i `tegnteller.js` | low | Stemmer (to forekomster). Byttet til `\u00a0`, som i `skjema.js`. | patch |
| B12 Radioknappene: mellomrommet kan ikke trykkes, `.valg` er ikke definert, og mockupen har knappene side om side | low | Etiketten er minst 44 px høy og kan trykkes, samme mønster som `.avkrysning` (godkjent i 1.1). `.valg` er bare en krok. Rekkefølgen er en designdetalj som ikke bryter UX-DR13. | avvist |
| B13 Sprintstatusen sier `in-progress`, mens spec-en sier `in-review` | false | Steg 5 i bmad-build setter storyen til `review` før commit. | avvist |
| B14 Testen av eksempelparet sjekker ikke at norsk er valgt | low | Stemmer. Lagt til i testen. | patch |
| E1 CV-en slettes i en annen fane mellom sjekken og `CV.objects.get` | low | Stemmer i teorien, og gir 500. Rettet direkte: `filter().first()` og ingen startverdier uten CV, med test. | patch |
| V1 Tegntelleren i `tegnteller.js` testes ikke automatisk | low | Stemmer. Det finnes ingen testløper for JavaScript, og telleren sjekkes med raden «Tegnteller» i `docs/testplan.md`, som ikke er kjørt. | defer |

Gjennomgang 2 (2026-12-09): Henrik i PR #144, med `bmad-review`. Claude sjekket funnene mot koden og sorterte dem, og Haakon godkjente forslaget.

| Funn | Alvor | Vurdering | Avgjørelse |
|---|---|---|---|
| H1 `maxlength` kutter en lang annonse uten melding, også med `novalidate` | medium | Stemmer. `maxlength` fjernes i `AnnonseSkjema.__init__`, og tjeneren gir «Annonsen kan ha maks 15 000 tegn.». Raden «Tegnteller» i testplanen er endret. | patch |
| H2 Eksempel C får norsk, selv om annonsen er på engelsk | – | Beholdes, og avviker ikke fra spec-en. Issue #28 bruker C som eksempel, men krever ikke engelsk. Fasiten for C har krav for begge språkene, og C har lagrede svar på begge. Å fylle inn språket fra paret ville gitt et spesialtilfelle. Ny rad «Eksempel C» i testplanen. Haakon valgte dette. | reject |
| H3 Ingen test av varselet når det finnes et brev, eller av lenkene til steg 3 og 4 | low | Stemmer. Testene er lagt til. | patch |
| H4 Semikolon skiller ikke nøkkelord, og «-» godtas | low | Stemmer. Skiller også på semikolon, og et nøkkelord må ha en bokstav eller et tall. | patch |
| H5 `\x00` gir Djangos engelske melding | low | Stemmer. `UGYLDIG_TEGN` i `meldinger.py` brukes for begge feltene (AD-20). | patch |
| H6 «Les mer om personvern» åpnes i samme fane, så annonsen går tapt | low | Stemmer, men en ny fane har ulemper for tilgjengeligheten. Gruppa avgjør. | defer |
| H7 Vanlig mellomrom i «15 000» | low | Stemmer. Hardt mellomrom i hjelpeteksten og meldingene, som i telleren. | patch |
| H8 En feil i `fasit.json` gir 500 i steg 2 | low | Fasiten er data i repoet som testene validerer (`ki/tests`), så en feil der stopper testene før den når appen. | reject |
| H9 Spec-en har `done`, mens sprintstatusen har `review` | – | Det er slik BMAD gjør det: spec-en er ferdig, og storyen står som `review` til PR-en er flettet. | reject |
| H10 Uklar docstring i `dokumenter/tests/test_views.py` | low | Stemmer. Omskrevet. | patch |

## Design Notes

Valg Claude tok, som Haakon kan endre ved godkjenningen:
- Overskrift, ingress, etiketter og hjelpetekst er fra mockupen for steg 2: «Hvilken stilling søker du?», «Stillingsannonse», «Språk i svaret fra KI» og «Ønskede nøkkelord (valgfritt)» med «Skill med komma. Maks 20.».
- `FOR_MANGE_NOKKELORD` = «Du kan ha maks 20 ønskede nøkkelord.», fordi UX-dokumentene ikke har noen ordlyd.
- Tegntelleren er et `<p>` med `hidden` som skriptet viser, uten `aria-live`, så skjermlesere ikke leser opp hvert tastetrykk. Den teller `value.length`, som nettleseren gjør for `maxlength`.
- Nøkkelordene beholder skrivemåten fra første forekomst. Duplikater sammenlignes med `casefold()`.

## Verification

**Commands:**
- `cd app && .venv/Scripts/pytest` -- expected: hele samlingen består uten nettverk.
- `cd app && .venv/Scripts/python manage.py makemigrations --check --dry-run` -- expected: ingen endringer.

**Manual checks (if no CLI):**
- Steg 2 i nettleseren: telleren oppdateres, skjemaet virker med JavaScript slått av, og radioknappene er 44 px høye (føres i `docs/testplan.md`).
