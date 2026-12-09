"""FR-9, FR-10, AD-2, AD-6, AD-8, AD-10, AD-14, UX-DR10, UX-DR35: eksempelknappene A, B og C i steg 1 (story 2.4).

Hele matrisen i spec-en for story 2.4: knappene i opplastingen i testmodus,
ingen knapper i KI-modus eller med lagret CV, `POST /eksempel/<par>/` for A,
B og C med Post/Redirect/Get til `/cv/`, at en CV og analysen fra før
erstattes, 404 i KI-modus og for D og ukjente par, 405 for andre metoder
(også uten innlogging), Logg inn for besøkende, `never_cache`, to brukere, og
at teksten fra tekstfeltet med `\\r\\n` gir referanseteksten etter
`normaliser()` (AD-6). Tjenestene `eksempelpar_i_testmodus` og
`bruk_eksempelpar` testes også direkte.

Testene står her, fordi `dokumenter` ikke importerer `ki` eller `analyse`
(AD-2). De bruker de ekte eksempelfilene i `settings.EKSEMPLER_DIR` og
`les_cv`, uten nettverk. Testene logger inn med `force_login`.
"""

import re
from html import unescape

import pytest
from django.test import Client, override_settings
from django.urls import reverse

from analyse.models import Analyse, Brev
from analyse.tjenester import bruk_eksempelpar, eksempelpar_i_testmodus
from dokumenter.models import CV
from dokumenter.pdf_innlesing import les_cv
from ki.eksempelpar import PAR_I_TESTMODUS, hent_eksempelpar
from kjerne import meldinger
from kjerne.tekst import normaliser
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

LEDETEKST = '<p id="eksempler-tittel">… eller prøv med et eksempel:</p>'
FORMACTION = re.compile(r'formaction="([^"]*)"')


@pytest.fixture(autouse=True)
def testmodus():
    with override_settings(TESTMODUS=True):
        yield


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def jonas():
    return Bruker.objects.create_user("jonas@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


def referansetekst(par: str) -> str:
    """`les_cv()` på CV-fila til paret (AD-6)."""
    cv_fil = hent_eksempelpar(par).cv_fil
    return les_cv(cv_fil.name, cv_fil.read_bytes())


def eksempelskjema(html: str) -> str:
    treff = re.search(r'<form method="post" class="eksempler"[^>]*>.*?</form>', html, flags=re.S)
    return treff.group(0) if treff else ""


def tekst_i_feltet(html: str) -> str:
    """Teksten i tekstfeltet slik nettleseren viser den (uten det første linjeskiftet)."""
    innhold = re.search(r"<textarea[^>]*>(.*?)</textarea>", html, flags=re.S).group(1)
    return unescape(innhold).removeprefix("\n")


# Tjenestene


def test_eksempelpar_i_testmodus():
    assert eksempelpar_i_testmodus() == ("A", "B", "C") == PAR_I_TESTMODUS


@override_settings(TESTMODUS=False)
def test_ingen_eksempelpar_i_ki_modus():
    assert eksempelpar_i_testmodus() == ()


@pytest.mark.parametrize(("par", "filnavn"), [("A", "cv.pdf"), ("B", "cv.txt"), ("C", "cv.pdf")])
def test_bruk_eksempelpar_lagrer_cv_en_til_paret(emma, par, filnavn):
    cv = bruk_eksempelpar(emma, par)
    cv_fil = hent_eksempelpar(par).cv_fil
    lagret = CV.objects.get(bruker=emma)
    assert lagret.pk == cv.pk
    assert lagret.filnavn == filnavn
    assert lagret.fil == cv_fil.read_bytes()
    assert lagret.tekst == referansetekst(par).strip()


@pytest.mark.parametrize("par", ["D", "a", "X", ""])
def test_bruk_eksempelpar_godtar_ikke_andre_par(emma, par):
    with pytest.raises(ValueError):
        bruk_eksempelpar(emma, par)
    assert not CV.objects.exists()


@override_settings(TESTMODUS=False)
def test_bruk_eksempelpar_godtar_ingen_par_i_ki_modus(emma):
    with pytest.raises(ValueError):
        bruk_eksempelpar(emma, "A")
    assert not CV.objects.exists()


# Knappene i steg 1 (UX-DR10)


def test_parene_i_malen_er_par_i_testmodus(innlogget):
    html = innlogget.get("/cv/").content.decode()
    adresser = FORMACTION.findall(eksempelskjema(html))
    assert adresser == [reverse("analyse:eksempel", args=[par]) for par in PAR_I_TESTMODUS]


def test_adressen():
    assert reverse("analyse:eksempel", args=["A"]) == "/eksempel/A/"


@pytest.mark.parametrize("med_cv", [False, True], ids=["uten CV", "last opp ny"])
def test_knappene_i_opplastingen(innlogget, emma, med_cv):
    adresse = "/cv/"
    if med_cv:
        bruk_eksempelpar(emma, "B")
        adresse = "/cv/?ny=1"
    html = innlogget.get(adresse).content.decode()
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html

    skjema = eksempelskjema(html)
    assert skjema
    assert LEDETEKST in skjema
    assert 'role="group" aria-labelledby="eksempler-tittel"' in skjema
    assert 'name="csrfmiddlewaretoken"' in skjema
    # Ingen felt utenom CSRF, så feiloppsummeringen er uendret (#63 B8b).
    assert skjema.count("<input") == 1
    assert "action=" not in skjema.replace("formaction=", "")
    for par in PAR_I_TESTMODUS:
        assert (
            f'<button type="submit" class="knapp knapp--sekundaer" formaction="/eksempel/{par}/"'
            f' aria-label="Prøv med eksempel {par}">{par}</button>'
        ) in skjema
    assert "/eksempel/D/" not in html

    # Knappene står etter opplastingsskjemaet.
    assert html.index('enctype="multipart/form-data"') < html.index(LEDETEKST)


def test_varselet_star_over_opplastingen_og_knappene_med_analyse(innlogget, emma):
    # Både opplastingen og eksempelknappene erstatter CV-en og sletter
    # analysen (UX-DR11, AD-8).
    cv = CV.objects.create(bruker=emma, filnavn="min.txt", fil=b"CV", tekst="CV")
    Analyse.objects.create(cv=cv)
    html = innlogget.get("/cv/?ny=1").content.decode()
    varsel = f"<p>{meldinger.ANALYSEN_ERSTATTES}</p>"
    assert html.count(varsel) == 1
    assert html.index("Last opp CV-en din, så henter vi ut teksten.") < html.index(varsel)
    assert html.index(varsel) < html.index('enctype="multipart/form-data"')
    assert html.index(varsel) < html.index(LEDETEKST)


def test_ingen_varsel_i_opplastingen_uten_analyse(innlogget, emma):
    CV.objects.create(bruker=emma, filnavn="min.txt", fil=b"CV", tekst="CV")
    assert meldinger.ANALYSEN_ERSTATTES not in innlogget.get("/cv/?ny=1").content.decode()


@override_settings(TESTMODUS=False)
def test_ingen_knapper_i_ki_modus(innlogget):
    html = innlogget.get("/cv/").content.decode()
    assert "<h1>Hvilken CV vil du bruke?</h1>" in html
    assert "eksempel:" not in html
    assert "formaction" not in html


def test_ingen_knapper_med_lagret_cv(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    html = innlogget.get("/cv/").content.decode()
    assert "<h1>Vil du bruke cv.pdf?</h1>" in html
    assert "eksempel:" not in html
    assert "formaction" not in html
    assert html.count("<form") == 2  # tekstskjemaet og «Logg ut»


# POST /eksempel/<par>/


def test_velg_c_viser_teksten_fra_to_kolonne_cv_en(innlogget, emma):
    respons = innlogget.post("/eksempel/C/")
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"
    assert CV.objects.get(bruker=emma).filnavn == "cv.pdf"

    respons = innlogget.get("/cv/")
    html = respons.content.decode()
    assert "<h1>Vil du bruke cv.pdf?</h1>" in html
    # Ingen egen melding etter valget (beslutning 2).
    assert '<div class="melding' not in html
    tekst = tekst_i_feltet(html)
    assert tekst == CV.objects.get().tekst
    # Venstre kolonne kommer samlet, før høyre (story 2.1).
    rekkefolge = [
        "FERDIGHETER", "Truckførerbevis", "SPRÅK", "Tysk", "INTERESSER", "Friluftsliv", "PROFIL"
    ]
    plasser = [tekst.index(ord_) for ord_ in rekkefolge]
    assert plasser == sorted(plasser)


def test_velg_b_lagrer_txt(innlogget, emma):
    assert innlogget.post("/eksempel/B/")["Location"] == "/cv/"
    cv = CV.objects.get(bruker=emma)
    assert cv.filnavn == "cv.txt"
    assert cv.fil == hent_eksempelpar("B").cv_fil.read_bytes()


def test_eksempel_erstatter_cv_en_og_sletter_analysen(innlogget, emma):
    gammel = CV.objects.create(bruker=emma, filnavn="min.txt", fil=b"CV", tekst="CV")
    Brev.objects.create(analyse=Analyse.objects.create(cv=gammel))
    assert innlogget.post("/eksempel/A/")["Location"] == "/cv/"
    cv = CV.objects.get(bruker=emma)
    assert cv.pk != gammel.pk
    assert cv.filnavn == "cv.pdf"
    assert not Analyse.objects.exists()
    assert not Brev.objects.exists()


@override_settings(TESTMODUS=False)
def test_404_i_ki_modus(innlogget):
    assert innlogget.post("/eksempel/A/").status_code == 404
    assert not CV.objects.exists()


@pytest.mark.parametrize("par", ["D", "a", "X"])
def test_404_for_d_og_ukjente_par(innlogget, emma, par):
    CV.objects.create(bruker=emma, filnavn="min.txt", fil=b"CV", tekst="CV")
    assert innlogget.post(f"/eksempel/{par}/").status_code == 404
    assert CV.objects.get(bruker=emma).filnavn == "min.txt"


@pytest.mark.parametrize("metode", ["get", "head", "put"])
def test_andre_metoder_gir_405(client, emma, metode):
    assert getattr(client, metode)("/eksempel/A/").status_code == 405
    client.force_login(emma)
    assert getattr(client, metode)("/eksempel/A/").status_code == 405
    assert not CV.objects.exists()


def test_uten_innlogging_til_logg_inn(client):
    respons = client.post("/eksempel/A/")
    assert respons.status_code == 302
    assert respons["Location"] == "/logg-inn/?next=/eksempel/A/"
    assert not CV.objects.exists()


def test_post_uten_csrf_avvises(emma):
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    assert client.post("/eksempel/A/").status_code == 403
    assert not CV.objects.exists()


def test_sendes_ikke_med_cache(innlogget):
    assert "no-store" in innlogget.post("/eksempel/A/")["Cache-Control"]


def test_to_brukere(client, emma, jonas):
    CV.objects.create(bruker=jonas, filnavn="jonas.txt", fil=b"Jonas", tekst="Jonas")
    client.force_login(emma)
    client.post("/eksempel/B/")
    assert CV.objects.get(bruker=emma).filnavn == "cv.txt"
    assert CV.objects.get(bruker=jonas).tekst == "Jonas"

    client.force_login(jonas)
    html = client.get("/cv/").content.decode()
    assert "<h1>Vil du bruke jonas.txt?</h1>" in html
    assert tekst_i_feltet(html) == "Jonas"


@pytest.mark.parametrize("par", PAR_I_TESTMODUS)
def test_teksten_fra_feltet_med_crlf_gir_referanseteksten(innlogget, par):
    # Nettleseren sender tekstfeltet tilbake med \r\n som linjeskift (AD-6).
    # B/cv.txt kan selv ha \r\n (git på Windows), så alle linjeskift blir
    # \n først.
    innlogget.post(f"/eksempel/{par}/")
    tekst = tekst_i_feltet(innlogget.get("/cv/").content.decode())
    tekst = tekst.replace("\r\n", "\n").replace("\n", "\r\n")
    assert normaliser(tekst) == normaliser(referansetekst(par))
