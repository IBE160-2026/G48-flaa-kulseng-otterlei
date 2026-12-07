# Issue #89: Brevene skal ikke legge til nye fakta om søkeren

| | |
|---|---|
| **Dato** | 2026-12-07 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) med `bmad-build` |
| **Commits / PR** | `a0f2174`, `926e619`, `eaad48c`, `71a7afd`, `fc51567` og commiten med dette innlegget, i PR #86 (story 5.2) |

## Mål

Rette feilen Ole fant i sjekken for hånd av par A og D (issue #87): brevene la til fakta om søkeren som ikke står i CV-en. 5 av 9 brev sa at Python er språket søkeren har brukt mest, og 2 hadde «hver dag» og «much of» (FR-8).

## Viktigste prompts

> Ta issue #89 med bmad-build. Vis plan først

## Hva KI gjorde

- **Planen:** Claude fant at regel 2 i promptene forbyr oppdiktede tall og datoer, men ikke rangeringer, hyppighet og omfang. Regelen står likt i alle fire promptene. Claude la fram tre valg: branch, hvilke prompter som skal endres, og hvordan sjekken for hånd skal gjøres etter en ny kjøring.
- **Koden:**
  - Regel 2 i `brev.md`, `cv_forbedring.md` og `nokkelord_forklaring.md` sier nå at KI-en ikke skal legge til noe om søkeren som CV-en ikke sier, for eksempel hvor ofte, hvor mye, hvor lenge, hvor godt eller hva hen har brukt mest. Det er lov å oppsummere. Begrunnelsen er at arbeidsgiveren kan spørre om alt i intervjuet.
  - Brevdelen i rapporten viser Oles regel over avkrysningene.
  - En test over de lagrede brevene fanger formuleringene fra sjekken, som hele ord.
- **Den nye kjøringen:**
  - 26 kall og 0,6124 USD, med 0 floskler og 0 påstander om SQL for D.
  - Ingen av formuleringene fra sjekken. Før rettelsen hadde 5 av 9 brev i A og D feilen.
  - Claude søkte også etter liknende ord og fant én variant som testen ikke fanger: «Python is the language I've worked with most in my studies» (A, engelsk, uformell, fullt utkast).
- **Gjennomgangen:** Agentene kunne ikke kjøres, fordi kontoen fortsatt var over 5-timersgrensen. Claude gikk gjennom endringen selv og fant 4 funn: 2 ble rettet og 2 avvist med begrunnelse (Review Triage Log i specen).

## Våre vurderinger og korrigeringer

- Regelen i prompten bygger på Oles regel fra sjekken for hånd: en oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok.
- Ole valgte at rettelsen skulle gjøres rett på 5.2-branchen, så PR #86 får de nye brevene direkte. Claude anbefalte en egen branch.
- Ole valgte å stramme inn regel 2 også i `cv_forbedring.md` og `nokkelord_forklaring.md`, men ikke i `gap_analyse.md`.
- Ole valgte at alle par sjekkes for hånd på nytt i den nye rapporten, også A og D, som Ole allerede hadde sjekket i den gamle.
- Ole valgte å beholde de nye brevene med den ene varianten, og å vurdere den i sjekken for hånd, i stedet for å kjøre på nytt.

## Resultat

- 24 nye brev og rapporten [`docs/evaluering/2026-12-07-3.md`](../evaluering/2026-12-07-3.md). Den gamle rapporten med Oles svar er uendret.
- 528 tester passerer lokalt, uten nettverk.
- PR #86, issue #87 og testplanen peker nå på den nye rapporten.
- Gjenstår:
  - Sjekken for hånd av alle par i den nye rapporten (issue #87).
  - Issue #89 lukkes når PR #86 er flettet.
