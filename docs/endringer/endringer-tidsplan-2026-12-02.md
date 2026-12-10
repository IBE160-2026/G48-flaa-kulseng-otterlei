# Ny tidsplan og kutt av brevoppsettet etter sjekkpunktet 2. desember

| | |
|---|---|
| **Gruppe** | G48 – Gutta krutt |
| **Dato** | 2026-12-02 |
| **Grunnlag** | Nødplanen i [PRD §8.1](../../_bmad-output/planning-artifacts/prd/prd.md) og [issue #59](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/issues/59) |
| **Status** | Foreslått av Henrik og godtatt av Haakon i issue #59. Ole bekreftet i issue #59 og i pull request #66. Sjekkpunktet og eieren av Epic 1 er endret etterpå (se [Endret etter 2. desember](#endret-etter-2-desember)). |

Dette dokumentet forklarer hva som er endret i planen etter sjekkpunktet 2. desember, og hvorfor. Nødplanen i PRD §8.1 sier at et kutt skal begrunnes her, og at PRD-en skal oppdateres.

## Kort oppsummert

1. **Sjekkpunktet holdt ikke.** P1–P5 (Epic 0–5) skulle være ferdige og testet 2. desember. Da var 1 av 36 stories bygget (story 0.1, PR #57), og 0.2 og 0.3 var under arbeid.
2. **Kutt 1 er tatt:** Brevoppsettet med dato og avsender i PDF-en (story 7.4) bygges ikke. Søknadsbrevet eksporteres som vanlig PDF.
3. **Nytt sjekkpunkt ~~8. desember~~ 10. desember:** Kjerneflyten (SM-1) skal gå i testmodus. Gjør den ikke det, kuttes også (2) CV-forbedringsforslag (P6) og (3) KI-forklaringen av nøkkelordene.
4. ~~**Ny fordeling:** Henrik tar Epic 1 (konto og innlogging) fra Haakon, så storyene fordeles jevnere.~~ Haakon bygde Epic 1 likevel (se under).

## Endringer, punkt for punkt

### Kutt 1: brevoppsettet i PDF-en (story 7.4)

| Før | Etter | Hvem bestemte |
|---|---|---|
| **FR-23:** PDF-en av søknadsbrevet har dato og avsender øverst. Avsenderen er navn, og eventuelt e-post og telefon, som brukeren skriver inn før eksporten. | Søknadsbrevet eksporteres som vanlig PDF uten dato og avsender, slik nødplanen beskriver. Markdown-eksporten og brevforslagene endres ikke. | Henrik foreslo, Haakon godtok (issue #59). Rekkefølgen står i nødplanen fra PR #14. |
| **SM-7:** PDF-en av søknadsbrevet har dato og avsender. | SM-7 krever hele brevet med riktige æ, ø og å i Markdown og PDF, uten dato og avsender. | Følger av kuttet |
| **Story 7.4** i epics og sprintstatus | Står med «Kuttet 2026-12-02» og bygges ikke. Status i sprintstatusen er fortsatt `backlog`, med en kommentar. | Følger av kuttet |
| **UX «Last ned»** (`EXPERIENCE.md`) og **AD-13**: avsenderfeltene og brevoppsettet | Avsenderfeltene og brevoppsettet faller bort. Steg 4 har bare knappene «Last ned PDF» og «Last ned Markdown», som ved kun forslag. | Følger av kuttet |

**Hvorfor:** Nødplanen setter brevoppsettet først i kuttrekkefølgen, fordi det tar mye tid og gir lite. Det krever egne avsenderfelt, validering, månedsnavn på to språk og tester for at avsenderen aldri lagres (FR-23, AD-10). Selve eksporten til PDF og Markdown (story 7.2 og 7.3) beholdes, så brukeren kan fortsatt ta med seg brevet.

**Følger for andre:** Ole sin PR #51 og issue #46 gjelder testene for avsenderen i story 7.4. De er ikke lenger nødvendige så lenge kuttet står.

### Nytt sjekkpunkt ~~8. desember~~ 10. desember

| Før | Etter | Hvem bestemte |
|---|---|---|
| Ett sjekkpunkt, 2. desember | Nytt sjekkpunkt **8. desember**: SM-1 skal gå i testmodus. Holder det ikke, kuttes (2) P6 og (3) KI-forklaringen, i den rekkefølgen nødplanen sier. | Henrik foreslo, Haakon godtok (issue #59) |

**Hvorfor:** Fristen for nye funksjoner er fortsatt 10. desember. Et sjekkpunkt to dager før gir tid til å kutte før det er for sent, uten å gi opp P6 og KI-forklaringen nå.

### Fordelingen av Epic 1

| Før | Etter | Hvem bestemte |
|---|---|---|
| Haakon eide Epic 1–3 (12 stories), Ole 8 og Henrik 6 | Henrik tar Epic 1 (4 stories) og issue #60. Haakon har 0.4 og Epic 2–3. | Henrik foreslo, Haakon godtok (issue #59) |

**Hvorfor:** Fordelingen var skjev, og Epic 1–5 skal bygges samtidig fra 4. desember.

### Andre avtaler (issue #59)

- Epic 0 skal være flettet innen 4. desember. Henrik tar 0.2 og 0.3, og Haakon tar 0.4.
- Pull requests ses over samme dag, helst innen noen timer. Én godkjenning holder.
- Ingen nye funksjoner fra 10. desember (uendret).

## Endret etter 2. desember

| Hva | Før | Etter | Hvem bestemte |
|---|---|---|---|
| Sjekkpunktet | 8. desember | **10. desember**, samme dag som fristen for nye funksjoner | Ole foreslo i issue #59 2026-12-07. Haakon hadde sagt seg enig i en ny dato samme dag. |
| Eieren av Epic 1 | Henrik | Haakon. Haakon bygde story 1.1–1.4 7. desember (PR #100–#104), og issue #60 ble løst i #100 og #101. | Henrik og Haakon, muntlig |

Teksten over er beholdt med gjennomstreking, så det synes hva som ble avtalt 2. desember.

## Dokumenter som er oppdatert

- [PRD](../../_bmad-output/planning-artifacts/prd/prd.md): FR-23, SM-7 og en statuslinje under nødplanen i §8.1
- [epics.md](../../_bmad-output/planning-artifacts/epics/epics-G48-flaa-kulseng-otterlei-2026-11-19/epics.md): eieren av Epic 1, beskrivelsen av Epic 7 og story 7.4
- [sprint-status.yaml](../../_bmad-output/implementation-artifacts/sprint-status.yaml): kommentar ved story 7.4
- [EXPERIENCE.md](../../_bmad-output/planning-artifacts/ux-designs/ux-G48-flaa-kulseng-otterlei-2026-11-12/EXPERIENCE.md): «Last ned» i steg 4, avsenderfeltene i personvernteksten, sensorens gjennomgang og kuttlisten
- [Arkitekturen](../../_bmad-output/planning-artifacts/architecture/architecture-G48-flaa-kulseng-otterlei-2026-11-03/ARCHITECTURE-SPINE.md): AD-5, AD-10, AD-13, `AVSENDER_MAKS` i AD-15 og loggingen i konvensjonene
- [PRD-addendum](../../_bmad-output/planning-artifacts/prd/addendum.md): PDF-biblioteket og avsenderen i «Til UX»
- [docs/arbeidsfordeling.md](../arbeidsfordeling.md): eierne av epicene og ukeplanen

**Lagt til 2026-12-10 (issue #121):** UX-DR36 i epics.md og «Skjema» under Accessibility Floor i EXPERIENCE.md sa fortsatt at feltene for navn og telefon skal ha `autocomplete`. De feltene var avsenderfeltene som falt bort med kuttet, så nå nevnes bare e-post og passord.
