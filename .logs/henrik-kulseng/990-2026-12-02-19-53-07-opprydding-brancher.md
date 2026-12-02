# Opprydding i brancher

## 2026-12-02 kl. 19:53 — Henrik Kulseng

### Oppgave
Henrik hadde mange brancher og ville vite hvilke som kunne slettes, og hvilke PR-er som var klare til fletting. Da #57 og #62 var flettet, ba han Claude rydde opp og rette det som gikk galt.

### Plan
- Gå gjennom lokale brancher, brancher på GitHub og PR-er (`git branch --merged`, `gh pr list/view`).
- Anbefale en rekkefølge: #57 først, slette 0.1-branchen, deretter #62 og #65, som bygger på #57.
- Etter flettingen: se om story 0.3 kom inn i `main`, rette base for #65 og slette de flettede branchene.

### Resultat
- **#62 havnet ikke i `main`.** #62 ble flettet 29 sekunder etter #57, før `feature/story-0-1-testmodus` var slettet. Da gikk story 0.3 inn i 0.1-branchen i stedet for i `main`. De 9 commitene for 0.3 manglet i `main`.
- **Ny PR #68** (`feature/story-0-3-sideramme` → `main`) med de samme commitene som Haakon godkjente i #62.
- **#65 flyttet til `main`** med `gh pr edit 65 --base main`. Diffen er de samme 8 filene som før.
- En prøvefletting med `git merge-tree` viser at #68 og #65 hver for seg kan flettes inn i `main` uten konflikt. Den som flettes sist, får en liten konflikt i `sprint-status.yaml` og `docs/ki-logg/README.md`. Dette står i #68.
- **Slettet lokalt:** `feature/story-0-1-testmodus`, `docs/forhandssjekk-versjoner`, `docs/arkitektur-ux-ferdig`, `docs/ux` og `docs/arkitektur`. Den siste hadde én commit som aldri kom inn i `main`, en linje i den gamle `issues.md`, men `main` har en nyere versjon av fila.
- **Slettet på GitHub:** `feature/story-0-1-testmodus` (etter at #65 var flyttet), `docs/api-konto`, `docs/epics-og-stories`, `docs/evaluering-pastander`, `docs/forhandssjekk-versjoner`, `docs/status-etter-epics`, `feature/prompt-utkast` og `fix/ki-logg-pr33`. Alle var flettet inn i `main`.
- **Ingen kjøringer i GitHub Actions:** `gh run list` er tom, og #65 har ingen sjekker. Ført som Issue #69.
- Ingen filer i repoet er endret utenom denne loggen, så økten har ikke noe KI-logginnlegg.

### Åpne punkter
- Issue #69

## 2026-12-02 kl. 19:55 — Henrik Kulseng

### Oppgave
Henrik ba Claude finne ut hvorfor GitHub Actions ikke kjører (Issue #69).

### Plan
- Sjekke tilgangen til `gh`, kjøringer, workflows og check-suites for den siste commiten i #65.
- Sjekke at `tester.yml` er gyldig YAML.
- Sammenligne med andre repoer i organisasjonen, og finne hvem som har admin-tilgang.

### Resultat
- `tester.yml` er gyldig, og `gh`-tokenet har `workflow`-tilgang.
- Repoet har 0 kjøringer og 0 registrerte workflows. Den siste commiten i #65 har bare en sjekk fra Vercel og ingen fra GitHub Actions.
- Andre repoer i organisasjonen har kjøringer. **Konklusjon:** Actions er slått av for dette repoet, enten i repoets egne innstillinger eller i organisasjonens regler. Hvilken av dem kan ikke sjekkes uten admin-tilgang.
- Gruppa har bare `write`. Det er bare faglærerne som har admin-tilgang og kan slå på Actions.
- Funnene og fremgangsmåten etter at Actions er slått på, står som kommentar på Issue #69.

### Åpne punkter
- Issue #69 (be faglærer slå på Actions)
