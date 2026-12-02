# Utsatt arbeid

Funn fra bmad-build som hører til en senere story.

- source_spec: `_bmad-output/implementation-artifacts/spec-0-1-appen-starter-i-testmodus.md`
  summary: Story 0.4 bør sjekke at `KRYPTERINGSNOKKEL` er en gyldig Fernet-nøkkel ved oppstart, og stoppe appen med samme hjelpemelding som når nøkkelen mangler.
  evidence: I story 0.1 sjekker `config/settings.py` bare at nøkkelen ikke er tom. En avkortet nøkkel lar appen starte, og første kryptering feiler med en uforståelig Fernet-feil (gjennomgang 1, funn B5 og E5).
