"""AD-15, AD-16, AD-20, UX-DR31: feiltyper, meldinger, grenser og valg i kjerne/."""

from django.template.loader import render_to_string

from kjerne import grenser, meldinger
from kjerne.feil import BrukerFeil, Dekrypteringsfeil
from kjerne.valg import Sprak, Svarform, Tone


def test_brukerfeil_har_meldingen():
    feil = BrukerFeil("Noe gikk galt.")
    assert feil.melding == "Noe gikk galt."
    assert str(feil) == "Noe gikk galt."


def test_dekrypteringsfeil_er_ikke_en_brukerfeil():
    # Den fanges av mellomvaren, ikke av views (AD-9, AD-20).
    assert not issubclass(Dekrypteringsfeil, BrukerFeil)


def test_meldingene_star_ordrett():
    assert meldinger.KI_VARSEL == "KI kan gjøre feil – les gjennom før du sender."
    assert meldinger.KI_FEILET == (
        "Vi fikk ikke svar fra KI-tjenesten. CV-en og valgene dine er tatt vare på, "
        "så du kan prøve igjen."
    )
    assert meldinger.KI_FORBRUKSGRENSE == (
        "KI-tjenesten tar ikke imot flere forespørsler akkurat nå. Prøv igjen senere, "
        "eller bruk testmodus."
    )
    assert meldinger.KI_OPPTATT == (
        "Du har allerede en forespørsel som jobber. Vent til den er ferdig."
    )
    assert meldinger.KI_UGYLDIG_NOKKEL == (
        "KI-tjenesten godtok ikke API-nøkkelen. Sjekk `ANTHROPIC_API_KEY` i `.env`, "
        "eller fjern den for å bruke testmodus."
    )
    assert meldinger.FORKLARING_FEILET == "Forklaringen kunne ikke lages"
    assert meldinger.IKKE_I_TESTMODUS == (
        "Testmodus: KI-svar finnes bare for eksempelparene. Legg inn en API-nøkkel "
        "for å analysere din egen CV."
    )
    assert meldinger.TESTMODUS_EGNE_NOKKELORD == (
        "KI-forklaringen gjelder ikke dine egne nøkkelord i testmodus."
    )
    assert meldinger.DOKUMENTER_ULESELIGE_TITTEL == "Dokumentene dine kan ikke leses"
    assert meldinger.BRUKER_FINNES == "Denne e-posten er allerede registrert."
    assert meldinger.PASSORD_FOR_KORT == "Passordet må ha minst 8 tegn."
    assert meldinger.PERSONVERN_MANGLER == "Du må krysse av for at du har lest om personvern."
    assert meldinger.INNLOGGING_FEILET == "Feil e-post eller passord."
    assert meldinger.OKT_UTLOPT == (
        "Du ble logget ut. Logg inn igjen. Det du limte inn, ble ikke lagret."
    )


def test_ki_varselet_i_malen_er_det_samme_som_i_meldinger():
    # Teksten står fortsatt i malen (deferred-work.md), så de to må ikke gli fra hverandre.
    assert meldinger.KI_VARSEL in render_to_string("felles/ki_varsel.html")


def test_grensene_fra_ad15():
    assert grenser.ANNONSE_MIN == 100
    assert grenser.ANNONSE_MAKS == 15_000
    assert grenser.CV_FIL_MAKS_BYTE == 5 * 1024 * 1024
    assert grenser.CV_TEKST_MAKS == 30_000
    assert grenser.ONSKEDE_NOKKELORD_MAKS == 20
    assert grenser.BREV_MAKS == 30_000
    assert grenser.PASSORD_MIN == 8


def test_ingen_avsendergrense():
    # Brevoppsettet i story 7.4 er kuttet (issue #59, PR #66).
    assert not hasattr(grenser, "AVSENDER_MAKS")


def test_valgene_har_verdier_og_etiketter_fra_ad16():
    assert Sprak.choices == [("nb", "Norsk"), ("en", "Engelsk")]
    assert Tone.choices == [("formell", "Formell"), ("uformell", "Uformell")]
    assert Svarform.choices == [("fullt_utkast", "Fullt utkast"), ("kun_forslag", "Kun forslag")]
