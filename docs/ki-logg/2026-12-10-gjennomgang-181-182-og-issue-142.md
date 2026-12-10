# Gjennomgang av #181 og #182, og skjermleseren i «Kopier teksten» (issue #142)

| | |
|---|---|
| **Dato** | 2026-12-10 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `42c3d52` og `b5ec26d`, [PR #184](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/184) |

## Mål

- Gå gjennom Oles pull requester #181 (SM-1 i KI-modus) og #182 (hvilken nøkkel KI-modus trenger).
- Gjøre ferdig issue #142: prøve «Kopier teksten» med VoiceOver på `main` etter rettingen i #151, og føre resultatet i testplanen.

## Viktigste prompts

1. «hva er neste steg for meg nå?»
2. «ja, gå gjennom #182 og #181»
3. «ja, godkjenn #181 og kommenter på #182»
4. «ja, begynn med #142»
5. «nå når jeg skrudde av i console så ville den ikke si noe mer etter første avsnittet»

## Hva KI gjorde

- **#181 og #182:** Claude sjekket påstandene mot koden på `main`: at `lag_env.py` lager de to nøklene, at `KI_MODELL` står i `.env.example`, at lenken i README virker, og at de tre KI-kallene i SM-1 er gap-analysen, forklaringen og brevet. Claude fant at vurderingsfeltet i KI-logginnlegget i #182 var tomt, og at #179 og #181 endrer den samme raden i testplanen. Etter Henriks ja godkjente Claude #181 og kommenterte #182 i Henriks navn.
- **Issue #142:** Claude laget en ren klone av `main` (`b069ae3`), installerte den etter README i testmodus, startet serveren og skrev en sjekkliste for VoiceOver. Henrik kjørte sjekkene i Chrome, og Claude sjekket databasen i klonen (konto, analyse og brev med 5 avsnitt) før noe ble ført inn.
- Claude førte resultatet i raden «Skjermleser» i `docs/testplan.md`, rettet kommentaren i `app/static/js/kopier.js`, og oppdaterte funn B2 i `deferred-work.md` og endringsloggen i spec-en for #142. Koden er ikke endret.

## Våre vurderinger og korrigeringer

- **#181:** Henrik godtok at SM-1 i KI-modus ble kjørt med Djangos testklient og ikke med klikk i nettleseren. Claude foreslo det, fordi KI-kallene går gjennom den samme koden og flyten i nettleseren alt var sjekket i testmodus.
- **#182:** godkjennes når Ole har skrevet vurderingen i KI-logginnlegget selv.
- **VoiceOver:** Henrik valgte å prøve på nytt på `main` i stedet for å føre inn prøven fra 9. desember, som ble gjort på branchen til #151 før den ble flettet.
- **Resultatet:** «Kopiert!» ble lest ved begge trykkene. Ved nektet utklippstavle leste VoiceOver bare første avsnitt av brevet og aldri meldingen om Cmd+C, heller ikke etter flere sekunder. 9. desember ble meldingen lest etter brevet. Claude antok at forskjellen kommer av brevet: 9. desember var det et kort testbrev laget i Django-skallet, nå var det et ekte brev på 5 avsnitt. Det er ikke sjekket.
- **Kjent avvik:** Henrik valgte å godta det i stedet for å prøve én retting til. Claude anbefalte det, fordi det bare gjelder når utklippstavlen er nektet, meldingen synes på skjermen, teksten er markert, og `assertive` og `role="alert"` ble prøvd uten å virke 9. desember.
- **NVDA:** Henrik valgte å spørre Ole eller Haakon, som kan ha Windows, i stedet for å føre NVDA som ikke testet.

## Resultat

- Raden «Skjermleser» under story 7.1 er «delvis ok, kjent avvik».
- **Gjenstår:** NVDA på Windows (issue #142), og vurderingen i KI-logginnlegget i #182.
