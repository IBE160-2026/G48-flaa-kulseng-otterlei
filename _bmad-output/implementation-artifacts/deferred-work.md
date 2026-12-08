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

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-registrere-konto.md`
  summary: Story 1.2 trekker ut feltmarkeringen (etikett, felt, hjelpetekst og feilblokken `<auto_id>_error`) til `templates/felles/felt.html` og bruker den både i innloggingen og i `kontoer/registrer.html`.
  evidence: Funn B3 i gjennomgang 1 av 1.1: markeringen er kopiert tre ganger i `registrer.html`, og id-ene må stemme med `aria-describedby` fra Django. Innloggingen er det andre skjemaet.
  status: Løst i story 1.2. `templates/felles/felt.html` brukes for E-post og Passord i både `kontoer/registrer.html` og `kontoer/logg_inn.html`. Avkrysningen har sin egen markering.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-registrere-konto.md`
  summary: Story 1.2 setter `LOGIN_URL`, som story 2.2 regner med (`/logg-inn/`). Til da gir `/min-konto/` uten innlogging 404 på Djangos standardadresse `/accounts/login/`.
  evidence: Funn E2/B11 i gjennomgang 1 av 1.1 ble avvist fordi `LOGIN_URL` hører til 1.2. KI-loggen for 1.1 sier at 2.2 bygges med `LOGIN_URL = "/logg-inn/"`.
  status: Løst i story 1.2. `LOGIN_URL = "kontoer:logg_inn"` (som gir `/logg-inn/`), `LOGIN_REDIRECT_URL = "kontoer:min_konto"` og `LOGOUT_REDIRECT_URL = "kontoer:logg_inn"` står i `config/settings.py`. Story 2.2 endrer `LOGIN_REDIRECT_URL` til `/`.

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
