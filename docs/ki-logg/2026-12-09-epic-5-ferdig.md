# Epic 5 ferdig, sjekk av par C, gjennomganger og sjekkene i Firefox

| | |
|---|---|
| **Dato** | 2026-12-09 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `3ce8ada` på `feature/4-6-nokkelord-forklaring` (PR #166), godkjenningen av PR #139, #166, #171, #160 og #157, `4b3deb1` i #160, gjennomgangen av #157, `a1bba0a` i #171, PR #168 (`d00630b`), PR #165 (`134aa9d`, `646a546`) og commitene på branchen `docs/epic-5-ferdig` |

## Mål

Finne ut hva som var neste for Henrik, og hva på GitHub som ventet på ham dagen før fristen for nye funksjoner. Deretter: sjekke par C for hånd for story 4.6 del 1, se igjen på #139, flette story 5.8 (#168), sette Epic 5 til `done` i sprintstatusen og gå gjennom #166, #171 og #157, og løse konflikten i og flette Henriks egen #165. Til slutt: kjøre sjekkene i Firefox for steg 4 (issue #112).

## Viktigste prompts

- «hva er neste for meg nå? er det noe på github som trenger min gjennomgåelse?»
- «ja, start med par C»
- «ja, push loggen og ta #139»
- «skal 168 flettes og ikke 139?»
- «ja, flett 168»
- «ja, gjør begge deler» (sprintstatusen og PR-en for Epic 5, og slette den lokale branchen for 5.8)
- «ta gjennomgangen av #166»
- «ja, ta #171»
- «ja, ta #157»
- «ja, løs konflikten i #165»
- «ja, flett 165»
- «ja, gå gjennom sjekkene for #112 med meg»
- «1–6 ok», og etter at Claude spurte om sjekk 5: «5 ok nå»
- «ja, lukk #112 og legg NVDA inn i #142»
- «sjekk om Ole har løst konflikten i #157»
- «ja, skriv kommentaren i #154»
- «sjekk om Haakon har løst konflikten i #160»
- «sjekk om Ole har løst konflikten i #154»
- «ja, svar Ole i #154»
- «sjekk om Ole har pushet løsningen i #154» (10. desember)
- «sjekk om Ole har flettet 4.2 inn i #166», også som `/loop 15m`
- «ja, skriv det i #166 når testene er grønne»
- «sjekk om Ole har flettet #166 inn i #171», også som `/loop 15m`
- «sjekk om Haakon har godkjent #154», «ja, sjekk Haakons tre punkter» og «ja, skriv det i #154»
- «ja, skriv det i #171»

## Hva KI gjorde

- **Oversikten:** Gikk gjennom de åpne PR-ene og issuene, sprintstatusen og `docs/arbeidsfordeling.md`. Henrik har ingen stories igjen: 5.3–5.8 og 7.1–7.3 er ferdige eller til gjennomgang, og 7.4 er kuttet. Claude satte opp en rekkefølge: først par C, som Ole hadde bedt om i #166 samme kveld, deretter #139, #168 og Oles PR-er.
- **Par C:** Sjekket forklaringene mot annonsen, CV-en, fasiten og de lagrede filene, og la fram fire punkter med et forslag til vurdering for hvert. Etter Henriks svar ble avkrysningene lagt inn på Oles branch. Se [innlegget om sjekken](2026-12-09-sjekk-4-6-par-c.md) på den branchen.
- **Loggen på Oles branch:** Den første pushen av sesjonsloggen ble avvist, fordi Ole hadde pushet to commits i mellomtiden. Claude så hva commitene var, la logg-commiten oppå dem og pushet på nytt. Den ene var at Ole selv hadde rettet henvisningen til synonymene, som Claude hadde nevnt i #166.
- **#139:** Sjekket de to rettingene i `aeb68df` mot `docs/evaluering/2026-12-08-3.md` på `main`. Claude sjekket også at flettingen av `main` ikke hadde dratt med andre filer, og at PR-en var uten konflikt. Så godkjente Claude PR-en på Henriks vegne.
- **#168:** Sjekket at Ole hadde godkjent kl. 18:27 og at det ikke hadde kommet commits etterpå. Claude flettet så PR-en.
- **#166:** Leste `claude_klient.py`, prompten, `lag_lagrede_svar.py`, `evaluering.py`, testene og dokumentasjonen. Claude sjekket også at fasiten faktisk er testet mot `nokkelord.match` (`nokkelord/tests/test_fasit.py`), og at steg 3 i #171 viser nøkkelordet foran omformuleringsforslaget, siden prompten sier at forslaget ikke skal nevne det. Claude fant ingen feil som stopper PR-en, bare tre småting: en utdatert setning i `deferred-work.md`, at testen og rapporten ser etter litt forskjellige ord, og en tekst om `les_cv` som var der fra før.
- **#171:** Leste `tjenester.py`, `views.py`, `urls.py`, migreringen, malen, `meldinger.py`, `conftest.py` og spec-en, og sjekket at `TestmodusKlient` ikke bruker resultatet. Claude fant ingen feil i koden, men PR-en hadde fått en konflikt i `docs/ki-logg/README.md`. Den kom av raden for par C som Claude hadde lagt til på basebranchen tidligere samme kveld. Claude flettet basebranchen inn i Oles branch, beholdt begge radene (`a1bba0a`), ventet på grønne tester på Ubuntu og Windows og godkjente. Claude påpekte også at beskrivelsen av PR-en sier at sjekkene i nettleseren ikke er gjort, selv om issue #169 er lukket, og at `<details>` er lukket etter «Prøv forklaringen igjen».
- **#157:** Leste `tjenester.py`, `views.py`, migreringen, malen, `meldinger.py`, testene og testplanen. Claude fant ingen funn som må rettes, men PR-en har konflikter i `tjenester.py`, `resultat.html` og `deferred-work.md` med den oppdaterte branchen for #154. Claude skrev en kommentar uten godkjenning.
- **#165:** Konflikten var bare i tabellen i `docs/ki-logg/README.md`, der radene for 5.4, 5.6 og 5.8 hadde kommet inn i `main`. Claude flettet `main` inn, beholdt alle radene (`134aa9d`), ventet på grønne tester og la fram for Henrik hvem som hadde godkjent: Haakon kl. 17:32, og etter det tre commits (`451623a` og `b4b27d0` med klokkeslettene i sesjonsloggen, som Haakon ikke hadde svart på, og konfliktløsningen). Claude flettet så PR-en (`646a546`).
- **#112:** Fant de sjekkene som gjensto (6 i Firefox og én med NVDA), startet appen i testmodus og ga Henrik oppsettet og de 6 sjekkene. Brevet ble laget i appen med story 5.4 i stedet for i `manage.py shell`. Da Henrik svarte «1–6 ok», sjekket Claude serverloggen. Den viste bare én nedlasting etter at brevet med kun forslag var laget, og den var på størrelse med en PDF, så Markdown-nedlastingen i sjekk 5 hadde ikke nådd appen. Henrik kjørte sjekk 5 på nytt, og da kom nedlastingen. Claude førte resultatene inn i testplanen. Detaljer Claude bare hadde foreslått (TextEdit, Forhåndsvisning, Cmd+R) ble fjernet igjen, fordi Henrik ikke hadde bekreftet dem. En erstatning traff også en Chrome-rad med samme tekst, og Claude satte den tilbake før commiten.
- **Kjeden 4.2 → 6.2 → 4.6:** Claude sjekket #157 klokka 23:35. Den var uendret, og #154 hadde fått konflikter med `main` i 7 filer, fordi 5.4, 5.6 og 5.8 var flettet i kveld. Claude skrev en kommentar i #154 til Ole og Haakon med rekkefølgen videre. Kommentaren tilbyr også at Henrik tar konfliktene i sin egen kode fra 5.4–5.8, eller ser over løsningen.
- **#160:** Sjekket at konflikten med #141 var løst i `6052231`, og at de tre punktene fra Henriks gjennomgang stemte (`personvern.html`, `test_slett_konto.py` og lista i `test_min_konto.py`). PR-en hadde fått en ny konflikt i KI-loggtabellen etter kveldens flettinger. Claude flettet `main` inn i Haakons branch, beholdt alle radene (`4b3deb1`), ventet på grønne tester og godkjente.
- **Konfliktløsningene i #154 og #157 (10. desember):** Claude så over Oles flettecommiter `00cea91` og `07ead1e` med `git show --remerge-diff`, som viser hva som ble valgt i hver konflikt. Begge var i orden. Ole hadde også endret to av Henriks testfiler i flettecommiten for #154, fordi «Analyser» nå kjører gap-analysen og holder låsen. Endringene var riktige. Én endring i 5.4: kortet «Hvordan vil du ha søknaden?» skjules når CV-en er et eksempel, men annonsen ikke er det. Claude fant også at det nå finnes to funksjoner for KI-feil (`ki_feilmelding` og `ki_feil_til_bruker_feil`), og at docstringen til den siste ikke stemmer lenger. Claude kommenterte i #154 og godkjente #157.
- **#166 (10. desember):** Ole flettet den nye 6.2 inn i #166 (`5a32d30`) kl. 00:25, rett før den første sjekken i loopen. Claude så over løsningen. Konfliktene var bare i to dokumenter, og begge sider var beholdt. Claude stoppet loopen, ventet på grønne tester og skrev i #166 at Henriks godkjenning fortsatt gjelder.
- **Haakons tre punkter i #154:** Haakon hadde ikke godkjent #154. Claude sjekket punktene fra gjennomgangen hans mot `00cea91`: varselet over «Prøv eksempel A» med `aria-describedby`, den egne teksten når annonsen ikke hører til eksempelet, og testen av at gap-analysen er kryptert. Alle tre var rettet og hadde tester. Claude skrev det i #154 til Haakon.
- **#171 (10. desember):** Ole flettet den nye 4.6 del 1 inn i #171 (`0ab2e4f`). Claude så over løsningen med `git show --remerge-diff`. `_steg3_med_feil` legger nå feilen på `BrevSkjema`, så kortet for søknaden står med de samme valgene når både CV-forslagene og forklaringen feiler. Testene var grønne. Claude stoppet loopen og skrev i #171 at Henriks godkjenning fortsatt gjelder. Hele kjeden er nå uten konflikter.
- Satte 5.4, 5.6, 5.8 og Epic 5 til `done` i sprintstatusen, og slettet den lokale branchen `feature/5-8-kjerneflyten`. Den hadde bare igjen en commit som flettet inn `main`, og den commiten var aldri pushet.

## Våre vurderinger og korrigeringer

- **Par C:** Henrik vurderte alle fire punktene som ok. Ett av dem fikk en merknad: C nb sier «de samme ordene som står i annonsen», men «engelsk» matcher «Fluent English» gjennom et synonym. Henrik valgte at avkrysningene skulle inn som en commit på Oles branch, ikke bare som en kommentar.
- **Hvem som fletter:** Henrik spurte hvorfor #168 skulle flettes og ikke #139. Claude svarte at begge skal flettes, men at Henrik bare fletter sine egne PR-er. #139 er Oles, så Ole fletter den.
- **#166:** Henrik valgte å godkjenne nå og la de tre småtingene være valgfrie for Ole, i stedet for å vente til par B er sjekket og PR-en står mot `main`.
- **#171:** Henrik valgte at Claude skulle løse konflikten selv, siden den kom av vår egen commit, i stedet for å la Ole gjøre det.
- **#157:** Henrik valgte å vente med godkjenningen til Ole har løst konflikten med #154, slik han gjorde i #160, fordi konflikten er i koden og versjonen som går inn i `main`, blir en annen.
- **#165:** Henrik valgte å flette uten å vente på at Haakon så commitene etter godkjenningen. De endret bare logger og en tabell, ikke kode.
- **#160:** Henrik valgte at Claude skulle løse tabellkonflikten før godkjenningen, så han godkjente den versjonen som går inn i `main`, slik han sa i gjennomgangen.
- **#172:** Ole svarte i #154 at han løser konfliktene selv, ba Henrik se over løsningen og ba ham vente med å flette #172 til kjeden er inne, fordi begge endrer `sprint-status.yaml`. Henrik sa ja i #154.
- **#154 og #157:** Henrik godtok at kortet skjules når annonsen ikke passer til eksempelet. Han valgte å bare kommentere #154, fordi det er Haakon som godkjenner den, og å godkjenne #157, som han hadde lovet. De to funksjonene for KI-feil ryddes etter kjeden.
- **Epic 5:** Satt til `done` fordi alle storyene 5.1–5.8 er flettet. Sjekken av gap-analysen i kjerneflyten når #154 er flettet (#167) er ikke gjort ennå. Det står i en kommentar i sprintstatusen, slik det gjøres for Epic 2. Kommentaren nevnte først også #112, men den ble fjernet da sjekkene i Firefox var gjort og #112 ble lukket.

## Resultat

- Sjekkene i Firefox for steg 4 er ok (6 rader i `docs/testplan.md`). Issue #112 er lukket, og NVDA er flyttet til #142, som gjelder samme rad i testplanen (Henriks valg).
- Story 5.8 er i `main` (`d00630b`), og sprintstatusen sier `done` for 5.4, 5.6, 5.8 og Epic 5.
- Par C for story 4.6 del 1 er sjekket (0 av 4 punkter er ikke ok), og #139, #166 og #171 er godkjent.
- **Gjenstår:**
  - Par B for story 4.6 del 1 (Haakon), og deretter kan issue #164 lukkes.
  - NVDA for «Kopier teksten» (krever Windows), flyttet til #142, og sjekken av kjerneflyten etter #154 (#167).
  - Haakon fletter #160 (godkjent).
  - Haakon godkjenner #154, og Ole fletter kjeden.
  - Rydde de to funksjonene for KI-feil når kjeden er flettet (issue #173).
  - Flette #172 først når #154, #157, #166 og #171 er flettet (Ole ba om det).
