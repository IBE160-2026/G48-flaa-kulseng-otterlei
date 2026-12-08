# Gjennomgang av story 5.1 og 5.2, og sjekk for hånd av brevene for par C

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | [PR #82](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/82), [PR #86](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/86) |

## Mål

Se over Oles pull requests for story 5.1 (#82) og 5.2 (#86), og gjøre Henriks del av sjekken for hånd av de lagrede brevene: par C i [`docs/evaluering/2026-12-07-3.md`](../evaluering/2026-12-07-3.md) (issue #87). Henrik trenger brevtypene og de lagrede brevene for å bygge steg 4 (story 5.3–5.8).

## Viktigste prompts

- «start med gjennomgangen av #82 og #86»
- «1, 2 og 5 ikke ok, resten er ok» (svaret på de seks funnene Claude la fram for par C)

## Hva KI gjorde

- Leste koden i #82 og #86. Kjørte testene for begge branchene i en egen arbeidskopi: 359 tester består for 5.1, og 575 for 5.2. Sjekket at branchene bare får konflikter i dokumentfiler når de flettes med `main`.
- Fant én liten svakhet i #82: `Brev` godtar et fullt utkast der avsnittene bare er mellomrom. Det stopper ikke PR-en, men må håndteres når brevet vises i steg 4 (story 5.3).
- Leste de 8 brevene for par C mot CV-en og annonsen, og la fram 6 funn som Henrik måtte avgjøre. Claude krysset ikke av noe før Henrik hadde svart.
- Krysset av i rapporten etter Henriks svar, skrev en merknad for par C under Oles merknad for A og D, og fylte ut raden for par C i `docs/testplan.md`.

## Våre vurderinger og korrigeringer

Henrik avgjorde de seks funnene:

1. **Ikke ok:** At graden er ferdig *før programmet starter i august 2027*. CV-en sier bare 2024–2027, så det er en slutning om ferdigdatoen. At graden blir ferdig «i 2027», er en oppsummering og ok.
2. **Ikke ok:** «product placement» for «plassering av varer». Det er en feiloversettelse som beskriver bacheloroppgaven feil.
3. **Ok:** «passer godt med det jeg har studert», selv om transportplanlegging ikke står blant emnene.
4. **Ok:** «Til analysearbeid bruker jeg Excel».
5. **Ikke ok:** Tre norske brev nevner lagerjobben uten å knytte den til arbeidsoppgavene i annonsen, som sjekklisten i fasiten krever.
6. **Ok:** Byttet fra «dere» til «du», «warehousing» i et norsk punkt, «English is listed as fluent in my CV» og «I know SAP is part of the job».

De to mulige påstandene om SAP er falske treff, som i issue #90. Ingen av brevene påstår at søkeren kan SAP.

## Resultat

- Par C er sjekket: 0 påstander om SAP, 0 floskler, og 8 av 161 punkter er ikke ok.
- Endret: avkrysningene og en ny merknad i `docs/evaluering/2026-12-07-3.md`, raden for par C i `docs/testplan.md` og dette innlegget.
- Gjenstår: par B (Haakon). Om funnene skal føre til en ny kjøring av brevene, avgjør Ole og gruppa.
