# Epic 3 Context: Annonse og nøkkelordanalyse (steg 2 og 3)

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Brukeren limer inn stillingsannonsen, velger språk og eventuelle ønskede nøkkelord, trykker «Analyser» og ser hvilke nøkkelord fra annonsen som finnes og mangler i CV-en. Alt i Epic 3 virker uten KI, også med egen CV i testmodus. Nøkkelordanalysen er ren, deterministisk Python, så resultatet kan testes mot fasiten og aldri er tilfeldig. Epic 4 legger gap-analysen og KI-forklaringen til på den samme siden. Haakon eier epicet, men Ole har tatt story 3.1 etter avtale (issue #59 og #98).

## Stories

- Story 3.1: Finne og matche nøkkelord i kode
- Story 3.2: Lime inn annonsen og velge språk og nøkkelord (steg 2)
- Story 3.3: Kjøre «Analyser» og se nøkkelordanalysen (steg 3)

## Requirements & Constraints

- Nøkkelordene finnes i kode, aldri av språkmodellen. KI får resultatet bare for å forklare det, aldri for å endre det.
- Samme inndata gir alltid samme utdata. Listene sorteres med `key=str.casefold`.
- Matchen mot CV-en ignorerer store og små bokstaver. `andel` er en `float` fra 0 til 1. En annonse uten nøkkelord gir `andel` 0.0 og tomme lister.
- Appen skal ikke oppmuntre til å fylle CV-en med nøkkelord brukeren ikke har dekning for. Ærlighet går foran høy andel.
- De automatiske testene kjøres med én kommando, uten nettverk og uten API-nøkkel, og dekker nøkkelordmatchen. Enhetstestene for eksempelpar A, B og C skal bestå.
- Annonsen skal ha 100–15 000 tegn etter at mellomrom først og sist er fjernet, og det kan være maks 20 ønskede nøkkelord (grensene står i `kjerne/grenser.py`).
- Alt dokumentinnhold lagres i krypterte felt. Annonsen havner aldri i økten, i URL-en eller i logger.

## Technical Decisions

- **Pakken `nokkelord/`** er en vanlig Python-pakke, ikke en Django-app, og importerer ikke Django. Alt den tar inn og gir fra seg, er strenger eller pydantic-modeller (`Nokkelord` og `Nokkelordresultat` i `nokkelord/modeller.py`, som finnes).
- **To rene funksjoner:** `finn_nokkelord(annonse, onskede: list[str]) -> list[Nokkelord]` og `match(cv_tekst, nokkelord) -> Nokkelordresultat` (`funnet`, `mangler`, `andel`). Listene har grunnformene.
- **Ordlisten** `nokkelord/ordliste.json`: `{"nokkelord": [{"grunnform", "synonymer", "skiller_store_og_sma"?}]}`. Ingen skrivemåte står under to nøkkelord. Bare konkrete ferdigheter, verktøy, sertifikater, språk og grader. «førerkort» er et eget, generelt nøkkelord, og klasse B, BE og C er egne nøkkelord.
- **Reglene for matching:**
  - Hele ord med `(?<!\w)` før og `(?!\w)` etter skrivemåten, ikke `\b`, så C#, C++, .NET og «Bachelor's» virker.
  - Mellomrom i en skrivemåte med flere ord matcher `\s+` (linjeskift fra PDF).
  - **Lengste treff vinner, bare i annonsen:** et treff inni et lengre treff fra et annet nøkkelord droppes («førerkort klasse B» gir bare klasse B, «Vi krever førerkort» gir det generelle).
  - **I CV-en holder det at én skrivemåte finnes:** krever annonsen «førerkort», og CV-en sier «Førerkort klasse B», er førerkort funnet.
  - `skiller_store_og_sma: true` betyr nøyaktige store og små bokstaver, bare for grunnformen og bare i annonsen (React, Excel, Word). Synonymene matches uten hensyn til store og små bokstaver. `match` ignorerer alltid store og små bokstaver.
  - Et ønsket nøkkelord som er likt en grunnform eller et synonym, uansett store og små bokstaver, blir det nøkkelordet fra ordlisten og kommer med bare én gang.
- **Datamodell:** `Analyse` (eies av `analyse/`) får feltene for annonse, ønskede nøkkelord og nøkkelordresultat i story 3.3. `Analyse.sprak` finnes allerede fra story 5.3 (migreringen 0002). Resultatet lagres med `model_dump(mode="json")` og leses med `model_validate()`. Bare `analyse.tjenester` skriver til modellen. En ny analyse sletter den gamle, og med den `Brev` og `CVForbedring` gjennom `CASCADE`.
- **Testing:** `pytest` fra `app/` med `--disable-socket`. Testene for `nokkelord/` bruker ikke databasen. Fasiten leses bare gjennom `ki.eksempelpar.hent_eksempelpar()`, og CV-teksten gjennom `dokumenter.pdf_innlesing.les_cv()`. Listene sammenlignes som mengder, og `andel` med `pytest.approx(..., abs=0.001)`.
- **Navn:** norske navn uten æ, ø og å. Docstringen i hver tjeneste og hver testfil nevner FR-ene den realiserer.

## UX & Interaction Patterns

- Steg 2: stort annonsefelt med etikett og tegnteller, språk som radioknapper i en `fieldset`, og et valgfritt felt for ønskede nøkkelord med komma mellom. Skjemaet bruker `POST`.
- Steg 3: nøkkelordkort med merket «Telt automatisk», en måler med «7 av 10 funnet» og brikker for nøkkelord som finnes og mangler. De som mangler, har stiplet kant, og farge er aldri eneste kjennetegn. Ingen nøkkelord gir en melding med lenke tilbake til steg 2.
- Post/Redirect/Get etter «Analyser», så tilbakeknappen aldri kjører analysen på nytt.

## Cross-Story Dependencies

- 3.3 bygger på 3.1 (`finn_nokkelord` og `match`) og 3.2 (skjemaet). Story 4.2 og 4.3 i Epic 4 og story 6.2 i Epic 6 venter på 3.3.
- Testene mot fasiten i 3.1 trenger `Fasit` og `hent_eksempelpar` fra story 4.5 (PR #84), som ikke er flettet ennå.
- `samle_mangler()` fra story 5.1 bruker `Nokkelordresultat.mangler`. De lagrede brevene i 5.2 ble laget med nøkkelordene fra fasiten, fordi `nokkelord.match` ikke fantes ennå (issue #88).
