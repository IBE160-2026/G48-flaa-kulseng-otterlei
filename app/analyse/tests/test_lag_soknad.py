"""FR-4, FR-6, FR-7, FR-11, NFR-5, NFR-6, AD-3, AD-8, AD-10, AD-12, AD-20, UX-DR19, UX-DR29, UX-DR30, UX-DR35: «Lag søknad» i steg 3 (story 5.4).

Én test per rad i matrisen i spec-en for story 5.4: kortet første gang og
senere, «Lag søknad» med Post/Redirect/Get, et nytt brev som erstatter det
gamle, KI-feil som viser steg 3 på nytt med valgene, hver feiltype, egen CV i
testmodus, låsen, `POST` uten analyse og ugyldige valg. I tillegg: at
`mangler` er nøkkelordene som mangler (uten gap-analysen, beslutning i
spec-en), at brevteksten ikke havner i økten, metoden før innloggingen, og
hele flyten med eksempel A i testmodus med de lagrede svarene.

Testene kjører i KI-modus (`TESTMODUS=False`), fordi testinnstillingene
ellers har testmodus på, og kortet ikke vises for en egen CV der. KI byttes
bare med `falsk_ki` (AD-17). Testene med `override_settings(TESTMODUS=True)`
bruker `TestmodusKlient` og de lagrede svarene uten nettverk.
"""

import re
from html import unescape

import pytest
from django.db import connection
from django.test import override_settings

from analyse import tjenester
from analyse.models import Analyse, Brev
from analyse.tjenester import bruk_eksempelpar, kjor_analyse
from dokumenter.models import CV
from ki import modeller as ki_modeller
from ki.eksempelpar import hent_eksempelpar
from ki.port import (
    IkkeITestmodus,
    KIForbruksgrense,
    KITidsavbrudd,
    KIUgyldigNokkel,
    KIUgyldigSvar,
    KIUtilgjengelig,
)
from kjerne import meldinger
from kjerne.las import ki_las
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/resultat/brev/"
STEG3 = "/resultat/"
CV_TEKST = "Emma Haugen\n\nFerdigheter: Python og Excel"
ANNONSE = (
    "Vi søker en junior utvikler til teamet vårt i Molde. Du har erfaring med "
    "Python og SQL, og du liker å lære nye ting sammen med andre."
)

UTKAST = ki_modeller.Brev(
    svarform="fullt_utkast",
    avsnitt=["Jeg søker stillingen som junior utvikler.", "Jeg har brukt Python."],
    punkter=[],
)
FORSLAG = ki_modeller.Brev(
    svarform="kun_forslag",
    avsnitt=[],
    punkter=["Nevn Python fra prosjektet.", "Si at du vil lære SQL."],
)


@pytest.fixture(autouse=True)
def ki_modus():
    # override_settings på en test gjelder foran denne, fordi den settes inn
    # rundt selve testen etter fiksturene. Innstillingen leses bare gjennom
    # override_settings, som i de andre testene (tests/test_arkitektur.py).
    with override_settings(TESTMODUS=False):
        yield


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


@pytest.fixture
def analyse(emma, falsk_ki):
    # «Analyser» kjører gap-analysen fra story 4.2 og forklaringen fra 4.6. En tom gap-analyse gjør at
    # `mangler` bare er nøkkelordene, som testene under forventer.
    falsk_ki(
        svar={
            "gap_analyse": ki_modeller.GapAnalyse(krav=[]),
            "nokkelord_forklaring": ki_modeller.Forklaring(forklaring="Forklaring.", omformuleringer=[]),
        }
    )
    CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst=CV_TEKST)
    return kjor_analyse(emma, ANNONSE, "nb", ["Jira"])


@pytest.fixture
def gammelt_brev(analyse):
    return Brev.objects.create(
        analyse=analyse,
        svarform="kun_forslag",
        tone="uformell",
        punkter=["Det gamle forslaget."],
    )


def lag_soknad(client, tone="formell", svarform="fullt_utkast"):
    # Kortet i steg 3 sender fra=steg3 (story 5.6).
    return client.post(URL, {"tone": tone, "svarform": svarform, "fra": "steg3"})


def valgt(html: str, navn: str) -> list[str]:
    """Verdiene til radioknappene med `name=navn` som er valgt."""
    return re.findall(rf'<input type="radio" name="{navn}" value="([^"]+)"[^>]*\bchecked\b', html)


def feiloppsummering(html: str) -> str:
    funnet = re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S)
    return unescape(funnet.group(0)) if funnet else ""


def kortet(html: str) -> str | None:
    funnet = re.search(r'<form method="post" action="/resultat/brev/".*?</form>', html, flags=re.S)
    return funnet.group(0) if funnet else None


# Kortet i steg 3 (FR-4, UX-DR19, AD-8)


def test_forste_gang_fullt_utkast_og_formell(innlogget, analyse):
    html = innlogget.get(STEG3).content.decode()
    kort = kortet(html)
    assert kort is not None
    assert '<h2 id="lag-soknad-tittel">Hvordan vil du ha søknaden?</h2>' in kort
    assert '<fieldset class="valg" id="id_svarform" tabindex="-1">' in kort
    assert '<fieldset class="valg" id="id_tone" tabindex="-1">' in kort
    assert "<legend>Svarform</legend>" in kort
    assert "<legend>Tone</legend>" in kort
    assert meldinger.SVARFORM_FULLT_UTKAST in kort
    assert meldinger.SVARFORM_KUN_FORSLAG in kort
    assert '<label for="id_tone_0">Formell</label>' in kort
    assert '<label for="id_tone_1">Uformell</label>' in kort
    assert valgt(kort, "svarform") == ["fullt_utkast"]
    assert valgt(kort, "tone") == ["formell"]
    assert 'name="csrfmiddlewaretoken"' in kort
    # Felles knapperad med «Jobber …» (UX-DR30) og «Tilbake» til steg 2
    assert re.search(r'<button type="submit" class="knapp knapp--hoved" data-ki[^>]*>Lag søknad</button>', kort)
    assert '<a class="knapp knapp--sekundaer" href="/analyse/">Tilbake</a>' in kort
    assert 'class="ventetid"' in kort
    # Bare én «Tilbake» på siden
    assert html.count(">Tilbake</a>") == 1
    # Ingen «Feil: » i tittelen før noe er sendt
    assert "<title>Steg 3 av 4" in html


def test_senere_verdiene_fra_siste_brev(innlogget, gammelt_brev):
    html = innlogget.get(STEG3).content.decode()
    assert valgt(html, "svarform") == ["kun_forslag"]
    assert valgt(html, "tone") == ["uformell"]


# «Lag søknad» (FR-6, FR-7, AD-3, AD-8, AD-12, UX-DR35)


@pytest.mark.parametrize(
    ("svar", "tone"), [(UTKAST, "formell"), (FORSLAG, "uformell")], ids=["fullt_utkast", "kun_forslag"]
)
def test_lag_soknad_lagrer_brevet_og_sender_til_steg_4(innlogget, analyse, falsk_ki, svar, tone):
    klient = falsk_ki(svar={"brev": svar})
    respons = lag_soknad(innlogget, tone=tone, svarform=svar.svarform)
    assert respons.status_code == 302
    assert respons["Location"] == URL
    assert innlogget.session["nytt_brev"] is True

    brev = Brev.objects.get()
    assert brev.analyse == analyse
    assert brev.svarform == svar.svarform
    assert brev.tone == tone
    assert brev.avsnitt == svar.avsnitt
    assert brev.punkter == svar.punkter

    operasjon, argumenter = klient.kall[0]
    assert len(klient.kall) == 1
    assert operasjon == "brev"
    assert argumenter["cv_tekst"] == CV_TEKST
    assert argumenter["annonse"] == ANNONSE
    assert argumenter["innstillinger"] == ki_modeller.Innstillinger(
        sprak="nb", tone=tone, svarform=svar.svarform, onskede_nokkelord=["Jira"]
    )

    # Steg 4 viser brevet, og ✓-merket skaleres inn én gang.
    html = innlogget.get(URL).content.decode()
    assert "utkast-merke--nytt" in html
    for tekst in svar.avsnitt + svar.punkter:
        assert tekst in html


def test_mangler_er_noekkelordene_som_mangler(innlogget, analyse, falsk_ki):
    # Med en tom gap-analyse er `mangler` bare nøkkelordene som mangler,
    # sortert med casefold (beslutning i spec-en for story 5.4).
    klient = falsk_ki(svar={"brev": UTKAST})
    lag_soknad(innlogget)
    assert klient.kall[0][1]["mangler"] == ["Jira", "SQL"]


def test_gap_analysen_er_tom_uten_lagret_gap_analyse(analyse):
    # Egen CV i testmodus lagrer analysen uten gap-analyse (story 4.3).
    analyse.gap_analyse = None
    analyse.save(update_fields=["gap_analyse"])
    assert tjenester._gap_analyse(analyse) == ki_modeller.GapAnalyse(krav=[])


def test_mangler_tar_med_kravene_som_mangler_i_gap_analysen(innlogget, analyse, falsk_ki):
    # Story 4.2 er koblet til: kravene med status «mangler» kommer med, ikke
    # de som matcher, og duplikater med nøkkelordene fjernes.
    analyse.gap_analyse = ki_modeller.GapAnalyse(
        krav=[
            ki_modeller.Krav(krav="Førerkort klasse B", status="mangler", begrunnelse="Står ikke i CV-en."),
            ki_modeller.Krav(krav="sql", status="mangler", begrunnelse="Står ikke i CV-en."),
            ki_modeller.Krav(krav="Python", status="matcher", begrunnelse="«Python og Git»"),
        ]
    ).model_dump(mode="json")
    analyse.save(update_fields=["gap_analyse"])
    klient = falsk_ki(svar={"brev": UTKAST})
    lag_soknad(innlogget)
    assert klient.kall[0][1]["mangler"] == ["Førerkort klasse B", "Jira", "sql"]


def test_nytt_brev_erstatter_det_gamle(innlogget, gammelt_brev, falsk_ki):
    falsk_ki(svar={"brev": UTKAST})
    assert lag_soknad(innlogget).status_code == 302
    brev = Brev.objects.get()
    assert brev.pk != gammelt_brev.pk
    assert brev.svarform == "fullt_utkast"
    assert brev.tone == "formell"
    assert brev.avsnitt == UTKAST.avsnitt
    assert brev.punkter == []


def test_brevteksten_legges_ikke_i_okten(innlogget, analyse, falsk_ki):
    falsk_ki(svar={"brev": UTKAST})
    lag_soknad(innlogget)
    okt = str(dict(innlogget.session))
    for tekst in UTKAST.avsnitt:
        assert tekst not in okt


# KI-feil (NFR-5, AD-8, AD-20, UX-DR29, UX-DR31)


def test_ki_feil_viser_steg_3_med_valgene_og_meldingen(innlogget, gammelt_brev, falsk_ki):
    gammelt_brev.svarform = "fullt_utkast"
    gammelt_brev.tone = "formell"
    gammelt_brev.avsnitt = ["Det gamle brevet."]
    gammelt_brev.punkter = []
    gammelt_brev.save()
    falsk_ki(feil=KITidsavbrudd())

    respons = lag_soknad(innlogget, tone="uformell", svarform="kun_forslag")
    assert respons.status_code == 200
    html = respons.content.decode()
    assert "<title>Feil: Steg 3 av 4" in html
    assert "Noe må rettes" in feiloppsummering(html)
    assert f"<li>{meldinger.KI_FEILET}</li>" in feiloppsummering(html)
    assert "Slik matcher CV-en annonsen" in html
    # Valgene står som brukeren valgte dem, ikke som i det gamle brevet.
    assert valgt(html, "svarform") == ["kun_forslag"]
    assert valgt(html, "tone") == ["uformell"]

    brev = Brev.objects.get()
    assert brev.pk == gammelt_brev.pk
    assert brev.avsnitt == ["Det gamle brevet."]
    assert brev.tone == "formell"
    assert "nytt_brev" not in innlogget.session


@pytest.mark.parametrize(
    ("feil", "melding"),
    [
        (KIUgyldigNokkel(), meldinger.KI_UGYLDIG_NOKKEL),
        (KIForbruksgrense(), meldinger.KI_FORBRUKSGRENSE),
        (IkkeITestmodus(), meldinger.IKKE_I_TESTMODUS),
        (KITidsavbrudd(), meldinger.KI_FEILET),
        (KIUtilgjengelig(), meldinger.KI_FEILET),
        (KIUgyldigSvar(), meldinger.KI_FEILET),
    ],
    ids=[
        "KIUgyldigNokkel",
        "KIForbruksgrense",
        "IkkeITestmodus",
        "KITidsavbrudd",
        "KIUtilgjengelig",
        "KIUgyldigSvar",
    ],
)
def test_hver_feiltype_gir_sin_melding_og_lagrer_ingenting(innlogget, analyse, falsk_ki, feil, melding):
    falsk_ki(feil=feil)
    respons = lag_soknad(innlogget)
    assert respons.status_code == 200
    assert f"<li>{melding}</li>" in feiloppsummering(respons.content.decode())
    assert not Brev.objects.exists()


def test_ki_feil_til_bruker_feil_gir_meldingen():
    assert tjenester.ki_feil_til_bruker_feil(KIUgyldigNokkel()).melding == meldinger.KI_UGYLDIG_NOKKEL
    assert tjenester.ki_feil_til_bruker_feil(KIUgyldigSvar()).melding == meldinger.KI_FEILET


# Egen CV i testmodus (FR-11, UX-DR32)


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_har_ikke_kortet(innlogget, analyse):
    html = innlogget.get(STEG3).content.decode()
    assert kortet(html) is None
    assert "Lag søknad" not in html
    assert '<a class="knapp knapp--sekundaer" href="/analyse/">Tilbake</a>' in html
    assert "Noe må rettes" not in html


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_direkte_post_gir_meldingen(innlogget, analyse, falsk_ki):
    klient = falsk_ki(svar={"brev": UTKAST})
    respons = lag_soknad(innlogget)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert f"<li>{meldinger.IKKE_I_TESTMODUS}</li>" in feiloppsummering(html)
    assert kortet(html) is None
    assert klient.kall == []
    assert not Brev.objects.exists()


@override_settings(TESTMODUS=True)
def test_eksempel_a_med_annen_annonse_gir_meldingen_fra_testmodus(innlogget, emma):
    # CV-en er A, men annonsen er ikke parets. Da har analysen ingen lagrede
    # svar (story 4.2), så kortet vises ikke. En direkte POST gir likevel
    # FR-11-meldingen, fordi TestmodusKlient kaster IkkeITestmodus.
    bruk_eksempelpar(emma, "A")
    kjor_analyse(emma, ANNONSE, "nb", [])
    assert kortet(innlogget.get(STEG3).content.decode()) is None
    respons = lag_soknad(innlogget)
    assert respons.status_code == 200
    assert f"<li>{meldinger.IKKE_I_TESTMODUS}</li>" in feiloppsummering(respons.content.decode())
    assert not Brev.objects.exists()


@override_settings(TESTMODUS=True)
@pytest.mark.parametrize("svarform", ["fullt_utkast", "kun_forslag"])
def test_eksempel_a_fra_analyser_til_steg_4(innlogget, emma, svarform):
    # Akseptansekriteriet: testmodus, eksempel A, «Analyser» og «Lag søknad».
    bruk_eksempelpar(emma, "A")
    annonse = hent_eksempelpar("A").annonse.strip()
    assert innlogget.post("/analyse/", {"annonse": annonse, "sprak": "nb", "onskede_nokkelord": ""})[
        "Location"
    ] == STEG3
    assert kortet(innlogget.get(STEG3).content.decode()) is not None

    respons = lag_soknad(innlogget, svarform=svarform)
    assert respons.status_code == 302
    assert respons["Location"] == URL
    brev = Brev.objects.get()
    assert brev.svarform == svarform
    html = innlogget.get(URL).content.decode()
    overskrift = "Utkastet er klart" if svarform == "fullt_utkast" else "Forslagene er klare"
    assert f"<h1>{overskrift}</h1>" in html


# Låsen (AD-12, NFR-6, UX-DR31)


def test_last_gir_ki_opptatt(innlogget, emma, analyse, falsk_ki):
    klient = falsk_ki(svar={"brev": UTKAST})
    with ki_las(emma.id):
        respons = lag_soknad(innlogget)
    assert respons.status_code == 200
    assert f"<li>{meldinger.KI_OPPTATT}</li>" in feiloppsummering(respons.content.decode())
    assert klient.kall == []
    assert not Brev.objects.exists()


# Uten analyse og ugyldige valg (AD-15, AD-20, AD-22)


def test_post_uten_analyse_til_siste_steg(innlogget, emma, falsk_ki):
    klient = falsk_ki(svar={"brev": UTKAST})
    assert lag_soknad(innlogget)["Location"] == "/cv/"
    CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst=CV_TEKST)
    assert lag_soknad(innlogget)["Location"] == "/analyse/"
    assert klient.kall == []
    assert not Brev.objects.exists()


def test_ki_kallet_skjer_utenfor_databasetransaksjonen(innlogget, analyse, falsk_ki, monkeypatch):
    # AD-12: KI-kallet kan ta opptil 60 sekunder og skal ikke holde en
    # transaksjon åpen. Testen kjører selv i en transaksjon, så antallet
    # åpne atomic-blokker sammenlignes med det før forespørselen.
    klient = falsk_ki(svar={"brev": UTKAST})
    brev = klient.brev
    under_kallet = []

    def husk_transaksjoner(*args, **kwargs):
        under_kallet.append(len(connection.atomic_blocks))
        return brev(*args, **kwargs)

    monkeypatch.setattr(klient, "brev", husk_transaksjoner)
    for_kallet = len(connection.atomic_blocks)
    assert lag_soknad(innlogget).status_code == 302
    assert under_kallet == [for_kallet]


def test_analysen_erstattet_mens_ki_jobbet_lagrer_ingenting(innlogget, emma, analyse, falsk_ki, monkeypatch):
    klient = falsk_ki(svar={"brev": UTKAST})
    brev = klient.brev

    def ny_analyse_underveis(*args, **kwargs):
        # Fra story 4.2 holder «Analyser» også ki_las, så en ny analyse kan
        # ikke kjøres her. Erstatningen gjøres derfor rett i databasen.
        cv = CV.objects.get(bruker=emma)
        Analyse.objects.filter(cv=cv).delete()
        Analyse.objects.create(cv=cv, annonse=ANNONSE, sprak="nb")
        return brev(*args, **kwargs)

    monkeypatch.setattr(klient, "brev", ny_analyse_underveis)
    respons = lag_soknad(innlogget)
    assert respons.status_code == 302
    assert respons["Location"] == STEG3
    assert not Brev.objects.exists()
    assert "nytt_brev" not in innlogget.session


@pytest.mark.parametrize(
    ("data", "felt", "melding"),
    [
        ({"tone": "sint", "svarform": "fullt_utkast", "fra": "steg3"}, "tone", meldinger.TONE_UGYLDIG),
        ({"tone": "formell", "fra": "steg3"}, "svarform", meldinger.SVARFORM_UGYLDIG),
    ],
    ids=["ukjent_tone", "uten_svarform"],
)
def test_ugyldig_valg_gir_melding_ved_feltet(innlogget, analyse, falsk_ki, data, felt, melding):
    klient = falsk_ki(svar={"brev": UTKAST})
    respons = innlogget.post(URL, data)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert f'<li><a href="#id_{felt}">{melding}</a></li>' in feiloppsummering(html)
    assert f'<fieldset class="valg" id="id_{felt}" tabindex="-1" aria-describedby="id_{felt}_error">' in html
    assert f'<div id="id_{felt}_error"><p class="feltfeil">{melding}</p></div>' in unescape(html)
    assert klient.kall == []
    assert not Brev.objects.exists()


# Metoden og innloggingen (AD-10)


def test_besokende_som_sender_post_sendes_til_logg_inn(client, falsk_ki):
    klient = falsk_ki(svar={"brev": UTKAST})
    respons = lag_soknad(client)
    assert respons.status_code == 302
    assert respons["Location"] == f"/logg-inn/?next={URL}"
    assert klient.kall == []


@pytest.mark.parametrize("innlogget_bruker", [True, False])
def test_andre_metoder_gir_405_ogsa_for_besokende(client, emma, innlogget_bruker):
    if innlogget_bruker:
        client.force_login(emma)
    assert client.put(URL).status_code == 405
    assert client.delete(URL).status_code == 405


def test_svaret_har_never_cache(innlogget, analyse, falsk_ki):
    falsk_ki(feil=KITidsavbrudd())
    assert "no-store" in lag_soknad(innlogget)["Cache-Control"]
