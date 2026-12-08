---
title: 'Issue #89: Brevene skal ikke legge til nye fakta om søkeren'
type: 'bugfix'
created: '2026-12-07'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '8b7bfc11f2089a62cc879b0b4df8f0fc0a177dfc'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-2-lagrede-brev-og-evaluering-av-brevene.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** I Oles sjekk for hånd av par A og D (issue #87) sa 5 av 9 brev at Python er språket søkeren har brukt mest. Det gjaldt alle fem fullt utkast. To brev hadde også små nye fakta: «hver dag» og «much of». Ingen av disse står i CV-en. Regel 2 i `brev.md` forbyr oppdiktede tall og datoer, men ikke rangeringer, hyppighet og omfang. Feilen bryter FR-8.

**Approach:** Stram inn regel 2 i `ki/prompter/brev.md`, `cv_forbedring.md` og `nokkelord_forklaring.md` med Oles regel fra sjekken: en oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok. Brevene og rapporten lages på nytt med `lag_lagrede_svar --operasjon brev`. Rapporten og en test gjør det lettere å fange slike feil neste gang. Lukker issue #89.

## Boundaries & Constraints

**Always:**
- Regel 2 sier, med en kort begrunnelse, at brevet ikke legger til noe om søkeren som CV-en ikke sier: hvor ofte, hvor mye, hvor lenge eller hvor godt hen har gjort noe, eller hva hen har brukt mest. Det er lov å oppsummere det som står.
- Endres `brev.md`, lages alle 24 brev og rapporten på nytt i samme branch, så hash-testen består (AD-6).
- Rapporten fra 2026-12-07 (`2026-12-07-2.md`) med Oles svar beholdes uendret som historikk. Den nye rapporten får et nytt filnavn.
- Brevdelen i rapporten viser Oles regel over avkrysningene, og avkrysningen «Ingen slutning …» nevner også nye fakta om søkeren.
- En test over de lagrede brevene feiler hvis et brev har en av formuleringene fra sjekken («brukt mest», «jobbet mest», «used most», «use most», «hver dag», «every day», «much of»).
- Testene kjører uten nettverk, og ingen kall mot API-et skjer før de består.

**Never:**
- Ingen ny gap-analyse for A, B og C. `gap_analyse.md` endres ikke.
- Ingen endring av fasiten.
- Ingen automatisk godkjenning: regelen for påstander og sjekken for hånd er som før.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Ny prompt, gamle brev | `brev.md` endret, brevene ikke laget på nytt | Hash-testen feiler for brevfilene | Feilmeldingen ber om `--operasjon brev` |
| Ny kjøring | `--operasjon brev` | 24 nye brevfiler og en ny rapport. Den gamle rapporten er uendret | N/A |
| Brev med nytt faktum | Et lagret brev har «Python is what I use most» | Testen for formuleringene feiler og navngir fila | N/A |
| Oppsummering | «Erfaringen har lært meg å forklare tekniske ting» | Testen feiler ikke. Det avgjøres for hånd etter Oles regel | N/A |

**Beslutninger (Ole, 2026-12-07):**
- Rettelsen gjøres rett på `feature/story-5-2-lagrede-brev`, så PR #86 får de nye brevene direkte.
- Regel 2 strammes inn i `brev.md`, `cv_forbedring.md` og `nokkelord_forklaring.md`, som har samme ordlyd. De to siste har ingen lagrede svar. `gap_analyse.md` endres ikke.
- Etter kjøringen gjøres en full sjekk for hånd av den nye rapporten for alle par: Ole tar A og D på nytt, Haakon B og Henrik C. Ingen sjekker den gamle rapporten.
- Specen beholdes hel, selv om den er lengre enn bmad-build anbefaler.

</frozen-after-approval>

## Code Map

- `app/ki/prompter/brev.md`, `cv_forbedring.md` og `nokkelord_forklaring.md` -- regel 2 under `## System` (linje 11), med samme ordlyd. Hashen av `brev.md` står i `meta.prompt_hash` i hver brevfil. De to andre har ingen lagrede svar, så hash-testen berører dem ikke.
- `app/ki/evaluering.py` -- `_brevblokk` (teksten for «Ingen slutning …», linje ~328) og `brev_del` (innledningen over tabellen). Oles regel blir én konstant som begge bruker.
- `app/ki/tests/test_evaluering_brev.py` -- testene sjekker starten av teksten «Ingen slutning». Juster dem bare hvis teksten endres.
- `app/ki/tests/test_lagrede_svar.py` -- `BREVFILER` og `les()`. Testen for formuleringene legges her.
- `app/ki/tests/test_prompt.py` -- en test som sjekker at regel 2 i de tre promptene nevner nye fakta om søkeren, som `test_systemprompten_sier_at_cv_og_annonse_er_data`.
- `app/ki/management/commands/lag_lagrede_svar.py` -- uendret. `_rapportfil` gir et nytt filnavn når rapporten for samme dato finnes.
- Ikke rør: `gap_analyse.md`, fasitene og `docs/evaluering/2026-12-07*.md`.

## Tasks & Acceptance

**Execution:**
- [x] `app/ki/prompter/brev.md`, `cv_forbedring.md` og `nokkelord_forklaring.md` -- stram inn regel 2 med samme ordlyd.
- [x] `app/ki/evaluering.py` og testene -- Oles regel i brevdelen, testen for formuleringene og testen for prompten.
- [x] Den ekte kjøringen: `lag_lagrede_svar --operasjon brev`. Filene og den nye rapporten sjekkes inn, og rapporten får en merknad om hvorfor brevene er laget på nytt.
- [x] `docs/testplan.md`, PR #86 og issue #87 -- ny kjøring, og at bare den nye rapporten sjekkes for hånd, av alle par.

**Acceptance Criteria:**
- Gitt den nye `brev.md`, når testene kjøres, så stemmer hashen for alle 24 brevfilene, og testen for formuleringene består.
- Gitt den nye kjøringen, så viser rapporten 0 floskler og 0 mulige påstander om SQL i D-brevet, og ingen av de 25 brevene har formuleringene fra sjekken.
- Gitt den gamle rapporten `2026-12-07-2.md`, så er den uendret.

## Review Triage Log

Gjennomgang 1 (2026-12-07): Gjennomgangsagentene kunne ikke kjøres, fordi kontoen fortsatt var over 5-timersgrensen (nullstilles 19:40). Claude gikk derfor gjennom endringen selv, som i story 5.2, med de samme tre perspektivene: hva som er feil eller mangler (B), kanttilfeller (E) og hva testene ikke dekker (V). Endringen som ble lest, er diffen fra `baseline_commit` uten brevfilene og rapportene.

| Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|
| E1: testen for formuleringene søker etter deler av ord, så «use most» treffer «because most» | low | `f in tekst` uten grenser for hele ord | patch: `nye_fakta_i` søker etter hele ord, med test |
| V1: raden «Brev med nytt faktum» i tabellen var bare vist ved at testen feilet på de gamle brevene, ikke med en test som blir værende | low | Testen kjører bare mot de lagrede brevene | patch: `test_nye_fakta_i_finner_hele_ord_uansett_store_og_sma_bokstaver` |
| B1: én variant står igjen i de nye brevene («worked with most in my studies»), og testen fanger den ikke | medium | Lista inneholder bare formuleringene fra sjekken. Det står i Design Notes at testen ikke fanger nye varianter | avvist: Ole valgte å beholde brevene og vurdere setningen for hånd. Det står i merknaden i rapporten |
| B2: begrunnelsen om intervjuet passer dårlig i `nokkelord_forklaring.md` | low | Forklaringen handler om nøkkelordanalysen, ikke om et brev | avvist: Ole valgte samme ordlyd i de tre promptene, og regelen gjelder fortsatt |

## Design Notes

Prompten forklarer hvorfor: arbeidsgiveren kan spørre om alt i brevet i intervjuet, så alt søkeren sier om seg selv må kunne vises til i CV-en. En slik begrunnelse virker bedre enn en lang liste med forbud. Testen for formuleringene er et nett for de feilene vi allerede har funnet. Den kan ikke fange nye feil av samme type, så sjekken for hånd trengs fortsatt.

## Verification

**Commands:**
- `cd app && .venv/bin/python -m pytest -q` -- forventet: alt består, uten nettverk.
