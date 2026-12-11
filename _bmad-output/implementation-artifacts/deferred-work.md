# Utsatt arbeid

Funn fra bmad-build som hører til en senere story.

- source_spec: `_bmad-output/implementation-artifacts/spec-0-1-appen-starter-i-testmodus.md`
  summary: Story 0.4 bør sjekke at `KRYPTERINGSNOKKEL` er en gyldig Fernet-nøkkel ved oppstart, og stoppe appen med samme hjelpemelding som når nøkkelen mangler.
  evidence: I story 0.1 sjekker `config/settings.py` bare at nøkkelen ikke er tom. En avkortet nøkkel lar appen starte, og første kryptering feiler med en uforståelig Fernet-feil (gjennomgang 1, funn B5 og E5).
  status: Løst i story 0.4. `config/settings.py` sjekker nøkkelen med `Fernet(...)` og stopper appen med samme hjelp som når nøkkelen mangler (issue #56).

- source_spec: `_bmad-output/implementation-artifacts/spec-0-3-felles-sideramme-og-designtokens.md`
  summary: Når `kjerne/meldinger.py` finnes (story 0.4), kan tekstene i `templates/felles/testmodus_banner.html` og `templates/felles/ki_varsel.html` flyttes dit, sammen med «Noe må rettes», «Dette tar vanligvis 10–30 sekunder» og «Jobber …».
  evidence: Story 0.3 kom før 0.4, så tekstene står i malene og i `static/js/skjema.js` (Design Notes i spec-en for 0.3).
- source_spec: `_bmad-output/implementation-artifacts/spec-0-3-felles-sideramme-og-designtokens.md`
  summary: Story 2.2 bytter de hardkodede stiene i `kjerne/fremdrift.py` (`/cv/`, `/analyse/`, `/resultat/`, `/resultat/brev/`) til `reverse()` med navnerommene, når viewene finnes.
  evidence: I story 0.3 finnes ikke stegsidene ennå, så stiene fra AD-22 står som tekst (gjennomgang 1, funn B11). Lenkene vises bare på stegsider.
  status: Delvis løst i story 2.2. Steg 1 bruker `reverse_lazy("dokumenter:cv")`. Steg 2–4 har faste stier til viewene finnes (se punktet fra spec-en for 2.2 under).

- source_spec: `_bmad-output/implementation-artifacts/spec-0-4-felles-kjerne-og-ki-grensesnitt.md`
  summary: Story 2.1 må gi en tydelig melding når opplastingen er for stor, fordi Django da ikke legger noen fil i `request.FILES`, og skjemaet ellers bare sier at fila mangler.
  evidence: Etter gjennomgang 1 i story 0.4 har `FILE_UPLOAD_HANDLERS` bare `MemoryFileUploadHandler`, så ingen CV skrives ukryptert til disk (AD-9). En forespørsel over `CV_FIL_MAKS_BYTE` pluss 1 MB blir ikke lest inn som fil. Story 2.1 kan sjekke `request.META["CONTENT_LENGTH"]` før skjemaet valideres.
  status: Flyttet til story 2.2, fordi sjekken hører til opplastingsviewet. Story 2.1 la meldingen i `kjerne/meldinger.py` (issue #74, se under).

- source_spec: `_bmad-output/implementation-artifacts/spec-2-1-lese-cv-teksten-fra-pdf-og-txt.md`
  summary: Testen av at `fakta_i_cv` for par D er lik den for A, lages når `Fasit` og `hent_eksempelpar` finnes i story 4.5 (issue #84).
  evidence: Story 2.1 lager ikke `Fasit` (avtalt i issue #75). Testen av at `cv_kilde.txt` for D er lik A ligger i `ki/tests/test_eksempelpar.py`.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-1-lese-cv-teksten-fra-pdf-og-txt.md`
  summary: Opplastingsviewet i story 2.2 sjekker `request.META["CONTENT_LENGTH"]` og viser «Filen er større enn 5 MB.» (`meldinger.FIL_FOR_STOR`) når forespørselen er for stor, med egen test (issue #74).
  evidence: Story 2.1 la meldingen i `kjerne/meldinger.py`, og `les_cv` gir `ForStorFil` når fila når fram. En forespørsel over `CV_FIL_MAKS_BYTE` pluss 1 MB blir ikke lest inn som fil, så `les_cv` ser den aldri (beslutning i spec-en for 2.1).
  status: Løst i story 2.2. `dokumenter.views.cv` sjekker `CONTENT_LENGTH` mot `FILE_UPLOAD_MAX_MEMORY_SIZE` før skjemaet og viser bare «Filen er større enn 5 MB.» (`test_foresporsel_over_grensen_gir_for_stor_fil` i `dokumenter/tests/test_views.py`).

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-registrere-konto.md`
  summary: Story 1.2 trekker ut feltmarkeringen (etikett, felt, hjelpetekst og feilblokken `<auto_id>_error`) til `templates/felles/felt.html` og bruker den både i innloggingen og i `kontoer/registrer.html`.
  evidence: Funn B3 i gjennomgang 1 av 1.1: markeringen er kopiert tre ganger i `registrer.html`, og id-ene må stemme med `aria-describedby` fra Django. Innloggingen er det andre skjemaet.
  status: Løst i story 1.2. `templates/felles/felt.html` brukes for E-post og Passord i både `kontoer/registrer.html` og `kontoer/logg_inn.html`. Avkrysningen har sin egen markering.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-registrere-konto.md`
  summary: Story 1.2 setter `LOGIN_URL`, som story 2.2 regner med (`/logg-inn/`). Til da gir `/min-konto/` uten innlogging 404 på Djangos standardadresse `/accounts/login/`.
  evidence: Funn E2/B11 i gjennomgang 1 av 1.1 ble avvist fordi `LOGIN_URL` hører til 1.2. KI-loggen for 1.1 sier at 2.2 bygges med `LOGIN_URL = "/logg-inn/"`.
  status: Løst i story 1.2. `LOGIN_URL = "kontoer:logg_inn"` (som gir `/logg-inn/`), `LOGIN_REDIRECT_URL = "kontoer:min_konto"` og `LOGOUT_REDIRECT_URL = "kontoer:logg_inn"` står i `config/settings.py`. Story 2.2 endret `LOGIN_REDIRECT_URL` til `/`.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-4-slette-konto.md`
  summary: Testen for at sletting av konto virker med udekrypterbare data, dekker bare `CV`. Den må utvides når `Analyse`, `Brev` og `CVForbedring` får krypterte felt (story 3.1 og 4.x–6.x).
  evidence: Funn B3 i gjennomgangen av 1.4. `test_cv_som_ikke_kan_dekrypteres_slettes_likevel` i `app/tests/test_slett_konto_data.py` lager bare en udekrypterbar CV, fordi de andre modellene ennå ikke har krypterte felt.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-3-vise-soknaden-i-steg-4.md`
  summary: Ingen test kjører migreringen analyse 0002 mot rader som fantes før (0001 → rad → 0002 → les uten Dekrypteringsfeil).
  evidence: Testdatabasen bygges alltid på nytt. En prøve utenfor repoet viste at 0002 virker i dag, men ingenting låser det. Testen bør legges til når ekte data finnes, eller når neste migrering rører et kryptert felt.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-5-rette-brevet-i-steg-4.md`
  summary: Eksporten i Epic 7 (7.2, 7.3) må gjøre `\r\n` om til `\n` før lengdesjekken mot `BREV_MAKS` og før teksten fra `brevtekst` deles i avsnitt eller punkter.
  evidence: Nettlesere sender linjeskift i et tekstfelt som `\r\n`, men `maxlength` teller `\n` som ett tegn. Uten normalisering kan en tekst som er innenfor grensen i feltet, bli avvist, og punktene får `\r` på slutten. Tekstfeltet kom i story 5.5 (`name="brevtekst"`).

- source_spec: `_bmad-output/implementation-artifacts/spec-7-2-laste-ned-som-markdown.md`
  summary: Kopieringsknappen («Kopier teksten») ligger nå inne i eksportskjemaet. At den ikke sender skjemaet, er bare sjekket med en test av kildeteksten (`type = "button"`) og en manuell rad i testplanen.
  evidence: Repoet har ingen nettleser- eller JavaScript-tester (ingen Playwright, Selenium eller package.json). Hvis knappen blir en submit-knapp, sendes skjemaet uten `format`, og brukeren får en feil i stedet for kopiert tekst. Den manuelle raden «Kopiering sender ikke skjemaet» må kjøres før fletting, eller det må lages en nettlesertest.

- source_spec: `_bmad-output/implementation-artifacts/spec-7-3-laste-ned-som-pdf.md`
  summary: UX-DR23 i `epics.md` (linje 182) beskriver fortsatt feltene Navn, E-post og Telefon, som ble kuttet med story 7.4 2026-12-02.
  evidence: EXPERIENCE.md og AD-13 er strøket og oppdatert, men lista med UX-krav i `epics.md` er ikke det. Den som leser kravet alene, tror at avsenderfeltene skal finnes i steg 4.

- source_spec: `_bmad-output/implementation-artifacts/spec-4-5-lagrede-svar-og-evalueringsrapport-for-gap-analysen.md`
  summary: Det siste akseptansekriteriet i story 4.5, at eksempelknappen A i steg 1 fulgt av «Analyser» i steg 2 viser den lagrede gap-analysen i steg 3, testes gjennom sidene når story 2.4 og 4.2 finnes.
  evidence: Sidene for steg 1–3 finnes ikke ennå. Ole godtok 2026-12-07 at kriteriet testes rett mot `TestmodusKlient` for par A (`ki/tests/test_lagrede_svar.py`), og raden står i `docs/testplan.md`.
- source_spec: `_bmad-output/implementation-artifacts/spec-4-5-lagrede-svar-og-evalueringsrapport-for-gap-analysen.md`
  summary: Når `les_cv` finnes (story 2.1), skal `lag_lagrede_svar` lese CV-teksten med den i stedet for `eksempelpar.kildetekst()`, og testen for par A i `test_lagrede_svar.py` skal bruke den ekte referanseteksten. Sjekk at `les_cv` på `cv.pdf` gir samme tekst som `kildetekst()` etter `normaliser()`, ellers kjøres kommandoen på nytt.
  evidence: Ole bestemte 2026-12-07 at kommandoen bruker `cv_kilde.txt` og `cv.txt` til 2.1 finnes, så svarene kunne lages før sjekkpunktet 10. desember. Svarfilene har `cv_kilde` i `meta`.
- source_spec: `_bmad-output/implementation-artifacts/spec-4-5-lagrede-svar-og-evalueringsrapport-for-gap-analysen.md`
  summary: Evalueringsrapporten bør også vise krav i svaret som ikke finnes i fasiten og er merket som matcher, og sjekke at sitatene i `begrunnelse` står i CV-teksten.
  evidence: Funn fra KI-gjennomgangen av story 4.5 (Edge Case Hunter og Blind Hunter). `sammenlign_gap` måler bare fasitkravene. Et oppdiktet krav eller sitat blir ikke fanget. Begge kan sjekkes uten API-kall mot `kildetekst()`. Det er en ny måling utover akseptansekriteriene i 4.5.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-2-laste-opp-cv-og-se-teksten.md`
  summary: Når viewene for steg 2–4 finnes (Epic 3–5), byttes stiene i `kjerne/fremdrift.py` til `reverse_lazy()`, og `siste_steg` i viewet for `/cv/` settes fra `analyse.tjenester.siste_steg` i stedet for 1. Et steg som ikke kan nås, skal sende til det siste steget som kan nås (EXPERIENCE.md).
  evidence: I story 2.2 finnes bare steg 1. `/` sender til `/resultat/` og `/resultat/brev/` fra `STEG` når brukeren har `Analyse` eller `Brev`, men de sidene gir 404 til viewene finnes (#63 B11).
  status: Delvis løst i story 3.2 (Haakon 2026-12-09). Steg 2 bruker `reverse_lazy("analyse:annonse")`, og steg 1 får `siste_steg` fra context processoren `analyse.context_processors.fremdrift`, fordi `dokumenter` ikke får importere `analyse`. Stiene til steg 3 og 4 byttes når viewene for dem finnes. Steg 3 bruker `reverse_lazy("analyse:resultat")` fra story 3.3 (Haakon 2026-12-09). Steg 4 har fortsatt en fast sti.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-2-laste-opp-cv-og-se-teksten.md`
  summary: Størrelsen på fila bør også sjekkes i nettleseren før opplastingen, så brukeren slipper å sende 5 MB for å få «Filen er større enn 5 MB.» (NFR-3, EXPERIENCE.md «Fil og størrelse sjekkes i nettleseren og på serveren»).
  evidence: Story 2.2 sjekker bare på tjeneren (`les_cv` og `CONTENT_LENGTH` i viewet). `accept` på filfeltet styrer bare filvelgeren.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-2-laste-opp-cv-og-se-teksten.md`
  summary: Story 2.3 og 2.4 legger flere skjemaer i steg 1 (rettet CV-tekst og eksempelknapper). Feiloppsummeringen i `base.html` leser bare context-variabelen `skjema`, så den må få vite hvilket skjema som har feil (#63 B8b).
  evidence: I story 2.2 har steg 1 ett skjema, `CVOpplastingSkjema`, som views gir videre som `skjema`.
  status: Løst for 2.3 med én synlig form per tilstand. Steg 1 viser enten opplastingen (`CVOpplastingSkjema`, uten CV eller med `?ny=1`) eller den lagrede CV-en (`CVTekstSkjema`), og skjemaet heter alltid `skjema`, så `base.html` er uendret. Løst for 2.4 på samme måte: eksempelknappene A, B og C står i opplastingen i et eget skjema uten felt, der hver knapp sender `POST` til `/eksempel/<par>/` med `formaction`. Skjemaet har ingen feil å vise, så `base.html` er fortsatt uendret.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-2-laste-opp-cv-og-se-teksten.md`
  summary: Appnavnet i topplinjen er en lenke fra story 2.2 og får derfor vanlig lenkefarge og understreking. Gruppa bør se om det skal ha egen stil (UX-DR3).
  evidence: Spec-en for 2.2 sier at det ikke trengs ny CSS. Lenken har klassene `topplinje-navn` og `topplinje-lenke`, så den er minst 44 px høy.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-3-rette-cv-teksten-og-bruke-en-lagret-cv.md`
  summary: Test av at `lagre_cv_tekst` sletter analysen og kjeden også når `Analyse`, `Brev` eller `CVForbedring` har krypterte felt som ikke kan dekrypteres.
  evidence: Funn B5 i gjennomgangen av 2.3. Slettingen bruker `.only("pk")`, men modellene har ingen krypterte felt på branchen ennå, så testen kan ikke vise noe før Epic 3–6 legger dem til.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-4-prove-med-eksempel-a-b-eller-c.md`
  summary: Utløper økten før brukeren trykker en knapp som bare godtar `POST` (`/eksempel/<par>/` fra 2.4, `/cv/tekst/` fra 2.3), sender `login_required` til Logg inn med `next` til den adressen. Etter innlogging gjør nettleseren `GET` dit og får 405.
  evidence: Funn E3 i gjennomgangen av 2.4. Kan løses ett sted, for eksempel ved at Logg inn ignorerer en `next` som ikke godtar `GET`, eller ved at disse viewene sender til Logg inn med `next=/cv/`.

- source_spec: `_bmad-output/implementation-artifacts/spec-2-5-slette-dokumentene-mine.md`
  summary: Testene for at «Slett mine dokumenter» virker med data som ikke kan dekrypteres, dekker bare `CV`. De må utvides sammen med punktet fra 1.4 når `Analyse`, `Brev` og `CVForbedring` får krypterte felt (story 3.1 og 4.x–6.x).
  evidence: `slett_cv` sletter med `.only("pk")`, og `CASCADE` tar resten. `test_slett_cv_virker_nar_cv_en_ikke_kan_dekrypteres` i `dokumenter/tests/test_tjenester.py` og `test_cv_som_ikke_kan_dekrypteres_kan_slettes` i `dokumenter/tests/test_slett_dokumenter.py` lager bare en udekrypterbar CV, fordi de andre modellene ennå ikke har krypterte felt.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-2-lagrede-brev-og-evaluering-av-brevene.md`
  summary: Når `nokkelord.match` finnes (story 3.1), skal `lag_lagrede_svar` lage nøkkelordresultatet med den i stedet for `nokkelord` i fasiten, og brevene lages på nytt hvis `mangler` blir en annen.
  evidence: Ole bestemte 2026-12-07 at `--operasjon brev` bruker `funnet`, `mangler` og `andel` fra fasiten til 3.1 finnes, så brevene kunne lages før sjekkpunktet 10. desember. Hvert brev har listen som ble sendt, i `meta.mangler`, så forskjellen kan sjekkes.
- source_spec: `_bmad-output/implementation-artifacts/spec-5-2-lagrede-brev-og-evaluering-av-brevene.md`
  summary: `mangler` i engelske brev blander gap-analysens engelske kravnavn og de norske nøkkelordene, for eksempel «Driver's licence class B» og «førerkort klasse B» for par A. Story 3.1 og 5.4 bør avgjøre om listen skal slå sammen samme krav på tvers av språk.
  evidence: Funn E2 i gjennomgangen av story 5.2. `samle_mangler` fjerner bare like skrivemåter. Brevene ble riktige, men prompten får samme krav to ganger.

- source_spec: `_bmad-output/implementation-artifacts/spec-6-1-ki-operasjonen-for-cv-forbedringsforslag.md`
  summary: Migreringen for `CVForbedring` (`KryptertJSONFelt`, `OneToOne` til `Analyse` med `CASCADE`) og tjenesten `analyse.tjenester.lag_cv_forbedring(bruker)`, med testen at `falsk_ki(feil=KITidsavbrudd())` ikke lagrer noe, lages i story 6.2. Kriteriene er flyttet fra 6.1 til 6.2 i `epics.md`.
  evidence: Ole bestemte 2026-12-07 at de flyttes, fordi `CV` og `Analyse` ikke har feltene tjenesten trenger (CV-teksten, annonsen, språket og gap-analysen) før story 2.1, 3.3 og 4.2. Story 6.1 lager bare KI-operasjonen, de lagrede svarene og CV-delen av rapporten.
  status: Løst i story 6.2. Migrering 0005 gir `CVForbedring.forslag`, og `lag_cv_forbedring` og testen med `falsk_ki(feil=KITidsavbrudd())` (`test_tidsavbrudd_lagrer_ingenting` i `analyse/tests/test_cv_forbedring.py`) er laget.

- source_spec: `_bmad-output/implementation-artifacts/spec-6-1-ki-operasjonen-for-cv-forbedringsforslag.md`
  summary: Story 6.2 må avgjøre hva steg 3 gjør med et CV-forslag der `del_av_cv` ikke står i CV-teksten: vise det, merke det eller la det være ute.
  evidence: Funn B5 i gjennomgangen av story 6.1. `ClaudeKlient.cv_forbedring` sjekker ikke sitatet, og bare evalueringsrapporten (`ki.evaluering.cv_del`) måler det. I KI-modus kan et oppdiktet sitat derfor komme rett til brukeren.
  status: Løst i story 6.2. Forslaget vises med merknaden `CV_SITAT_IKKE_FUNNET` når `normaliser(del_av_cv)` er tom eller ikke står i CV-teksten (Ole 2026-12-07 og 2026-12-09, issue #97).

- source_spec: `_bmad-output/implementation-artifacts/spec-3-1-finne-og-matche-nokkelord-i-kode.md`
  summary: Testen av `finn_nokkelord` og `match` mot fasiten for eksempelpar A, B og C, lest gjennom `ki.eksempelpar.hent_eksempelpar()` og `les_cv()`, lages når story 4.5 (PR #84) med `Fasit` og `hent_eksempelpar` er flettet (issue #98).
  evidence: Story 3.1 er bygget fra `main`, der `Fasit` og `hent_eksempelpar` ikke finnes, og AD-17 sier at fasiten bare leses gjennom `hent_eksempelpar()` (Oles beslutning 2026-12-07). En prototype av reglene ga fasiten for A, B, C og D.
  status: Løst 2026-12-08. `app/nokkelord/tests/test_fasit.py` kjører `finn_nokkelord` og `match` på A, B og C med `hent_eksempelpar()` og `les_cv()` og sammenligner med `nokkelord` i fasiten.

- source_spec: `_bmad-output/implementation-artifacts/spec-3-2-lime-inn-annonsen-og-velge-sprak-og-nokkelord.md`
  summary: De ønskede nøkkelordene har ingen grense for lengde, verken for hvert ord eller for hele feltet. AD-15 og `kjerne/grenser.py` bør få en grense, og `AnnonseSkjema` bør bruke den.
  evidence: Funn B5/E4 fra gjennomgangen av story 3.2. Nå begrenses feltet bare av `ONSKEDE_NOKKELORD_MAKS` (20 ord) og `DATA_UPLOAD_MAX_MEMORY_SIZE`. Verdien går videre til `finn_nokkelord` og lagres i story 3.3.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-2-lime-inn-annonsen-og-velge-sprak-og-nokkelord.md`
  summary: Tegntelleren i `static/js/tegnteller.js` testes ikke automatisk. Raden «Tegnteller» i `docs/testplan.md` må kjøres for hånd.
  evidence: Funn V1 fra gjennomgangen av story 3.2. Det finnes ingen testløper for JavaScript. Pytest sjekker bare at `<p hidden>` og skriptet står i HTML-en, så telleren kan slutte å virke uten at en test feiler.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-2-lime-inn-annonsen-og-velge-sprak-og-nokkelord.md`
  summary: Lenken «Les mer om personvern» i steg 2 åpnes i samme fane, så en annonse som er limt inn, går tapt. Gruppa bør avgjøre om lenken skal åpnes i en ny fane (med beskjed om det) eller om teksten på Min konto også skal stå i steg 2.
  evidence: Henriks gjennomgang av PR #144 (2026-12-09). Å åpne lenker i en ny fane har ulemper for tilgjengeligheten, så det er en avgjørelse for gruppa, ikke en ren retting.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-3-kjore-analyser-og-se-nokkelordanalysen.md`
  summary: Varselet «Dette erstatter analysen og utkastet du har nå.» i steg 2 er ikke koblet til «Analyser» med `aria-describedby`. `felles/knapperad.html` setter bare `aria-describedby` for KI-ventetiden, så partialen trenger en ny variabel.
  evidence: Henriks gjennomgang av PR #147 (2026-12-09). Varselet står rett over knappen og leses i rekkefølge, så det er en forbedring og ikke en feil.
- source_spec: `_bmad-output/implementation-artifacts/spec-4-2-gap-analyse-i-steg-3-med-lagrede-svar.md`
  summary: Når CV-en byttes eller rettes i en annen fane mens gap-analysen kjører, lagres ingenting, og brukeren sendes til siste steg uten en melding om hvorfor.
  evidence: Funn fra Blind Hunter og Edge Case Hunter i gjennomgangen av story 4.2. Skjer bare med to faner. En melding trenger en ny tekst i EXPERIENCE.md og `kjerne/meldinger.py`.
- source_spec: `_bmad-output/implementation-artifacts/spec-4-2-gap-analyse-i-steg-3-med-lagrede-svar.md`
  summary: En analyse med `ki_status="ikke_i_testmodus"` fra testmodus viser fortsatt testmodus-teksten etter at appen er byttet til KI-modus, uten «Prøv eksempel A» og uten oppfordring om å analysere på nytt.
  evidence: Funn fra Blind Hunter og Edge Case Hunter i gjennomgangen av story 4.2. Skjer bare når nøkkelen legges inn mens en slik analyse finnes. «Analyser» på nytt i steg 2 retter det.

- source_spec: `_bmad-output/implementation-artifacts/spec-6-2-vise-cv-forslagene-i-steg-3.md`
  summary: Byttes analysen ut mens KI-kallet for CV-forslagene går (ny analyse eller ny CV-tekst i en annen fane), forkastes forslagene, og brukeren sendes til siste steg uten noen beskjed.
  evidence: Funn i gjennomgangen av 6.2 (Blind Hunter og Edge Case Hunter). Sjeldent (to faner), og samme tilfelle ble utsatt i 4.2. En melding trenger ny tekst i `kjerne/meldinger.py` som gruppa må godkjenne (Ole 2026-12-09).

- source_spec: `_bmad-output/implementation-artifacts/spec-6-2-vise-cv-forslagene-i-steg-3.md`
  summary: En analyse med `ki_status="ikke_i_testmodus"` fra testmodus skjuler knappen for CV-forslag også etter at appen er byttet til KI-modus.
  evidence: Funn i gjennomgangen av 6.2 (Edge Case Hunter). Skjer bare når appen byttes fra testmodus til KI-modus med en analyse fra før. Samme rot som punktet fra 4.2 om testmodus-teksten i KI-modus. Brukeren kan kjøre «Analyser» på nytt (Ole 2026-12-09).

- source_spec: `_bmad-output/implementation-artifacts/spec-6-2-vise-cv-forslagene-i-steg-3.md`
  summary: Ingen test sjekker `Cache-Control: no-store` (`never_cache`) på viewene i `analyse`, også `cv_forbedring` fra 6.2.
  evidence: Funn i gjennomgangen av 6.2 (Verification Gap). Heller ikke `resultat`, `brev` eller `annonse` har en slik test, så det passer som én felles test for hele `analyse`-appen (Ole 2026-12-09).

- source_spec: `_bmad-output/implementation-artifacts/spec-4-6-ki-forklaring-av-nokkelordanalysen-ki-laget.md`
  summary: Appdelen av story 4.6 (migrering med forklaringsfeltet og `ki_status="forklaring_feilet"`, forklaringen som tredje steg i `kjor_analyse`, `<details>` i steg 3, «Prøv forklaringen igjen» på `/resultat/forklaring/` og merknaden om egne nøkkelord i testmodus) bygges i en egen spec etter KI-laget.
  evidence: Ole delte 4.6 i to 2026-12-09, fordi KI-laget (`ClaudeKlient`, prompten, lagrede svar og rapporten) og appen er to leveranser, og fristen for nye funksjoner er 10. desember. Appen kan ikke leveres før KI-laget. Gruppa avgjør om 4.6 kuttes (nødplanen, kutt 3).
  status: Løst i spec-en for 4.6 del 2 (`spec-4-6-ki-forklaring-av-nokkelordanalysen-appen.md`). Migrering 0006 gir `Analyse.forklaring` og `forklaring_feilet`, `kjor_analyse` kjører forklaringen som tredje steg, og steg 3 har `<details>`, merknaden og «Prøv forklaringen igjen» på `/resultat/forklaring/` (`analyse/tests/test_forklaring.py`).

- source_spec: `_bmad-output/implementation-artifacts/spec-4-6-ki-forklaring-av-nokkelordanalysen-ki-laget.md`
  summary: Ingen test sjekker at feilmeldingen i en hel kjøring av `lag_lagrede_svar` teller kallene fra de tidligere operasjonene når `brev`, `cv_forbedring` eller `nokkelord_forklaring` feiler.
  evidence: Testene for KI-feil kjører én operasjon om gangen, så `tidligere` er tom. Sender en operasjon bare sine egne kall til `_ki_feil`, består alle testene, men meldingen sier for lite om hva som er betalt (NFR-9). Én felles test med `brevklient` og en feil i siste operasjon dekker alle tre. Funnet i gjennomgangen av 4.6 del 1, utsatt av Ole 2026-12-09.

- source_spec: `_bmad-output/implementation-artifacts/spec-4-6-ki-forklaring-av-nokkelordanalysen-appen.md`
  summary: Merknaden «KI-forklaringen gjelder ikke dine egne nøkkelord i testmodus.» avgjøres med `er_testmodus()` når steg 3 vises, ikke når analysen ble laget. Byttes appen fra testmodus til KI-modus, forsvinner merknaden fra en lagret forklaring, og byttes den andre veien, står den på en ekte KI-forklaring.
  evidence: Funn i gjennomgangen av 4.6 del 2 (Blind Hunter og Edge Case Hunter). Skjer bare når modusen byttes mens en analyse med ønskede nøkkelord finnes. Samme type som punktene fra 4.2 og 6.2 om en analyse fra testmodus i KI-modus. En retting krever at modusen lagres på `Analyse` (nytt felt og migrering). Utsatt av Ole 2026-12-09.

- source_spec: `_bmad-output/implementation-artifacts/spec-4-2-gap-analyse-i-steg-3-med-lagrede-svar.md`
  summary: Uten JavaScript kan «Analyser» trykkes to ganger. Det første trykket lagrer analysen, mens det andre får «Du har allerede en forespørsel som jobber» (status 200), så brukeren tror at analysen feilet.
  evidence: Haakons gjennomgang av PR #154 (2026-12-09). Med JavaScript stopper `skjema.js` det andre trykket. Uten JavaScript trengs en egen løsning, for eksempel å sende til steg 3 når en analyse ble lagret de siste sekundene. Ole valgte å utsette det.

- source_spec: `_bmad-output/implementation-artifacts/spec-gh-142-kopier-skjermleser.md`
  summary: Det er ikke bekreftet at VoiceOver bruker `aria-live="assertive"` når attributtet endres på et område som allerede finnes (medium, ikke bekreftet).
  evidence: Funn B1/E3 i gjennomgangen av issue #142. Noen skjermlesere leser nivået bare når området registreres. Prøven med VoiceOver i Chrome avgjør det. Virker det ikke, er alternativet et eget område med `assertive` fra start, og da må Henrik endre beslutningen.
  status: Bekreftet 2026-12-09. Verken `assertive` eller et eget område med `role="alert"` avbrøt VoiceOver i Chrome. Henrik godtok at meldingen leses etter brevet.

- source_spec: `_bmad-output/implementation-artifacts/spec-gh-142-kopier-skjermleser.md`
  summary: Det er ikke bekreftet at 50 ms er nok til at meldingen om Ctrl+C avbryter opplesningen av feltet etter `felt.focus()` (medium, ikke bekreftet).
  evidence: Funn B2 i gjennomgangen av issue #142. Prøven med VoiceOver i Chrome med nektet utklippstavle avgjør det.
  status: Bekreftet 2026-12-09. Med 50 ms ble meldingen ikke lest. Et sekunds pause (`VENT_ETTER_FOKUS_MS`) virket med et kort testbrev på to avsnitt. Med et ekte brev på fem avsnitt leste VoiceOver i Chrome bare første avsnitt og aldri meldingen (prøvd på `main` 2026-12-10). Henrik godtok det som et kjent avvik samme dag, se raden «Skjermleser» under story 7.1 i `docs/testplan.md`.

- source_spec: `_bmad-output/implementation-artifacts/spec-gh-142-kopier-skjermleser.md`
  summary: Det er ikke bekreftet at VoiceOver skiller «Kopiert!» fra «Kopiert!» med ` ` på slutten (medium, ikke bekreftet).
  evidence: Funn E2 i gjennomgangen av issue #142. En skjermleser kan fjerne mellomrom på slutten når den sammenligner tekst. Prøven med to trykk rett etter hverandre avgjør det.
  status: Avkreftet 2026-12-09. VoiceOver leste «Kopiert!» ved to trykk rett etter hverandre.

- source_spec: `_bmad-output/implementation-artifacts/spec-gh-142-kopier-skjermleser.md`
  summary: Testene av rettingen i `kopier.js` leser bare kildekoden og kjører ikke skriptet, så de sier ingenting om hva nettleseren gjør.
  evidence: Funn V i gjennomgangen av issue #142. Spec-en og story 7.1 har ingen testløper for JavaScript (AD-15). Det som avgjør, er raden «Skjermleser» i `docs/testplan.md`, prøvd for hånd.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-4-be-om-soknad-i-steg-3.md`
  summary: KI-feil logges ikke noe sted, så gruppa ser ikke i KI-modus om «Vi fikk ikke svar fra KI-tjenesten» kom av tidsavbrudd, utilgjengelig tjeneste eller ugyldig svar.
  evidence: Funn B9 i gjennomgangen av story 5.4. `ki_feil_til_bruker_feil` gjør tre feiltyper om til `KI_FEILET`, og `ClaudeKlient` logger ingenting (AD-10). Det bør avgjøres for alle KI-operasjonene (4.2, 5.4, 6.2) samtidig, for eksempel å logge bare navnet på unntaksklassen.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-8-kjerneflyten-fra-start-til-slutt-i-testmodus.md`
  summary: Når story 4.2 (#154) er flettet, skal begge testene i `app/analyse/tests/test_kjerneflyt.py` også sjekke gap-analysen i steg 3 mot `gap_analyse__nb.json` og fasiten for eksempel A (krav som matcher og mangler), og raden «SM-1 i KI-modus» i `docs/testplan.md` kjøres med API-nøkkelen. Samtidig oppdateres «Prøv kjerneflyten» i README (også setningen «Gap-analysen i steg 3 kommer med story 4.2»), så den sier hva sensor ser av gap-analysen i steg 3, og raden «Flyten i nettleseren etter README» i `docs/testplan.md` får det samme i «Forventet».
  evidence: Beslutning i spec-en for 5.8 (Henrik, 2026-12-09). `_gap_analyse` gir en tom `GapAnalyse(krav=[])` til 4.2 er flettet, så testene sjekker bare nøkkelordene i steg 3 og brevet i steg 4. Issue #167.
  status: Delvis løst i issue #167 (`spec-gh-167-gap-analyse-i-kjerneflyten.md`). Begge testene i `test_kjerneflyt.py` sjekker gap-analysen i steg 3 mot `gap_analyse__nb.json` og fasiten, og «Prøv kjerneflyten» i README og raden «Flyten i nettleseren etter README» i `docs/testplan.md` beskriver den. Bare raden «SM-1 i KI-modus» gjenstår, og den kjøres av Henrik med API-nøkkelen. Oppdatert 2026-12-10: Raden «SM-1 i KI-modus» er kjørt (#181), så punktet er løst.

- source_spec: `_bmad-output/implementation-artifacts/spec-5-8-kjerneflyten-fra-start-til-slutt-i-testmodus.md`
  summary: Raden «Tilbakeknappen» under story 5.7 i `docs/testplan.md` sier fortsatt «(`/analyse/`, 404 til Epic 3)», men steg 2 finnes nå.
  evidence: Funn B10/E6 i gjennomgangen av story 5.8. Raden fantes før 5.8 (`820c599`) og hører til 5.7.
  status: Løst 2026-12-10 (issue #188). «Forventet» i raden sier nå steg 2 på `/analyse/`, og «Oppsett» for 5.7 lager brevet i appen.
