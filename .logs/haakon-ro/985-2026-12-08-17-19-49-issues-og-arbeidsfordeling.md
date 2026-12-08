# Issues og arbeidsfordelingen for Epic 3

## 2026-12-08 kl. 17:19 — HaakonRO

### Oppgave
Haakon spurte hvilke issues som kan lukkes. Han ba Claude om å:
- lukke #49
- bekrefte i #59 at Ole tar 3.1
- svare Henrik i #110 om `siste_steg`
- oppdatere `docs/arbeidsfordeling.md`

### Plan
- Gå gjennom de åpne issuene og sjekke betingelsene for å lukke dem.
- Kommentere i #49, #59 og #110, og oppdatere arbeidsfordelingen på en egen branch.

### Resultat
- **#49:** lukket. PR #50 er godkjent av Henrik og Haakon og flettet.
- **#59:** Haakon bekrefter at Ole tar 3.1, og at Haakon tar 3.2 og 3.3. `docs/arbeidsfordeling.md` er oppdatert i denne PR-en.
- **#110:**
  - Haakon er enig med Henrik.
  - #111 (5.3) flettes før #123 (2.2). Deretter flettes `main` inn i #123, og Henriks `siste_steg` beholdes, mens kopien fra 2.2 fjernes.
  - 3.3 bygger på migreringen `0002_brev_og_sprak`.
  - «Vil du bruke …?» kommer i 2.3.
- **#39** kan trolig lukkes, men den er Oles issue og ble ikke lukket.

### Åpne punkter
- Issue #125 (fra #110): #111 flettes før #123, og #123 tilpasses Henriks `siste_steg`.
