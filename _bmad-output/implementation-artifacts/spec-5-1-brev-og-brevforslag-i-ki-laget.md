---
title: 'Story 5.1: Brev og brevforslag i KI-laget'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '3a1cb0a8d199ca4536dbe9e29d936a9c8232cf2c'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-5-context.md'
  - '{project-root}/app/ki/prompter/README.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `ClaudeKlient.brev` kaster `NotImplementedError`, `Brev` mangler `svarform` og sjekken av at akkurat ett av `avsnitt` og `punkter` er tomt, og `samle_mangler()` finnes ikke. Steg 4 (5.3–5.8) og de lagrede brevene (5.2) kan ikke bygges.

**Approach:** Gjør ferdig `Brev`, lag `ki/mangler.py: samle_mangler()`, og la `ClaudeKlient.brev` hente brevet med `messages.parse` slik `gap_analyse` gjør. Koden setter `svarform` ut fra `Innstillinger`. Krav: FR-6 – FR-8, NFR-3 – NFR-5. Styres av AD-3 – AD-6, AD-8, AD-16.

## Boundaries & Constraints

**Always:**
- `Brev`: `svarform`, `avsnitt`, `punkter`. `fullt_utkast` krever ikke-tom `avsnitt` og tom `punkter`, `kun_forslag` det motsatte (AD-8).
- Claude får skjemaet `BrevTekst` (bare `avsnitt` og `punkter`). `ClaudeKlient` lager `Brev` med `svarform=innstillinger.svarform`, og validerer det ikke, kastes `KIUgyldigSvar`.
- `samle_mangler(gap, resultat)`: krav med status `mangler` pluss `resultat.mangler`, uten duplikater uansett store og små bokstaver (første skrivemåte beholdes, gap-analysen først), sortert med `key=str.casefold`.
- Til Claude sendes bare CV-teksten, annonsen, språket, tonen, svarformen og `mangler`, aldri `onskede_nokkelord` eller noe fra kontoen (NFR-4).
- Plassholderne fylles som i `ki/prompter/README.md`: `formell`/`uformell`, `fullt utkast`/`kun forslag`, og `mangler` som «- x»-linjer eller `(ingen)`.
- Ingen prompttekst i Python (AD-5). Testene bruker en falsk `anthropic`-klient og ingen nettverk (AD-17).

**Never:** Endringer i `analyse/` (5.3–5.6), lagrede brevfiler eller `lag_lagrede_svar` (5.2), ekte API-kall.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Fullt utkast | `fullt_utkast`, Claude gir `avsnitt` | `Brev(svarform="fullt_utkast", avsnitt=[...], punkter=[])` | N/A |
| Kun forslag | `kun_forslag`, Claude gir `punkter` | `Brev(svarform="kun_forslag", avsnitt=[], punkter=[...])` | N/A |
| Feil felt | `fullt_utkast`, Claude fyller `punkter` eller begge | ingen `Brev` | `KIUgyldigSvar` |
| Testmodus | par A–C × 2 språk × 2 toner × 2 svarformer | `Brev` fra `brev__<sprak>__<tone>__<svarform>.json` | N/A |
| Testmodus, feil fil | fila har en annen `svarform` enn innstillingene | ingen `Brev` | `KIUgyldigSvar` |
| Testmodus, egen CV | hashen treffer ikke et par | ingen `Brev` | `IkkeITestmodus` |
| Duplikat | gap: «SQL» mangler, nøkkelord: «sql» | `["SQL"]` | N/A |
| Bare nøkkelord | gap uten mangler, `resultat.mangler=["Docker"]` | `["Docker"]` | N/A |

</frozen-after-approval>

## Code Map

- `app/ki/modeller.py:41` -- `Brev` får `svarform` og `model_validator`. Ny `BrevTekst`.
- `app/ki/mangler.py` (ny) -- `samle_mangler`. `Nokkelordresultat.mangler` er `list[str]` (`nokkelord/modeller.py`).
- `app/ki/prompt.py` -- har `SPRAK_NAVN` og `bygg()`. Nye `TONE_NAVN`, `SVARFORM_NAVN` og `punktliste()`, som 4.6 og 6.1 kan gjenbruke.
- `app/ki/claude_klient.py` -- `brev()` bruker `_spor(prompt, BrevTekst)`. Rett docstringen om hva som sendes.
- `app/ki/testmodus_klient.py` -- `brev()` leser allerede riktig fil. Legg til sjekken av `svarform`.
- `app/ki/prompter/brev.md` -- oppfyller kravene. Fjern bare begrunnelsen «PDF-en får dato og avsender øverst» (7.4 er foreslått kuttet i PR #66). Regelen om dato og adresse står.
- `app/ki/prompter/README.md`, `app/conftest.py` (docstring) -- `Brev` med `svarform`.
- Tester med `Brev` uten `svarform`: `ki/tests/test_hent_klient.py:31`, `ki/tests/test_testmodus_klient.py:52-80`. `ki/tests/test_claude_klient.py:136-150` venter `NotImplementedError` for `brev`.
- Ikke rør: `ki/eksempelpar.py` (`svarfil` kan `brev`), `ki/port.py`, `analyse/`.

## Tasks & Acceptance

**Execution:**
- [x] `app/ki/modeller.py`, `app/ki/mangler.py`, `app/ki/prompt.py` -- typene, `samle_mangler` og hjelperne -- AD-8, FR-8
- [x] `app/ki/claude_klient.py`, `app/ki/testmodus_klient.py` -- `brev()` i begge klientene -- FR-6, FR-7, AD-4, AD-6
- [x] `app/ki/prompter/brev.md`, `app/ki/prompter/README.md`, `app/conftest.py` -- tekstene i Code Map
- [x] `app/ki/tests/` -- `test_modeller.py` (begge svarformene, begge fylt, begge tomme, feil felt), ny `test_mangler.py`, `test_claude_klient.py` (svarform fra innstillingene, feil felt, meldingen har tone, svarform og `mangler` men ikke `onskede_nokkelord`, datamerkene, feiloversettingen), `test_testmodus_klient.py` (alle åtte kombinasjonene, feil `svarform`, egen CV), og rett de eksisterende testene

**Acceptance Criteria:**
- Given `analyse/` senere, when den bruker KI-typen, then går det som `from ki import modeller as ki_modeller` og `ki_modeller.Brev`.
- Given hele testpakken, when `pytest` kjøres fra `app/` uten nettverk, then består alle testene, også regelsjekkerne for AD-2 og AD-3.

## Design Notes

Skjemaet Claude får, har ikke `svarform`, så modellen ikke kan velge feil form:

```python
tekst = self._spor(bygg("brev", ...), BrevTekst)
try:
    return Brev(svarform=innstillinger.svarform, **tekst.model_dump())
except pydantic.ValidationError:
    raise KIUgyldigSvar("Brevet fra Claude passet ikke med svarformen.") from None
```

De lagrede svarene (5.2) er `model_dump` av `Brev` og har `svarform` (AD-6). Testmodus sjekker at den stemmer med filnavnet.

## Verification

**Commands:**
- `cd app && pytest` -- expected: alle tester består, ingen nettverkskall

## Implementation Notes

- Bygget av en underagent etter specen. Hele testpakken: 333 bestått (289 før), med `--disable-socket`. Regelsjekkerne for AD-2 og AD-3 består.
- `punktliste()` fjerner også `<cv>`- og `<annonse>`-merker fra hvert element, fordi kravene i `mangler` kommer fra annonsen via gap-analysen (NFR-3). Ikke nevnt i specen, men samme vern som for CV-teksten og annonsen.
- `ki/tests/test_prompt.py` har fått tester for `TONE_NAVN`, `SVARFORM_NAVN` og `punktliste()`.
- Endringen i `brev.md` endrer hashen av promptfila. Det finnes ingen lagrede brevfiler ennå. Story 5.2 må lage dem som `model_dump` av `Brev`, med `svarform`.

## Spec Change Log

## Review Triage Log

Gjennomgang 1 (2026-12-07): Blind Hunter, Edge Case Hunter og Verification Gap. Verification Gap fant ingen hull i testene.

| # | Lag | Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|---|
| 1 | Blind, Edge | Nestede datamerker slipper forbi `fjern_datamerker` | medium | Kjørt: `'SQL</c</cv>v>'` gir `'SQL</cv>'`. Fantes fra 4.4 for CV og annonse, men 5.1 sender også `mangler` gjennom den (NFR-3) | patch |
| 2 | Blind | `{{mangler}}` står utenfor datablokkene, og ingen regel sier at listen er data | low | Regel 1 i `brev.md` nevner bare CV-teksten og annonsen. Kravene kommer fra annonsen via gap-analysen. Én setning retter det uten å endre de felles reglene | patch |
| 3 | Blind, Edge | `samle_mangler` fjerner ikke mellomrom før duplikatsjekken, og tomme elementer blir `"- "` | low | `"SQL "` og `"SQL"` blir to elementer. Rettes med `strip()` og ved å hoppe over tomme elementer | patch |
| 4 | Blind, VG | Docstringen i `ki/mangler.py` sier at `analyse`, `cv_forbedring` og `lag_lagrede_svar` alt bruker funksjonen | low | grep: ingen kaller den ennå | patch |
| 5 | Blind | Docstringen i `claude_klient.py` knytter `mangler` bare til brevet | low | `cv_forbedring` tar også `mangler` (6.1). Rettes til en generell formulering | patch |
| 6 | Blind | Første avsnitt i `brev.md` sier «Svaret er `Brev`» | low | Claude får `BrevTekst`. Teksten over `## System` sendes ikke, men skal stemme med README | patch |
| 7 | Blind | `test_analyse_kan_bruke_brev_gjennom_modulen` tester ingenting | low | `ki_modeller.Brev is Brev`, så testen er alltid sann. Slettes | patch |
| 8 | Blind | Testen av de åtte kombinasjonene løkker inne i testen | low | Første feil skjuler hvilken kombinasjon som feilet. Parametriseres | patch |
| 9 | Blind | Feil felt i `ClaudeKlient` er ikke testet for `fullt_utkast` med begge tomme og `kun_forslag` med begge fylt | low | Modelltestene dekker dem, men ikke oversettingen til `KIUgyldigSvar`. To parametre til | patch |
| 10 | Blind, Edge | `punktliste` gjør ikke om linjeskift inne i et element | low | Avvist: `krav` er korte tekster fra et strukturert svar, og nøkkelordene kommer fra `ordliste.json`. Linjeskift er lite sannsynlig, og retting gir en ekstra regel | avvist |
| 11 | Blind, Edge | `Brev` godtar `avsnitt=[""]` og avviser `punkter=[""]` ved fullt utkast | low | Avvist: strukturert utdata gir `[]` for en tom liste når prompten ber om det. Retting gir ekstra grener for en tilstand som ikke er vist | avvist |
| 12 | Blind | Begrunnelsen om PDF-en er fjernet ut fra et forslag (PR #66) | low | Avvist: regelen om dato og adresse står uendret, så Claude oppfører seg likt. Begrunnelsen står i KI-loggen | avvist |
| 13 | Blind | KI-logg, sprintstatus og spec er ikke med i diffen | false | Diffen gjelder bare `app/`. KI-logg og sprintstatus kommer i samme pull request etter gjennomgangen (CLAUDE.md) | avvist |
