---
title: 'Story 1.3: Min konto med personverninformasjon'
type: 'feature'
created: '2026-12-07'
status: 'done'
route: 'oneshot'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Min konto (`/min-konto/`, laget i 1.1) viser bare e-posten. Brukeren kan ikke lese der hva appen lagrer og sender til KI-tjenesten (NFR-4, NFR-8, UX-DR27).

**Approach:** `templates/kontoer/min_konto.html` tar inn maldelen `kontoer/personvern.html` fra 1.1 under e-posten, uten å skrive teksten på nytt (AD-5, AD-15). Tester sjekker at Min konto viser e-posten til den som er logget inn og ikke e-posten til en annen bruker, og at personverntekst fra maldelen vises (AD-10). Ingen ny Python-kode, ingen migrering.

</frozen-after-approval>

## Implementation Notes

- `app/templates/kontoer/min_konto.html`: `{% include "kontoer/personvern.html" %}` under e-posten. Maldelen har h2-overskrifter, så de står rett under h1 «Min konto». Ingen egen overskrift rundt teksten, fordi overskriftene i maldelen sier hva hver del handler om. Endret i issue #106 (B7): Min konto har nå overskriften «Personvern» (h2), og overskriftene i maldelen er h3 der.
- `app/kontoer/tests/test_min_konto.py`: egen e-post og ikke en annen brukers, at maldelen tas inn, at hele teksten fra personvernsiden står i Min konto, og at teksten ikke er skrevet i malen for Min konto. At Min konto krever innlogging og har `no-store`, er testet i 1.1 og 1.2.
- `docs/testplan.md`: én manuell sjekk.
- Teksten sier fortsatt at alt kan slettes «i Min konto». Det blir sant med 1.4 og 2.5 (merknaden i maldelen fra 1.1).


## Review Triage Log

Gjennomgang 1 (2026-12-07, kort rute: bare Blind Hunter). 10 funn: 5 rettet, 5 avvist.

| Funn | Påstand | Vurdering | Begrunnelse | Rute |
|---|---|---|---|---|
| B1 | Docstringen i `views.py` sier at 1.3 skal legge til personverntekst | low | Stemmer. Rettet | patch |
| B2/B3 | Testen av e-posten gjentar en test fra 1.1 og kan ikke feile, fordi den andre brukeren aldri logger inn | low | Stemmer. Erstattet med en test der to brukere logger inn etter hverandre i samme klient | patch |
| B4 | Sammenligningen av teksten avhenger av h1 på personvernsiden, og rekkefølgen er ikke testet | low | Stemmer. Sammenligner nå med `render_to_string` på maldelen, og sjekker at e-posten kommer før teksten | patch |
| B5 | Testen av kildeteksten i malen er skjør og svak | low | Stemmer. Erstattet med en sjekk av at siden uten maldelen bare er overskriften og e-postlinjen | patch |
| B6 | «Slette alt» lover sletting i Min konto, som ikke finnes ennå | low | Stemmer, og det står allerede i merknaden i maldelen (1.1). Testplanraden sier nå at det ikke er en feil i 1.3 | patch |
| B7 | Personverntekst har ingen egen seksjon eller overskrift i Min konto | low | En ny overskrift er en synlig endring som planen ikke har. Kan vurderes når 1.4 og 2.5 legger til sletteknappene. **Issue #106 (2026-12-09):** rettet. Min konto har `<h2>Personvern</h2>` over teksten, og maldelen får `overskriftsniva="h3"`. Personvernsiden har fortsatt h2 | reject, rettet i #106 |
| B8 | Testplanen for 1.3 har ingen rader for tastatur, 320 px og mørk modus | low | Siden har ingen nye kontroller utover topplinjen, som er sjekket i 1.2 | reject |
| B9 | NFR-8 vises til, men testes ikke | false | NFR-8 står i kravene til story 1.3 i `epics.md`, så referansen er riktig | reject |
| B10 | KI-logg og sesjonslogg mangler | false | Lages før pull requesten | reject |

Etter gjennomgangen fra Ole i PR #102 (2026-12-08):
- Funn 1: testen av at teksten ikke skrives på nytt, fanget ikke at den står to ganger. Den sjekker nå `side.count(maldel) == 1`.
- Funn 3: testen med to brukere sjekker nå at utloggingen virket, og logger inn Jonas med skjemaet på Logg inn.
- Funn 2 løses av story 1.4 (#104). Funn 4 (åpne punkter som issues) er rettet i sesjonsloggen på branchen til 1.4.
