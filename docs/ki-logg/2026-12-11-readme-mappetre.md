# README: doble linjer i mappetreet (issue #191)

| | |
|---|---|
| **Dato** | 2026-12-11 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | Pull request for branchen `docs/191-readme-mappetre` |

## Mål

Rette feilen Henrik fant i issue #191: under `app/` i «Mappestruktur» i README sto `eksport/`, `ki/`, `nokkelord/` og `testdata/` to ganger, med ulike beskrivelser.

## Viktigste prompts

Ole ba Claude rydde i de åpne issuene før innleveringen. Claude foreslo å rette #191 før 15. desember, fordi README og ryddighet teller i vurderingen, og Ole svarte «ja».

## Hva KI gjorde

- Sammenlignet de to settene med linjer mot mappene i `app/`. De nyeste linjene nevner `testmodus_klient.py`, `claude_klient.py`, `evaluering.py`, `treff.py`, `management/commands/` og `svar/`, som finnes. De eldste beskrev appen slik den var tidlig i byggingen.
- Fjernet de fem eldste linjene (`ki/`, `ki/prompter/`, `nokkelord/`, `testdata/` med `└──` midt i treet, og den doble `eksport/fonter/`). `eksport/` med `fonter/` under står igjen én gang.

## Våre vurderinger og korrigeringer

Jeg synes det var bra at vi oppdaget og rettet feilen i README-en da vi ryddet opp i issuene. Fire av mappene var oppført to ganger, noe som kunne skape forvirring for Bård når han skulle sette seg inn i prosjektstrukturen og teste applikasjonen. README-en er viktig fordi den gir sensor en oversikt over prosjektet og gjør det enklere å forstå hvordan det er organisert. Dette viser at også små feil i dokumentasjonen bør rettes, siden de kan påvirke hvor enkelt det er for andre å forstå og vurdere prosjektet.

## Resultat

- Mappetreet i README har hver mappe under `app/` bare én gang.
- Issue #191 lukkes når pull requesten er flettet.
