# Manuelle sjekker for story 0.3, 1.1, 1.2 og 1.3 (issue #161)

| | |
|---|---|
| **Dato** | 2026-12-11 |
| **Hvem** | Ole |
| **Verktøy** | Claude Code (Claude Opus 5.5) |
| **Commits / PR** | `008f5fa`, `babefd2` og `f368892` (testplanen) og `a3cf357` (denne loggen), på branchen `test/manuelle-sjekker-epic1`, [PR #195](https://github.com/IBE160-2026/G48-flaa-kulseng-otterlei/pull/195) |

## Mål

Kjøre de fem radene i `docs/testplan.md` som sto som «ikke kjørt» uten eier i story 0.3 (1 rad), 1.1 (1), 1.2 (1) og 1.3 (2). To av dem er radene fra #106 som issue #161 følger med på: «Logg inn i to faner» og «Overskriftene i Min konto».

## Viktigste prompts

1. Ole ga Claude oppgaven: finn radene, lag en branch i en egen worktree, og gå gjennom radene én om gangen. Claude sier hva som skal gjøres i nettleseren, venter på svaret og fører resultatet. Ingenting skal føres som bestått før Ole har bekreftet det. Appkoden skal ikke endres, og feil skal skrives ned som et notat.
2. Ole meldte resultatet etter hver rad, for eksempel «Det er ingen lenke inne i boksen "Noe må rettes" såvidt jeg kan se» og «5 ok, 6 kom til steg 1, 7 logget ut».

## Hva KI gjorde

- **Oppsett:** Claude laget en worktree på branchen `test/manuelle-sjekker-epic1` fra `main`. Der fikk appen en egen `.env` fra `lag_env.py`, uten API-nøkkel og dermed i testmodus, og en tom database. Claude startet serveren. Til sjekken av feil filtype laget Claude en oppdiktet tekstfil med navnet `feil-filtype.docx` i Claudes midlertidige mappe.
- **Sjekklisten:** Radene ble tatt i en rekkefølge som ga lite bytting: 0.3, 1.1, Min konto og overskriftene i 1.3, og til slutt de to fanene i 1.2. For hver rad skrev Claude hva den sjekker og hva Ole skulle gjøre steg for steg. Til overskriftene foreslo Claude rotoren i VoiceOver, og som reserve tilgjengelighetsdelen i inspektøren i Safari.
- **Kontroll av svarene:** Ole limte inn personverntekst, og Claude sammenlignet den med de åtte punktene i raden og med maldelen `kontoer/personvern.html`. I svaret om overskriftene manglet «Hvor lenge det lagres». Claude ba Ole sjekke den i rotoren før raden ble ført, og Ole bekreftet at den står der som nivå 3.
- **Avvik i testplanen (0.3):** «Forventet» sa at lenkene i «Noe må rettes» går til feltene, men Ole så ingen lenke. Claude fant i koden at feilen for filtype legges på hele skjemaet med `add_error(None, …)` (AD-20). Malen lager bare lenker for feil som hører til et felt, så appen gjør det den er laget for. Raden ble rettet. Lenker til feltene er sjekket i 1.1 «Feil vises og får fokus». Det ble ikke funnet feil i appen, og appkoden er ikke endret.
- **Nettleseren:** Rad 0.3 ble først kjørt i visningsfeltet i VS Code. Claude foreslo å kjøre den på nytt i Safari, fordi bare Chrome var sjekket for 0.3 fra før. Safari-versjonen leste Claude fra maskinen.

## Våre vurderinger og korrigeringer

Jeg synes det var nyttig å gå gjennom de fem radene som ingen i gruppa hadde ansvar for, og teste dem i Safari sammen med Claude Code. Alle fem testene besto, og det ble ikke oppdaget noen feil i selve applikasjonen. Vi fant imidlertid et avvik i testplanen for 0.3, der forventningen om at «Noe må rettes» skulle lenke direkte til feltet, ikke stemte med hvordan funksjonen faktisk skulle fungere. Dette viser at det ikke alltid er koden som inneholder feil, men at også testplaner og dokumentasjon må kontrolleres. Jeg synes det var nyttig at Claude Code forklarte konkret hva jeg skulle gjøre under testingen, fordi det gjorde det enklere å gjennomføre kontrollene systematisk. Vi fikk også kontrollert overskriftene i Min konto med VoiceOver.

## Resultat

- Alle fem radene er bestått i Safari 17.6 på macOS 14.6.1. Overskriftene ble sjekket med VoiceOver.
- «Forventet» i 0.3 «Fokus til feiloppsummeringen» er rettet, så den ikke lover lenker for feilen for filtype.
- Begge radene i issue #161 er kjørt, og pull requesten lukker issuet.
- Ingen andre nettlesere er prøvd for disse radene.
