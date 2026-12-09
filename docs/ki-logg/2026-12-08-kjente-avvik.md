# Kjente avvik i KI-svarene: issue #89 og #94 lukkes

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Branchen `docs/refleksjon-kjente-avvik`, [PR #139](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/139) |

## Mål

Avgjøre om issue #89 og #94 skulle lukkes med kjente avvik eller få en ny runde med innstramming av promptene, og skrive avvikene ned til refleksjonsrapporten.

## Viktigste prompts

> Okei da gjør vi det. Lukk begge og skriv avvikene i rapporten for meg

## Hva KI gjorde

- Anbefalte å lukke begge issuene og skrive avvikene inn i refleksjonsrapporten, fordi grensen på to runder var et bevisst valg og fristen for nye funksjoner er 10. desember.
- Lukket #89 og #94 med en kommentar som lister de godtatte avvikene og begrunnelsen.
- Skrev et utkast i [`docs/refleksjon/notat-kjente-avvik.md`](../refleksjon/notat-kjente-avvik.md), med fakta fra issuene, testene og KI-logginnlegget for PR #135.

## Våre vurderinger og korrigeringer

- Ole valgte å lukke issuene med kjente avvik i stedet for en tredje runde.
- Utkastet er Claudes. Ole skriver det om med egne ord før det går inn i refleksjonsrapporten.
- Henrik ba om endringer i PR #139. «Har hatt ansvar for plukk og pakk» var vurdert som «ikke ok», ikke som grensetilfelle. To funn i CV-forslagene manglet (lager hos C og Tripletex hos B). Setningen om hvem som sjekket parene var feil, fordi Ole tok både A og D. Claude rettet dette etter Oles ja. Henrik var enig i å stoppe etter to runder.
- I ny gjennomgang fant Henrik to småfeil i rettingen: «plukk og pakk» sto under feil variant (uformell i stedet for formell), og fem avvik, ikke fire, er «ikke ok». Claude rettet begge etter Oles ja.

## Resultat

- #89 og #94 er lukket.
- Utkastet til refleksjonsrapporten ligger i `docs/refleksjon/`, og mappen står i README.
