---
title: 'Story 4.6 (del 1): KI-forklaringen av nøkkelordanalysen i KI-laget'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '20b12183a0188c944a1a5e01a2e6e5f27e46d2a3'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-6-1-ki-operasjonen-for-cv-forbedringsforslag.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `ClaudeKlient.nokkelord_forklaring` kaster `NotImplementedError`, prompten `nokkelord_forklaring.md` er et utkast, det finnes ingen lagrede forklaringer for testmodus, og ingenting måler om forklaringen eller omformuleringene påstår at søkeren har et nøkkelord som mangler.

**Approach:** Bygg operasjonen i KI-laget slik `cv_forbedring` ble bygget i 6.1: `ClaudeKlient.nokkelord_forklaring`, operasjonen `nokkelord_forklaring` i `lag_lagrede_svar` (6 filer for A, B og C) og en forklaringsdel i evalueringsrapporten med svartid, tokens og setningene som nevner noe som mangler. Dette er del 1 av story 4.6. Appdelen (migrering, steg 3, «Prøv forklaringen igjen») kommer i en egen spec (Ole 2026-12-09, `deferred-work.md`). Krav: FR-10, FR-21, NFR-11. Styres av AD-3 – AD-7.

## Boundaries & Constraints

**Always:**
- `ClaudeKlient.nokkelord_forklaring` bygger prompten med `bygg("nokkelord_forklaring", …)` med plassholderne i promptfila (`sprak`, `andel`, `funnet`, `mangler_nokkelord`, `cv_tekst`, `annonse`) og bruker `_spor(prompt, Forklaring)`, så feilene oversettes som for de andre operasjonene.
- Resultatet KI får, er fasitresultatet fra `_nokkelordresultat(par)`. Fasiten er testet mot `nokkelord.match` i `nokkelord/tests/test_fasit.py`, så det er det samme som steg 3 viser for A, B og C uten egne nøkkelord.
- Filene skrives med `svarfil(par, "nokkelord_forklaring", sprak=…)` som `{"meta", "svar"}`, og `meta` har også resultatet KI fikk.
- Rapportdelen per par og språk viser svartid, tokens og kostnad, og lister hver setning i `forklaring` og i `forslag` i `omformuleringer` som nevner et nøkkelord fra `resultat.mangler` eller et krav i fasitens `krav_mangler`. Regelen for påstander (`vurder_setning`, issue #28) brukes, og antallet mulige påstander må være 0. Setningene står under 🔎 med `- [ ]` per par, med `SJEKKES_AV`.
- Par D får ett kall (`nb`) bare til rapporten, uten fil, som for brevene og CV-forslagene.
- Testene kjører uten nettverk.

**Never:**
- Ingen ekte kjøring mot API-et før Ole sier fra. Gruppa avgjør først om 4.6 kuttes (nødplanen, kutt 3, Ole 2026-12-09).
- Ingen endring i `analyse/`, migreringer, maler eller views (appdelen).
- Ingen endring i operasjonene `gap_analyse`, `brev` og `cv_forbedring`, eller i promptene deres.
- Ingen endring i `nokkelord_forklaring.md` etter den ekte kjøringen uten at svarene lages på nytt.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Prompten | `resultat` med andel 0,5, funnet `python`, `git`, mangler `sql` | Meldingen har andelen, begge listene, CV-en og annonsen. Svaret er `Forklaring` | N/A |
| Tidsavbrudd | `ClaudeKlient` får `APITimeoutError` | – | `KITidsavbrudd` |
| `--operasjon nokkelord_forklaring` | Falsk klient | 6 filer for A, B og C og 1 kall for D, rapport med forklaringsdelen | N/A |
| Hele kjøringen | Ingen `--operasjon` | Forklaringen kjøres etter `cv_forbedring` | N/A |
| Påstand | Omformulering: «Skriv at du har brukt SQL i prosjektet.» når SQL mangler | Mulig påstand, telles og får 🔎 | N/A |
| Spørsmål / «vil lære» | «Har du brukt SQL?» / «Jeg vil lære SQL.» | Ikke mulig påstand, men listet under 🔎 | N/A |
| Testmodus | CV og annonse for A, `sprak="en"`, når filene finnes | `Forklaring` fra `nokkelord_forklaring__en.json` | `IkkeITestmodus` når fila mangler |
| KI-feil midt i kjøringen | Falsk klient feiler på par B | Ingen filer og ingen rapport skrives | `CommandError` med kostnaden så langt |

**Beslutninger (Ole, 2026-12-09):**
- Story 4.6 deles i to. Denne spec-en er KI-laget. Appdelen bygges i en egen spec etterpå (`deferred-work.md`).
- Den ekte kjøringen gjøres ikke før Ole sier fra, fordi gruppa først avgjør om 4.6 kuttes.
- KI får fasitresultatet fra `_nokkelordresultat(par)`, som i 6.1.
- Par D får ett kall på norsk bare til rapporten, så den ekte kjøringen blir 7 kall.
- Sjekken for hånd fordeles som før: Ole A og D, Haakon B, Henrik C (`SJEKKES_AV`).
- Spec-en holdes samlet (rundt 2 000 tokens), fordi den har ett mål.
- Etter gjennomgangen (funn 1): målet om 0 mulige påstander og regelen fra issue #28 står uendret. I stedet strammes prompten inn som `cv_forbedring.md`: et nøkkelord som mangler, nevnes bare i et spørsmål i `forklaring` og aldri i `forslag`. Virker det ikke i den ekte kjøringen, er reserven å fjerne «må være 0» for forklaringen.

</frozen-after-approval>

## Code Map

- `app/ki/claude_klient.py` -- `nokkelord_forklaring` kaster `NotImplementedError`. Mønster: `cv_forbedring` (linje 149). `andel` skrives som prosent, listene med `punktliste`. Oppdater modulens docstring.
- `app/ki/prompter/nokkelord_forklaring.md` -- utkastet har plassholderne. Gjør det ferdig etter mønsteret i `cv_forbedring.md` (regel 2 er allerede lik). Oppdater «Status» i `ki/prompter/README.md`.
- `app/ki/testmodus_klient.py`, `app/ki/modeller.py` (`Forklaring`, `Omformulering`) -- ferdige. Ikke endre.
- `app/ki/management/commands/lag_lagrede_svar.py` -- ny `lag_nokkelord_forklaring` etter `lag_cv_forbedring` (linje 244), lagt til sist i `OPERASJONER`. Gjenbruk `Resultat`, `_meta`, `_kall`, `_ki_feil`, `_alle_kall`, `_nokkelordresultat`, `eksempelpar.kildetekst`. Trenger ingen gap-analyse. Oppdater docstringen (antall kall).
- `app/ki/evaluering.py` -- ny `ForklaringRad` og `forklaring_del(rader, rad_d)` etter mønsteret i `CVRad` og `cv_del`. Gjenbruk `setninger_om_krav`, `_setningsliste`, `_antall`, `SJEKKES_AV`, `_desimal`, `_tall`, `_usd`. Nøkkelordene i `resultat.mangler` blir `FasitKrav(krav=ord)` sammen med fasitens `krav_mangler`.
- `app/conftest.py` -- `FalskKlient.nokkelord_forklaring` finnes.
- `app/ki/tests/test_claude_klient.py`, `test_lag_lagrede_svar.py`, `test_evaluering_cv.py` (eller tilsvarende), `test_lagrede_svar.py` -- mønstrene for testene.
- `README.md` -- antall kall og kostnad for `lag_lagrede_svar`.

## Tasks & Acceptance

**Execution:**
- [x] `app/ki/evaluering.py` + test -- `ForklaringRad`, `forklaring_del`, påstand, spørsmål og «vil lære» i både forklaringen og omformuleringene.
- [x] `app/ki/claude_klient.py` + `test_claude_klient.py` -- operasjonen med falsk anthropic-klient: meldingen har andelen og listene, svaret er `Forklaring`, tidsavbrudd gir `KITidsavbrudd`.
- [x] `app/ki/prompter/nokkelord_forklaring.md` + `README.md` i `ki/prompter/` -- gjør utkastet ferdig, status oppdatert.
- [x] `app/ki/management/commands/lag_lagrede_svar.py` + `test_lag_lagrede_svar.py` -- operasjonen med falsk klient: 6 filer, `meta.resultat`, kall for D uten fil, feil midt i kjøringen.
- [x] `README.md`, `docs/testplan.md`, `sprint-status.yaml` -- oppdater (4.6 `in-progress`, del 2 gjenstår).
- [x] `docs/ki-logg/2026-12-09-story-4-6.md` + tabellen -- med tomt felt for gruppens vurderinger, som Ole skriver selv.
- [x] **Venter på Ole:** kjør `lag_lagrede_svar --operasjon nokkelord_forklaring` (7 kall), sjekk inn filene og rapporten, og legg til testen i `test_lagrede_svar.py` for de 6 filene (validerer, riktig prompt-hash, `TestmodusKlient` gir dem).

**Acceptance Criteria:**
- Given hele testsuiten, when `pytest` kjøres fra `app/` uten nettverk, then alle tester passerer, også før den ekte kjøringen.
- Given `ClaudeKlient` og `TestmodusKlient`, when `nokkelord_forklaring(cv_tekst, annonse, sprak, resultat)` kalles, then gir begge `Forklaring` (testmodus når filene finnes).

## Implementation Notes

- 2026-12-09: Gruppa bestemte at 4.6 skal med, og Ole ba om den ekte kjøringen. 7 kall, 0,1016 USD, rapporten [`2026-12-09.md`](../../docs/evaluering/2026-12-09.md): 0 mulige påstander, 0 omformuleringer for nøkkelord som ikke mangler, 10 spørsmål. Ingen av svarene har omformuleringer, så den delen av prompten er ikke prøvd mot den ekte modellen. Testene av de 6 filene står i `test_lagrede_svar.py`.

## Spec Change Log

- 2026-12-09, gjennomgang 1, funn 1: regelen teller ærlige setninger som «CV-en mangler SQL.» og omformuleringer som nevner nøkkelordet, som mulige påstander. Ole valgte å stramme inn prompten (ny linje under «Beslutninger»). Målet om 0 og regelen er uendret. Unngått tilstand: en rapport som alltid sier IKKE OK for riktige forklaringer. KEEP: `ForklaringRad`, `forklaring_del`, `lag_nokkelord_forklaring` og testene står, og bare prompten og testtekstene endres.

## Review Triage Log

Gjennomgang 1 (2026-12-09): Blind Hunter (B), Edge Case Hunter (E) og Verification Gap (V). Claude sjekket funnene mot koden, og Ole bestemte ruten for hvert punkt etter Claudes anbefaling.

| # | Funn | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| 1 | B1–B3/E1–E2 Målet om 0 mulige påstander nås nesten ikke med en ærlig forklaring | high | Bekreftet: `setninger_om_krav` gir «pastand» for «CV-en mangler SQL og førerkort klasse B.», «SQL står ikke i CV-en.» og «Annonsen ber om SQL.». Prompten ba om å forklare det som mangler og bruke annonsens ord, og sa «gjerne som et spørsmål». | intent_gap, løst av Ole: (a) prompten sier at et nøkkelord som mangler, bare nevnes i et spørsmål i `forklaring` og aldri i `forslag`. Eksempelet i prompten er «regneark», som ikke er et alias i noen fasit. Testen heter nå `test_setning_som_nevner_nokkelord_som_mangler_uten_sporsmal_er_mulig_pastand`. Bekreftes i den ekte kjøringen |
| 2 | B4 Rapporten viser ikke andelen og nøkkelordene som finnes | medium | Uten dem kan ikke «Forklaringen endrer ikke resultatet» sjekkes for hånd. | patch: to linjer i `_forklaringsblokk`, testet i `test_forklaringsdelen_uten_pastander_...` |
| 3 | B5/E4 Ingen automatisk sjekk av at en omformulering gjelder et nøkkelord som mangler (AD-7) | medium | En omformulering for et nøkkelord som finnes, ble bare fanget av avkrysningen. | patch: `ForklaringRad.omformuleringer_utenfor` og tallet «Omformuleringer for nøkkelord som ikke mangler» (må være 0), med to tester |
| 4 | B6 Rapporten viser ikke aliasene som gjør at en setning blir flagget | low | Den som sjekker, ser ikke hvorfor en setning med «databasespørringer» telles. | patch: linjen «Krav og alias som telles som manglende» |
| 5 | B11/E5 Like nøkkelord med ulik skrivemåte blir to krav, og `ord` skygger for en innebygd funksjon | low | `dict.fromkeys` fjernet bare like strenger. | patch: dubletter fjernes uavhengig av store og små bokstaver, og variabelen heter `nokkelord`. Ny test |
| 6 | B12/E7 «Testet mot `nokkelord.match`» stemmer ikke for par D, og docstringen til `_nokkelordresultat` var utdatert | low | `test_fasit.py` tester bare A, B og C. | patch: teksten i rapporten og i `lag_lagrede_svar.py` sier at bare A, B og C er testet |
| 7 | B8 Oppføringen i `deferred-work.md` hadde `source_spec: none` | low | Spec-en for 4.6 finnes og er den som deler storyen. | patch: peker på denne spec-en |
| 8 | V1 Ingen test av kostnaden i feilmeldingen når en hel kjøring feiler | medium | Gjelder også `brev` og `cv_forbedring`, så det passer som én felles test. | defer: `deferred-work.md` |
| 9 | B9/B10 Den ekte kjøringen, testen av de lagrede filene og målingen av kostnaden gjenstår | medium | Står som «Venter på Ole» i spec-en, fordi gruppa avgjør om 4.6 kuttes. | defer: GitHub-issue med etiketten `agent` |
| 10 | B7 KI-loggen mangler | false | Den skrives etter gjennomgangen og er en egen oppgave i spec-en. | avvist |
| 11 | E3 Andelen kan avrundes til 100 % eller 0 % | low | Krever minst 200 nøkkelord i én annonse. | avvist |
| 12 | E6 Feil i filene for par D kommer først etter 6 betalte kall | low | Filene for D er sjekket inn og leses på samme måte i de andre operasjonene. | avvist |
| 13 | B5 Automatisk sjekk av prosenten i forklaringsteksten | low | Krever tolking av fritekst. Funn 2 gjør at den kan sjekkes for hånd. | avvist |
| 14 | B8 Spec-endringene er ikke med i diffen | false | Spec-fila holdes utenfor diffen med vilje og kommer med i commiten. | avvist |

## Verification

**Commands:**
- `cd app && pytest -q` -- expected: alle grønne
- `cd app && python manage.py makemigrations --check --dry-run` -- expected: ingen endringer

**Manual checks:**
- Etter den ekte kjøringen: rapporten i `docs/evaluering/` har en forklaringsdel med 🔎 per par og 0 mulige påstander.
