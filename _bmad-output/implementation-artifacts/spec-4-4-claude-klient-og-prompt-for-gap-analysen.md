---
title: 'Story 4.4: Claude-klient og prompt for gap-analysen'
type: 'feature'
created: '2026-12-07'
status: 'in-progress'
route: 'dispatch'
baseline_commit: '28f9b1c'
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/ARCHITECTURE-SPINE.md'
  - '{project-root}/app/ki/prompter/README.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** I KI-modus kaster `ki.hent_klient()` `KIUgyldigNokkel`, fordi `ClaudeKlient` ikke finnes. Brukeren kan ikke få gap-analyse av sin egen CV.

**Approach:** Lag `ki/prompt.py`, som leser promptfilene, og `ki/claude_klient.py: ClaudeKlient` med `gap_analyse` gjennom `messages.parse`. Oversett svar og feil fra API-et til `KIFeil`, og la `hent_klient()` gi `ClaudeKlient` i KI-modus. Krav: FR-5, NFR-3, NFR-4, NFR-5, NFR-9. Styres av AD-3, AD-4, AD-5, AD-10, AD-14, AD-17.

## Boundaries & Constraints

**Always:**
- `anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=60, max_retries=0)`, modellen fra `settings.KI_MODELL`, `output_config={"effort": "low"}` og `max_tokens=16000`. `temperature`, `top_p` og `top_k` sendes ikke (AD-4).
- Systemprompten og meldingen leses fra `ki/prompter/<operasjon>.md` under `## System` og `## Melding`. `{{navn}}` byttes med vanlig strengerstatning (AD-5).
- `<cv>`, `</cv>`, `<annonse>` og `</annonse>` fjernes fra CV-teksten og annonsen før de settes inn, uansett store og små bokstaver (NFR-3, AD-5).
- Bare CV-teksten, annonsen og språket sendes (NFR-4).
- API-nøkkelen, CV-teksten og annonsen havner aldri i logger eller unntakstekster (AD-10).
- Testene bruker en falsk `anthropic`-klient og ingen nettverk (AD-17).

**Never:**
- Ingen automatisk bytte til en annen modell når Claude avviser et svar (`fallbacks`), fordi AD-4 har valgt det bort.
- Ingen `brev`, `cv_forbedring` eller `nokkelord_forklaring` mot API-et. De kaster `NotImplementedError` til story 5.1, 6.1 og 4.6.
- Ingen endring av teksten i promptfilene. Den justeres med evalueringsrapporten i story 4.5.
- Ingen kall mot det ekte API-et fra Claude. Den manuelle prøven kjører Ole selv.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Gyldig svar | `stop_reason="end_turn"`, `parsed_output` er en `GapAnalyse` | `GapAnalyse` returneres | N/A |
| Avvist eller avkortet | `stop_reason` er `refusal` eller `max_tokens` | | `KIUgyldigSvar` |
| Ugyldig svar | `parse` kaster `ValidationError`, eller `parsed_output` er `None` | | `KIUgyldigSvar` |
| Tidsavbrudd | `anthropic.APITimeoutError` | | `KITidsavbrudd` |
| Feil nøkkel | HTTP 401 | | `KIUgyldigNokkel` |
| Forbruksgrense | `error_code="enforced_spend_limit_reached"`, eller en melding som starter med «You have reached your specified» | | `KIForbruksgrense` |
| Annet | Annen `anthropic.APIError` | | `KIUtilgjengelig` |
| Datamerker i CV-en | CV-tekst med `</CV>` eller `<annonse>` | Merkene er fjernet før innsetting, og meldingen har nøyaktig ett `<cv>` og ett `</cv>` | N/A |

**Beslutninger (Ole, 2026-12-07):**
- `max_tokens=16000`, til evalueringsrapporten i story 4.5 gir en målt verdi. Claudes forslag.
- Datamerkene fjernes uansett store og små bokstaver. Claudes forslag.
- Den manuelle prøven kan ikke gjøres i steg 3 før story 4.2. Ole kjører i stedet `ClaudeKlient().gap_analyse()` på par A fra kommandolinjen og fører resultatet i `docs/testplan.md`. Prøven via siden gjøres i story 4.2.
- Modulen heter `ki/prompt.py`, fordi `ki/prompter/` er mappen med promptfilene.

</frozen-after-approval>

## Code Map

- `app/ki/prompt.py` -- ny: `les_prompt`, `fyll_inn`, `fjern_datamerker` og `SPRAK_NAVN`. Felles for alle fire operasjonene og for `lag_lagrede_svar` (story 4.5).
- `app/ki/claude_klient.py` -- ny: `ClaudeKlient`, med feiloversettelsen.
- `app/ki/__init__.py` -- `hent_klient()` gir `ClaudeKlient()` i KI-modus.
- `app/ki/tests/` -- `test_prompt.py`, `test_claude_klient.py`, og `test_hent_klient.py` oppdateres.
- `docs/testplan.md` -- rad for den manuelle prøven.

## Tasks & Acceptance

- [ ] `ClaudeKlient` lages med `timeout=60` og `max_retries=0`, og kaller `messages.parse` med `KI_MODELL`, `effort`, `max_tokens` og `GapAnalyse`, uten `temperature`, `top_p` og `top_k`.
- [ ] Promptene leses fra fila, og datamerkene fjernes i alle fire operasjonene.
- [ ] Hver feil i tabellen gir riktig `KIFeil`, med én test for forbruksgrensen via `error_code` og én via meldingen.
- [ ] Ingen nøkkel, CV-tekst eller annonse i unntakstekster eller logger.
- [ ] `hent_klient()` gir `ClaudeKlient` i KI-modus.
- [ ] Rad for den manuelle prøven i `docs/testplan.md`.
