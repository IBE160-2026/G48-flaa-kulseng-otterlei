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
