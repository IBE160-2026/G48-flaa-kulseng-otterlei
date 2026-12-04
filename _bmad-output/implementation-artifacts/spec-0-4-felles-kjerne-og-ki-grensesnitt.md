---
title: 'Story 0.4: Felles kjerne og KI-grensesnitt'
type: 'feature'
created: '2026-12-04'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
baseline_commit: 'a1d4dc97e3725ce29efe7f672aa60dbd0ad6fb16'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-0-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Epic 1–7 bygges samtidig av tre personer fra 4. desember, men kryptering, feiltyper, meldinger, grenser, valg, låsen, `normaliser`, KI-grensesnittet og modellskjelettene finnes ikke. Uten dem lager hver story sin egen variant, og migreringene i `dokumenter` og `analyse` kolliderer (AD-21).

**Approach:** Lag resten av `kjerne/` og KI-grensesnittet (`ki/port.py`, `ki/modeller.py`, `nokkelord/modeller.py`, `ki.hent_klient()` og fiksturen `falsk_ki`). Lag appene `dokumenter` og `analyse` med tomme skjeletter av `CV`, `Analyse`, `Brev` og `CVForbedring` og første migrering. Sjekk ved oppstart at `KRYPTERINGSNOKKEL` er en gyldig Fernet-nøkkel (issue #56). Krav: FR-15, NFR-2, NFR-3, NFR-8, NFR-10. Styres av AD-2, AD-3, AD-6 – AD-9, AD-12, AD-15 – AD-17, AD-20, AD-21.

## Boundaries & Constraints

**Always:**
- All kryptering går gjennom `kjerne/kryptering.py` med Fernet og `settings.KRYPTERINGSNOKKEL` (AD-9).
- Alle norske feiltekster står bare i `kjerne/meldinger.py` (AD-20). Navn i koden uten æ, ø og å, tekst brukeren ser, med (AD-16).
- `ki.hent_klient()` er eneste vei til en klient, og `falsk_ki` er eneste lovlige måte å bytte den på (AD-3, AD-17).
- `nokkelord/` er en ren Python-pakke uten Django. `ki/` har ingen modeller. Inn og ut av `ki` og `nokkelord` går bare tekst og pydantic-modeller (AD-2).
- Docstringen i hver ny modul og testfil nevner FR-ene eller AD-ene den realiserer (NFR-10).

**Never:**
- Ingen `AVSENDER_MAKS` i `grenser.py`: brevoppsettet i story 7.4 er kuttet (issue #59, PR #66).
- Ingen felt på modellene utover `OneToOne`-koblingen. Hver story legger til sine felt med egen migrering (story 2.1, 3.1, 4.x, 5.x, 6.x).
- Ingen `TestmodusKlient` eller `ClaudeKlient` (story 4.1 og 4.4), ingen funksjoner i `nokkelord/` (Epic 3), ingen `svarform` eller validering i `ki.modeller.Brev` (story 5.1).
- Ingen knapp for å slette dokumentene på siden for dekrypteringsfeil (story 2.5).
- Ingen endring av `kontoer`-migreringen, som er flettet.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Kryptert lagring | Tekst, JSON eller bytes i et kryptert felt | Lagres som Fernet-token, leses tilbake likt. `None` forblir `None` | N/A |
| Klartekst i fila | Lagret verdi med en kjent tekst | Teksten finnes ikke i en kopi av SQLite-databasen | N/A |
| Feil nøkkel | Verdi lagret med én nøkkel, lest med en annen | `kjerne.feil.Dekrypteringsfeil` | Mellomvaren sender til siden for dekrypteringsfeil |
| Ugyldig nøkkel ved oppstart | `KRYPTERINGSNOKKEL` avkortet eller tull | Appen stopper med `ImproperlyConfigured` og hjelpen om `python lag_env.py` | Som når nøkkelen mangler |
| Låsen er ledig | `ki_las(1)` | Koden i blokken kjører, låsen slippes etterpå, også ved unntak | N/A |
| Låsen er opptatt | `ki_las(1)` inne i `ki_las(1)` | `BrukerFeil` med «Du har allerede en forespørsel som jobber. Vent til den er ferdig.» | Andre brukere påvirkes ikke |
| `normaliser` | `"  a \r\nb\r\r\n\n\nc  "` og NFD-tekst | `"a\nb\n\nc"`, og NFD blir NFC. `\r\n` gir det samme som `\n` | N/A |
| Klient i testene | `falsk_ki(svar={"brev": ...})` | `ki.hent_klient()` gir den falske klienten, som gir svaret og husker kallene | `falsk_ki(feil=KITidsavbrudd())` kaster feilen |
| Klient uten overstyring | Ingen `falsk_ki` | `ki.hent_klient()` kaster `NotImplementedError` med henvisning til story 4.1 | N/A |

**Beslutninger (Haakon, 2026-12-04):**
- **Siden for dekrypteringsfeil** ligger på `/dokumenter-kan-ikke-leses/` (`kjerne:dokumenter_uleselige`). `h1` er «Dokumentene dine kan ikke leses», og teksten forklarer årsaken: «Dokumentene dine er lagret kryptert, og nøkkelen i `app/.env` passer ikke til dem lenger. Det skjer hvis `.env` er byttet ut eller laget på nytt.» og «Har du den gamle `.env`, kan du legge den tilbake. Ellers må dokumentene slettes og CV-en lastes opp på nytt.» Ingen planleggingsdokumenter ga sti eller tekst, så dette er Claudes forslag, valgt av Haakon.
- Spec-en beholdes hel selv om den er over 1 600 tokens, fordi 0.4 er godkjent som én story, delene henger sammen, og fristen for Epic 0 er 4. desember.

</frozen-after-approval>

## Code Map

- `app/config/settings.py` -- `_pakrevd("KRYPTERINGSNOKKEL")` finnes. Legg til en sjekk med `Fernet(...)` etter den. Opplasting (AD-9): `FILE_UPLOAD_HANDLERS` har bare `MemoryFileUploadHandler`, så ingen fil skrives til disk, og `FILE_UPLOAD_MAX_MEMORY_SIZE` er `CV_FIL_MAKS_BYTE` pluss 1 MB margin, fordi Django sammenligner grensen med hele forespørselen og ikke bare fila (endret etter gjennomgang 1). `INSTALLED_APPS` får `dokumenter`, `analyse` og `ki`, og `MIDDLEWARE` får mellomvaren for dekrypteringsfeil sist.
- `app/config/settings_test.py` -- setter allerede en ny Fernet-nøkkel. Ikke endre.
- `app/tests/underprosess.py` -- `STANDARD_MILJO["KRYPTERINGSNOKKEL"]` er en gyldig nøkkel (32 byte). Ikke endre.
- `app/tests/test_innstillinger.py::test_appen_starter_ikke_uten_nokkel` -- mønster for testen av en ugyldig nøkkel (underprosess med `manage.py check`).
- `app/tests/test_arkitektur.py` -- regelsjekker på kildeteksten. Utvides med AD-2 og AD-3.
- `app/kjerne/` -- har `testmodus.py`, `database.py`, `fremdrift.py`, `context_processors.py`, `urls.py` (`app_name = "kjerne"`), `views.py` og `templatetags/`. Gjenbruk `er_testmodus()`. Oppdater docstringen i `__init__.py`.
- `app/kontoer/models.py` -- `Bruker`. `CV` peker på `settings.AUTH_USER_MODEL`.
- `app/templates/base.html` -- siden for dekrypteringsfeil arver fra den.
- `app/ki/prompter/` og `app/ki/prompter/README.md` -- promptfilene finnes. Tabellen i README-en gir feltnavnene i `ki/modeller.py`. `app/nokkelord/ordliste.json` gir formatet til `Nokkelord`.
- `_bmad-output/implementation-artifacts/deferred-work.md` -- punktet om #56 løses her. Punktet om å flytte maltekstene til `meldinger.py` blir stående.
- `README.md` -- mappestrukturen under `app/`.

## Tasks & Acceptance

**Execution:**
- [x] `app/kjerne/feil.py` -- `BrukerFeil(melding)` med `.melding`, og `Dekrypteringsfeil` -- AD-9, AD-20
- [x] `app/kjerne/meldinger.py` -- KI-varselet, de fire KI-feilmeldingene, meldingen for FR-11, låsmeldingen, teksten om egne nøkkelord i testmodus og tekstene på siden for dekrypteringsfeil (se Design Notes) -- AD-20, UX-DR31
- [x] `app/kjerne/grenser.py` -- `ANNONSE_MIN` 100, `ANNONSE_MAKS` 15 000, `CV_FIL_MAKS_BYTE` 5 MB, `CV_TEKST_MAKS` 30 000, `ONSKEDE_NOKKELORD_MAKS` 20, `BREV_MAKS` 30 000 -- AD-15
- [x] `app/kjerne/valg.py` -- `Sprak`, `Tone` og `Svarform` (`TextChoices`) med verdiene `nb`/`en`, `formell`/`uformell`, `fullt_utkast`/`kun_forslag` og etikettene «Norsk»/«Engelsk», «Formell»/«Uformell», «Fullt utkast»/«Kun forslag» -- AD-16
- [x] `app/kjerne/tekst.py` -- `normaliser(tekst)` etter AD-6, i rekkefølgen NFC, linjeskift, mellomrom på linjeslutt, tre eller flere linjeskift til to, `strip()` -- AD-6
- [x] `app/kjerne/las.py` -- `ki_las(bruker_id)` som kontekstbehandler: én lås i minnet per bruker, prøver uten å vente, kaster `BrukerFeil(meldinger.KI_OPPTATT)` når den er opptatt, og slipper i `finally` -- AD-12
- [x] `app/kjerne/kryptering.py` + `app/kjerne/felt.py` -- `krypter`/`dekrypter` med Fernet, og `KryptertTekstFelt`, `KryptertJSONFelt` (bare gyldig JSON) og `KryptertBinaerFelt`. Ugyldig token gir `Dekrypteringsfeil` -- FR-15, AD-9
- [x] `app/kjerne/mellomvare.py` + `kjerne/urls.py` + `kjerne/views.py` + `templates/kjerne/dokumenter_uleselige.html` -- mellomvaren fanger `Dekrypteringsfeil` i `process_exception` og sender til siden, som er en GET-side uten database -- AD-9
- [x] `app/config/settings.py` -- Fernet-sjekken med samme hjelpetekst som `_pakrevd`, `FILE_UPLOAD_MAX_MEMORY_SIZE`, appene og mellomvaren -- issue #56, AD-9
- [x] `app/nokkelord/__init__.py` + `nokkelord/modeller.py` -- `Nokkelord` (`grunnform`, `synonymer`, `skiller_store_og_sma = False`) og `Nokkelordresultat` (`funnet`, `mangler`, `andel` fra 0 til 1) -- AD-7
- [x] `app/ki/` (`__init__.py`, `apps.py`, `port.py`, `modeller.py`) -- `Innstillinger`, `Krav`, `GapAnalyse`, `Brev` (`avsnitt`, `punkter`), `CVForslag`, `CVForbedringer`, `Omformulering`, `Forklaring`. `KIKlient` som `Protocol` med de fire operasjonene. `KIFeil` og de seks underklassene. `hent_klient()` og `_overstyring` -- AD-3
- [x] `app/conftest.py` -- `falsk_ki`: en fabrikk `falsk_ki(svar=None, feil=None)` som lager `FalskKlient`, setter overstyringen og fjerner den etter testen. Klienten lagrer kallene i `kall` -- AD-17
- [x] `app/dokumenter/` + `app/analyse/` -- appene med `CV(bruker)`, `Analyse(cv)`, `Brev(analyse)` og `CVForbedring(analyse)`, `OneToOne` med `CASCADE`, og `0001_initial` i hver -- AD-8, AD-21
- [x] Tester i `kjerne/tests/`, `ki/tests/`, `nokkelord/tests/` (uten database), `dokumenter/tests/`, `analyse/tests/` og `tests/` -- matrisen, at `Sprak`/`Tone`/`Svarform` har de samme verdiene som `Innstillinger`, kjeden med `CASCADE` (slett `CV` gir ingen `Analyse`, `Brev` eller `CVForbedring`), en ugyldig nøkkel ved oppstart, og regelsjekkene: `nokkelord/` importerer ikke Django, og ingen skriver `from ki import hent_klient` -- NFR-2
- [x] `README.md` + `deferred-work.md` + `kjerne/__init__.py` -- mappestrukturen, punktet om #56 merket som løst i 0.4, og docstringen -- NFR-1

**Acceptance Criteria:**
- Given `pytest` fra `app/`, when testene kjøres, then er alle grønne, også testene fra 0.1 og 0.3
- Given en ny klone etter README, when `python manage.py migrate` og `python manage.py makemigrations --check` kjøres, then lages tabellene for alle fire modellene, og det finnes ingen endringer som mangler migrering
- Given en side som kaster `Dekrypteringsfeil`, when den åpnes i nettleseren, then kommer brukeren til siden for dekrypteringsfeil med banneret i testmodus

## Implementation Notes

- **`related_name` på koblingene:** `bruker.cv`, `cv.analyse`, `analyse.brev` og `analyse.cv_forbedring`. Djangos standard ville gitt `analyse.cvforbedring`, så navnet er satt eksplisitt etter AD-16. Det står i migreringene, så det er lurt å bekrefte før de flettes. Claudes valg.
- **`KIFeil` og underklassene** ligger i `ki/port.py` sammen med `KIKlient`, fordi spec-en lister dem under den fila.
- **Tokenet lagres som tekst:** alle tre felttypene lagrer Fernet-tokenet i en tekstkolonne (`TextField`). `KryptertBinaerFelt` er `editable=False` som Djangos `BinaryField`.
- **`KryptertJSONFelt`** sjekker at verdien er lik etter en tur gjennom JSON. Tupler, tall som nøkler, NaN og andre objekter avvises med `TypeError` eller `ValueError`.
- **`falsk_ki`** setter `ki._overstyring` med `monkeypatch`, så den fjernes etter testen. Mangler svaret for en operasjon, kaster klienten `AssertionError` med navnet på operasjonen.
- **Regelsjekkene** i `tests/test_arkitektur.py` leser importene med `ast`, så tekst i docstringer ikke gir treff. I tillegg til de to i spec-en sjekkes at `ki/` ikke har `models.py`, at ingen `views.py` importerer `ki`, `nokkelord`, `anthropic` eller `cryptography` (AD-2), og at bare `ki/__init__.py` og `conftest.py` nevner `_overstyring` (AD-17).
- **`makemigrations --check`** kjøres også som test (`tests/test_migreringer.py`).
- Tekstene på siden for dekrypteringsfeil står uten kodeformat (`app/.env` vises som vanlig tekst), fordi `meldinger.py` har ren tekst og malene ikke bruker `|safe`.

## Spec Change Log

- **Gjennomgang 1 (2026-12-04), bad_spec. Bare opplastingsinnstillingene ble laget på nytt. Resten av koden ble ikke rullet tilbake.**
  - **Funn:** B1, E1 og E2. Django slår på `MemoryFileUploadHandler` bare når hele forespørselen er innenfor `FILE_UPLOAD_MAX_MEMORY_SIZE` (sjekket i kildekoden til Django 6.1.3). Med grensen på nøyaktig 5 MB ville en CV på nesten 5 MB, og alt over 5 MB før skjemaet avviser det, blitt skrevet ukryptert til en midlertidig fil av `TemporaryFileUploadHandler`.
  - **Endret:** Code Map for `settings.py`. Bare minnehåndteringen er med, og grensen er `CV_FIL_MAKS_BYTE` pluss 1 MB margin.
  - **Unngår:** at en CV skrives ukryptert til disk, i strid med AD-9.
  - **KEEP:** All annen kode og alle tester fra første implementering beholdes uendret, fordi ingen andre funn går tilbake til spec-en. Å rulle tilbake rundt 1 900 linjer for å endre to innstillinger ville gitt samme kode på nytt. Dette avviker fra bmad-build, som ellers ruller tilbake all kode ved bad_spec.

## Review Triage Log

Gjennomgang 1 (2026-12-04), tre lag: Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V).

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| B1, E1, E2, V-annet: En CV på nesten 5 MB skrives ukryptert til en midlertidig fil | medium | `handle_raw_input` sammenligner hele `content_length` med grensen (sjekket i Django 6.1.3). Testen sammenlignet bare tallene | bad_spec → Code Map rettet, innstillingene laget på nytt |
| V1, B5: Ingen test sjekker at `FalskKlient` har de samme signaturene som `KIKlient` | medium | `runtime_checkable` sjekker bare at metodene finnes. Et feil parameternavn i den falske klienten ville ikke blitt oppdaget | patch |
| B2, E13: Ingen melding for `KIUgyldigNokkel` | low | Teksten står ordrett i epics.md (linje 981), men ikke i `meldinger.py`, som skal ha KI-feilmeldingene | patch |
| B4: `KI_VARSEL` står både i malen og i `meldinger.py`, og kommentaren i malen sier at teksten flyttes i 0.4 | low | Kommentaren er feil nå, og ingen test holder de to like | patch |
| B6: Testen for at overstyringen fjernes, avhenger av rekkefølgen testene kjøres i | low | Kjøres den alene, består den uansett. Kan testes direkte med `monkeypatch.undo()` | patch |
| B7: Testnavnet «ny analyse» kaller `analyse.delete()` | low | Navnet er misvisende. En ekstra test for OneToOne på hvert ledd avvises, fordi IntegrityError allerede testes for `CV` | patch (bare navnet) |
| B12, E10: `from dokumenter import models` i `ki/` fanges ikke av regelsjekken | low | Vanlig skrivemåte i Django. Rettingen er én betingelse | patch |
| E8: Hardt mellomrom (NBSP) på slutten av en linje fjernes ikke av `normaliser` | low | AD-6 sier «mellomrom». Regexen tar bare mellomrom og tab. Rettingen er én regex. U+2028 og U+0085 avvises, fordi de nesten aldri forekommer | patch |
| B3, E6: Mellomvaren kan sende i ring hvis siden selv kaster `Dekrypteringsfeil` | low | Siden og `base.html` leser ikke databasen, så det skjer ikke i dag. Rettingen ville lagt til en gren | avvist |
| B8: Søk på krypterte felt gir tomt svar uten feil | low | Docstringen sier det. Ingen story søker i dokumentinnhold | avvist |
| B9, E4: `dumpdata` og `loaddata` for krypterte felt | low | Gruppa bruker ikke fixtures i JSON | avvist |
| E5: `KryptertJSONFelt` i et `ModelForm` viser Python-repr | low | Ingen story har et skjema for et JSON-felt | avvist |
| B10: Låsene blir liggende i minnet, og det finnes ingen test med to tråder | low | Én lås per bruker er lite. `threading.Lock` virker på tvers av tråder | avvist |
| B11: `Innstillinger` og `Nokkelordresultat` sjekker ikke maks 20 nøkkelord eller at `andel` passer med listene | low | Skjemaet i Epic 3 sjekker antallet, og `match` i Epic 3 regner ut andelen | avvist |
| B12b, E11: Regelsjekken for views ser ikke på en `views/`-mappe | low | Ingen app har en `views/`-mappe | avvist |
| E9: Relative importer i views fanges ikke | low | Koden bruker bare absolutte importer | avvist |
| E12: `from ki import *` eller en lagret referanse til `ki.hent_klient` fanges ikke | low | Uvanlig skrivemåte. Rettingen ville krevd analyse av hele syntakstreet | avvist |
| E3: Dekryptert tekst som ikke er UTF-8 eller JSON, gir 500 | low | Fernet autentiserer tokenet, så det skjer bare hvis en utvikler bytter felttype uten migrering av dataene | avvist |
| E7: `ki_las(None)` gir én felles lås for alle som ikke er logget inn | low | Alle KI-sider krever innlogging (FR-14) | avvist |
| B14: Tidsgrensen på 60 sekunder finnes bare i en docstring | low | Den hører til `ClaudeKlient` i story 4.4 | avvist |
| B13: KI-logg mangler i diffen | false | Den lages sammen med PR-en | avvist |

## Design Notes

- **Meldinger** (ordrett fra EXPERIENCE.md og PRD-en): `KI_VARSEL` «KI kan gjøre feil – les gjennom før du sender.», `KI_FEILET` «Vi fikk ikke svar fra KI-tjenesten. CV-en og valgene dine er tatt vare på, så du kan prøve igjen.» (tidsavbrudd, utilgjengelig, ugyldig svar), `KI_FORBRUKSGRENSE` «KI-tjenesten tar ikke imot flere forespørsler akkurat nå. Prøv igjen senere, eller bruk testmodus.», `KI_OPPTATT` «Du har allerede en forespørsel som jobber. Vent til den er ferdig.», `FORKLARING_FEILET` «Forklaringen kunne ikke lages», `IKKE_I_TESTMODUS` «Testmodus: KI-svar finnes bare for eksempelparene. Legg inn en API-nøkkel for å analysere din egen CV.» og `TESTMODUS_EGNE_NOKKELORD` «KI-forklaringen gjelder ikke dine egne nøkkelord i testmodus.». Tittelen og de to avsnittene på siden for dekrypteringsfeil (se beslutningene) står også der. Senere stories legger til sine egne.
- **Klartekst-testen:** pytest-django bruker en SQLite-database i minnet. Testen kopierer den til en midlertidig fil med `sqlite3`-`backup()` og leser bytene derfra.
- **Testmodell for feltene:** feltene testes på en modell som bare finnes i testen og lages med `connection.schema_editor()`, så det ikke blir en migrering for den.
- **Nøkkelen leses ved hvert kall** fra `settings`, ikke én gang ved import, så testene kan bytte den med `override_settings`.
- **`hent_klient()` uten overstyring:** Ingen tjeneste kaller KI før Epic 4, så `NotImplementedError` er tydeligere enn en KI-feil som ville blitt vist som «Vi fikk ikke svar». Story 4.1 erstatter den.

## Verification

**Commands:**
- `cd app && python -m pytest` -- expected: alle grønne
- `cd app && python manage.py migrate && python manage.py makemigrations --check` -- expected: ingen endringer
- `cd app && python manage.py check` -- expected: ingen feil
