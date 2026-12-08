# Rettinger i tidsplanen og kuttet etter gjennomgangen av #66

| | |
|---|---|
| **Dato** | 2026-12-08 |
| **Hvem** | Henrik |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `2502e82`, `fe61cd4`, `2222ac9` i [PR #66](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/66) |

## Mål

Gjøre de rettingene i #66 som Haakon og Ole ba om, så PR-en kan flettes:

- Haakon (godkjenningen 2026-12-04): Kuttet av brevoppsettet var ikke ført gjennom i arkitekturen, `epics.md`, `EXPERIENCE.md` og `prd/addendum.md`.
- Ole (kommentar i #66): Sjekkpunktet skal være 10. desember, ikke 8.

## Viktigste prompts

- «ta rettingene i #66»
- Henriks svar på to spørsmål fra Claude: at byttet av Epic 1 tilbake til Haakon var «avtalt muntlig», og at datoen skal vise begge («Vis begge»).

## Hva KI gjorde

- Flettet `main` inn i branchen. Konfliktene i `sprint-status.yaml` og KI-loggtabellen ble løst ved å ta statusene fra `main` og beholde radene fra begge sider.
- Gikk gjennom stedene Haakon listet, og søkte etter «avsender» og «brevoppsett» i planleggingsdokumentene. Strøk over teksten om avsender og brevoppsett i AD-5, AD-10, AD-13, AD-15 (`AVSENDER_MAKS`) og loggingen i arkitekturen, i sammendraget av FR-23 og AD-15 i `epics.md`, på fire steder i `EXPERIENCE.md` og på to steder i `prd/addendum.md`. To av stedene var ikke på listen fra Haakon: loggingen i arkitekturen og kuttlisten i `EXPERIENCE.md`.
- La merke til at planen sier at Henrik tar Epic 1, mens Haakon bygde 1.1–1.4 (PR #100–#104). Claude fant ingen begrunnelse i issues, PR-er eller KI-loggen, og spurte Henrik i stedet for å gjette.
- Spurte om 8. desember skulle byttes ut eller strekes over. 8. desember ble avtalt 2. desember, og 10. desember kom først 7. desember.
- Rettet datoen og eieren av Epic 1 i `docs/arbeidsfordeling.md`, `docs/endringer/endringer-tidsplan-2026-12-02.md`, PRD §8.1 og `epics.md`, og la til en tabell «Endret etter 2. desember» i endringsdokumentet.

## Våre vurderinger og korrigeringer

- **Epic 1:** Henrik og Haakon ble muntlig enige om at Haakon likevel bygger Epic 1. Det står slik i dokumentene, uten noen annen begrunnelse.
- **Datoen:** Henrik valgte Claudes forslag om å stryke over 8. desember og skrive 10. desember ved siden av, i stedet for bare å bytte datoen slik Ole skrev. Da synes det at planen ble endret to ganger.
- Beslutningslogger, gjennomganger og valideringsrapporter er ikke endret, slik Haakon foreslo, fordi de viser hva planen var da.

## Resultat

- Kuttet av brevoppsettet er ført gjennom i alle planleggingsdokumentene.
- Sjekkpunktet står som 10. desember, og Haakon står som eier av Epic 1.
- Gjenstår: Ole flytter story 3.1 fra Haakon til seg i #59. Det føres inn i `docs/arbeidsfordeling.md` når Haakon har bekreftet, slik Ole skrev.
