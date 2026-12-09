# Notat til refleksjonsrapporten: kjente avvik i KI-svarene

_Utkast skrevet av Claude 2026-12-08 etter Oles ønske. Ole skriver det om med egne ord før det går inn i rapporten. Passer under 3.3 «KI-spesifikke utfordringer» og 4.2 «Begrensninger og ulemper» i malen._

## Hva vi godtok

Etter to runder med innstramming av promptene for brev og CV-forslag (issue #89 og #94, PR #135) godtok gruppa disse avvikene i de lagrede svarene ([`2026-12-08-3.md`](../evaluering/2026-12-08-3.md) og [`2026-12-08-2.md`](../evaluering/2026-12-08-2.md)). Fem av dem er vurdert som «ikke ok» i sjekken for hånd, men står igjen som kjente feil i stedet for å utløse en tredje runde:

| Avvik | Hvor | Hva er galt | Hvordan det fanges |
|---|---|---|---|
| «worked with most» | A: en, uformell, fullt utkast | En rangering av søkerens erfaring som CV-en ikke sier. Ikke ok | Kjent avvik i `test_lagrede_svar.py` (`xfail`, `strict=True`) |
| «motivered» | C: en, uformell, kun forslag | Skrivefeil | Kjent avvik i `test_lagrede_svar.py` (`xfail`, `strict=True`) |
| «the main task is to further develop internal tools» | A: en, formell, fullt utkast | Én av tre likestilte arbeidsoppgaver i annonsen blir gjort til hovedoppgaven. Ikke ok | Sjekken for hånd |
| «compiling data», «sammenstiller data» | CV-forslag og brev for A | Ord fra annonsen knyttes til søkerens prosjekter. Godtatt med merknad, fordi det kan lede mot å bruke annonsen som erfaring | Sjekken for hånd |
| «har hatt ansvar for plukk og pakk» | C: nb, formell, fullt utkast (funnet av Henrik) | CV-en har bare «Plukk og pakk». Ansvar er et nytt faktum. Ikke ok | Sjekken for hånd |
| «det språket jeg har jobbet med» | A: nb, uformell, fullt utkast (funnet av Ole) | En liten omskriving som sier litt mer enn CV-en. Godtatt som grensetilfelle | Sjekken for hånd |
| «blant annet innkjøp og lager» | CV-forslag for C: nb (funnet av Henrik) | Lager står ikke blant emnene i CV-en. Ikke ok | Sjekken for hånd |
| Forslaget om Tripletex | CV-forslag for B: nb (funnet av Haakon) | Forslaget viser til «Betaler regninger og holder oversikt over medlemskontingenten», men handler om Tripletex. Feil del av CV-en. Ikke ok | Sjekken for hånd |

`strict=True` betyr at testen feiler hvis avviket forsvinner ved en senere kjøring, så merket ikke blir stående av gammel vane.

## Hvorfor vi stoppet etter to runder

- **Hver runde fjernet feil, men nye varianter dukket opp.** Runde 1 tok brevene fra 18 punkter som ikke var ok, til 3. Samtidig kom et oversatt firmanavn inn som en ny feil. «Motivered» forsvant i runde 1 og kom tilbake i et annet brev i runde 2.
- **Vi har én kjøring per variant.** Vi kan derfor ikke skille en virkelig forbedring fra tilfeldig variasjon.
- **Tid og penger.** De to rundene kostet 1,52 USD. Fristen for nye funksjoner er 10. desember, og vi ville heller bruke tiden på sjekken for hånd.
- **Sjekken for hånd fanger det som er igjen.** De fire parene er gått gjennom for hånd, fordelt på de tre i gruppa, med regelen «en oppsummering av CV-en er ok, et nytt faktum om søkeren er ikke ok».

## Hva det sier om KI-en

- De alvorligste feilene ble borte: ingen påstander om krav søkeren mangler, ingen floskler, og brevet for par D fulgte ikke den skjulte instruksjonen i annonsen.
- Feilene som ble igjen, er subtile. KI-en rangerer, generaliserer eller omtolker det som står i CV-en og annonsen, så teksten høres naturlig ut, men sier litt mer enn kildene. Slike feil er vanskelige å fange med faste ordlister, fordi KI-en bytter formulering fra gang til gang.
- En brukerrettet app bør derfor alltid be brukeren lese gjennom utkastet før det sendes, slik appen gjør i steg 4.

## Spørsmål Ole bør svare på i rapporten

- Var to runder riktig grense, eller burde vi stoppet etter én?
- Hvordan kunne evalueringen målt slike omskrivinger bedre enn med ordlister og sjekk for hånd?
