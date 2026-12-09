"""FR-2, FR-11, FR-14, FR-15, FR-19, FR-20, NFR-3, SM-8, AD-7, AD-8, AD-9, AD-10, AD-22, UX-DR17, UX-DR35: «Analyser» og steg 3 på `/resultat/` (story 3.3).

Hele matrisen i spec-en for story 3.3: «Analyser» med Post/Redirect/Get, ny
analyse som sletter den gamle med brevet, ugyldig skjema som beholder
analysen, annonse uten nøkkelord, ønskede nøkkelord, eksempel A mot
fasiten, egen CV i testmodus (fra story 4.2 med `IkkeITestmodus`), `/resultat/` uten analyse,
utfylling av steg 2, to brukere, rettet CV-tekst, ny innlogging og andre
metoder. I tillegg: krypterte felt (ingen klartekst i SQLite-fila),
resultatet leses tilbake som `Nokkelordresultat`, escaping, måleren og
`never_cache`. Testene logger inn med `force_login`, utenom testen av ny
innlogging.
"""

import re
import sqlite3
from html import unescape

import pytest
from django.db import connection
from django.test import override_settings

from analyse import tjenester
from analyse.models import Analyse, Brev, CVForbedring
from analyse.tjenester import bruk_eksempelpar, kjor_analyse
from dokumenter.models import CV
from ki.eksempelpar import hent_eksempelpar
from ki.port import IkkeITestmodus
from kjerne import meldinger
from kontoer.models import Bruker
from nokkelord.modeller import Nokkelordresultat

pytestmark = pytest.mark.django_db

URL = "/resultat/"
STEG2 = "/analyse/"
CV_TEKST = "Emma Haugen\n\nFerdigheter: Python og Excel"
ANNONSE = (
    "Vi søker en junior utvikler til teamet vårt i Molde. Du har erfaring med "
    "Python og SQL, og du liker å lære nye ting sammen med andre."
)
UTEN_NOKKELORD = (
    "Vi søker en blid og pålitelig person til et lite team. Du liker å samarbeide, "
    "er nysgjerrig og trives med varierte oppgaver i hverdagen."
)


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


@pytest.fixture
def med_cv(emma):
    return CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst=CV_TEKST)


def analyser(client, annonse=ANNONSE, sprak="nb", onskede=""):
    return client.post(STEG2, {"annonse": annonse, "sprak": sprak, "onskede_nokkelord": onskede})


def brikker(html: str, mangler: bool) -> list[str]:
    klasse = "brikke brikke--mangler" if mangler else "brikke"
    return [unescape(ord_) for ord_ in re.findall(rf'<li class="{klasse}">(.*?)</li>', html)]


# «Analyser» (FR-19, FR-20, AD-7, AD-8, UX-DR35)


def test_analyser_lagrer_og_sender_til_steg_3(innlogget, med_cv):
    respons = analyser(innlogget)
    assert respons.status_code == 302
    assert respons["Location"] == URL
    analyse = Analyse.objects.get(cv=med_cv)
    assert analyse.annonse == ANNONSE
    assert analyse.sprak == "nb"
    resultat = Nokkelordresultat.model_validate(analyse.nokkelordresultat)
    assert resultat == Nokkelordresultat(funnet=["Python"], mangler=["SQL"], andel=0.5)

    html = innlogget.get(URL).content.decode()
    assert "<title>Steg 3 av 4: Analyse – Søknadshjelpen</title>" in html
    assert "<h1>Slik matcher CV-en annonsen</h1>" in html
    assert '<h2 id="nokkelord-tittel">Nøkkelord</h2>' in html
    assert '<span class="ki-merke">Telt automatisk</span>' in html
    assert '<p class="maler-tekst">1 av 2 funnet</p>' in html
    assert '<div class="maler" aria-hidden="true">' in html
    assert '<div class="maler-fyll" style="width: 50%"></div>' in html
    assert brikker(html, mangler=False) == ["Python"]
    assert brikker(html, mangler=True) == ["SQL"]
    assert "Finnes i CV-en" in html and "Mangler i CV-en" in html
    # Egen CV i testmodus: TestmodusKlient gir IkkeITestmodus, så steg 3 har
    # ingen gap-analyse og ikke KI-varselet (story 4.3)
    assert meldinger.KI_VARSEL not in html
    assert '<a class="knapp knapp--sekundaer" href="/analyse/">Tilbake</a>' in html


def test_ny_analyse_sletter_den_gamle_brevet_og_cv_forslagene(innlogget, med_cv):
    gammel = Analyse.objects.create(cv=med_cv, annonse="Den gamle")
    Brev.objects.create(analyse=gammel)
    CVForbedring.objects.create(analyse=gammel)
    assert analyser(innlogget).status_code == 302
    assert not Analyse.objects.filter(pk=gammel.pk).exists()
    assert not Brev.objects.exists()
    assert not CVForbedring.objects.exists()
    assert Analyse.objects.get().annonse == ANNONSE


def test_ugyldig_skjema_beholder_analysen(innlogget, med_cv):
    Analyse.objects.create(cv=med_cv, annonse="Den gamle")
    respons = analyser(innlogget, annonse="a" * 50)
    assert respons.status_code == 200
    assert meldinger.ANNONSE_FOR_KORT in respons.content.decode()
    assert Analyse.objects.get().annonse == "Den gamle"


def test_annonse_uten_nokkelord_gir_meldingen(innlogget, med_cv):
    analyser(innlogget, annonse=UTEN_NOKKELORD)
    resultat = Analyse.objects.get().nokkelordresultat
    assert resultat == {"funnet": [], "mangler": [], "andel": 0.0}
    html = innlogget.get(URL).content.decode()
    assert f'<p>{meldinger.INGEN_NOKKELORD} <a href="/analyse/">Gå til steg 2</a></p>' in html
    assert 'class="maler' not in html
    assert '<span class="ki-merke">Telt automatisk</span>' in html


def test_onskede_nokkelord_kommer_med(innlogget, med_cv):
    analyser(innlogget, onskede="Jira, excel")
    analyse = Analyse.objects.get()
    assert analyse.onskede_nokkelord == ["Jira", "excel"]
    resultat = Nokkelordresultat.model_validate(analyse.nokkelordresultat)
    assert set(resultat.funnet) == {"Python", "Excel"}
    assert set(resultat.mangler) == {"SQL", "Jira"}
    html = innlogget.get(URL).content.decode()
    assert "2 av 4 funnet" in html
    # Sortert med casefold (AD-7)
    assert brikker(html, mangler=True) == ["Jira", "SQL"]


def test_nokkelordene_escapes(innlogget, med_cv):
    analyser(innlogget, onskede="<b>fet</b>")
    html = innlogget.get(URL).content.decode()
    assert "&lt;b&gt;fet&lt;/b&gt;" in html
    assert "<b>fet</b>" not in html


def test_steg_2_fylles_inn_fra_analysen(innlogget, med_cv):
    analyser(innlogget, sprak="en", onskede="Jira\nDocker")
    html = innlogget.get(STEG2).content.decode()
    felt = re.search(r'<textarea name="annonse"[^>]*>(.*?)</textarea>', html, flags=re.S)
    assert unescape(felt.group(1)).removeprefix("\n") == ANNONSE
    assert re.search(r'<input type="radio" name="sprak" value="en"[^>]*checked', html)
    assert 'value="Jira, Docker"' in html
    assert meldinger.ANALYSEN_ERSTATTES in html


def test_analyse_uten_resultat_viser_ingen_nokkelord(innlogget, med_cv):
    # Standardverdien tomt_nokkelordresultat() må kunne leses som Nokkelordresultat.
    Analyse.objects.create(cv=med_cv)
    respons = innlogget.get(URL)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert meldinger.INGEN_NOKKELORD in html
    assert 'class="maler' not in html


def test_cv_slettet_i_en_annen_fane_sender_til_steg_1(innlogget, med_cv, monkeypatch):
    # CV-en slettes mellom sjekken i viewet og kjor_analyse.
    def uten_cv(bruker, *args):
        CV.objects.filter(bruker=bruker).delete()
        return kjor_analyse(bruker, *args)

    monkeypatch.setattr(tjenester, "kjor_analyse", uten_cv)
    assert analyser(innlogget)["Location"] == "/cv/"
    assert not Analyse.objects.exists()


def test_kjor_analyse_uten_cv_lagrer_ingenting(emma):
    # CV-en kan være slettet i en annen fane etter sjekken i viewet.
    assert kjor_analyse(emma, ANNONSE, "nb", []) is None
    assert not Analyse.objects.exists()


# Eksempelparene og testmodus (SM-6, FR-11, UX-DR32)


@override_settings(TESTMODUS=True)
def test_eksempel_a_stemmer_med_fasiten(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    eksempel = hent_eksempelpar("A")
    analyser(innlogget, annonse=eksempel.annonse.strip())
    resultat = Nokkelordresultat.model_validate(Analyse.objects.get().nokkelordresultat)
    fasit = eksempel.fasit.nokkelord
    assert set(resultat.funnet) == set(fasit.funnet)
    assert set(resultat.mangler) == set(fasit.mangler)
    assert resultat.andel == pytest.approx(fasit.andel, abs=0.001)
    html = innlogget.get(URL).content.decode()
    assert set(brikker(html, mangler=True)) == set(fasit.mangler)


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_gir_nokkelordene(innlogget, med_cv, falsk_ki):
    # Fra story 4.2 kalles gap_analyse, og testmodus gir IkkeITestmodus for en
    # egen CV. Nøkkelordene vises likevel (story 4.3). Mer i test_gap_analyse.py.
    klient = falsk_ki(feil=IkkeITestmodus())
    assert analyser(innlogget)["Location"] == URL
    assert innlogget.get(URL).status_code == 200
    assert [operasjon for operasjon, _ in klient.kall] == ["gap_analyse"]


# Steget og tilgangen (FR-14, AD-10, AD-22)


def test_uten_analyse_til_steg_2(innlogget, med_cv):
    assert innlogget.get(URL)["Location"] == STEG2


def test_uten_cv_til_steg_1(innlogget):
    assert innlogget.get(URL)["Location"] == "/cv/"


def test_besokende_sendes_til_logg_inn(client):
    assert client.get(URL)["Location"] == "/logg-inn/?next=/resultat/"


@pytest.mark.parametrize("innlogget_bruker", [True, False])
def test_andre_metoder_gir_405(client, emma, innlogget_bruker):
    if innlogget_bruker:
        client.force_login(emma)
    assert client.post(URL).status_code == 405


def test_head_gir_200(innlogget, med_cv):
    analyser(innlogget)
    assert innlogget.head(URL).status_code == 200


def test_siden_har_never_cache(innlogget, med_cv):
    analyser(innlogget)
    assert "no-store" in innlogget.get(URL)["Cache-Control"]


def test_fremdriftslinjen_har_steg_3_aktivt(innlogget, med_cv):
    analyser(innlogget)
    html = innlogget.get(URL).content.decode()
    assert '<a class="fremdrift-celle" href="/cv/">' in html
    assert '<a class="fremdrift-celle" href="/analyse/">' in html
    aktivt = re.search(r'<li class="fremdrift-steg fremdrift-steg--aktivt" aria-current="step">.*?</li>', html, flags=re.S)
    assert "Analyse" in aktivt.group(0)
    assert '<a class="fremdrift-celle" href="/resultat/brev/">' not in html


def test_to_brukere_ser_bare_sin_egen_analyse(client, emma, med_cv):
    jonas = Bruker.objects.create_user("jonas@eksempel.no", "hemmelig2")
    CV.objects.create(bruker=jonas, filnavn="cv.txt", fil=b"CV", tekst="Jonas\n\nDocker")
    kjor_analyse(emma, ANNONSE, "nb", ["Emmasord"])
    kjor_analyse(jonas, ANNONSE, "nb", ["Jonasord"])
    for bruker, eget, annet in ((emma, "Emmasord", "Jonasord"), (jonas, "Jonasord", "Emmasord")):
        client.force_login(bruker)
        html = client.get(URL).content.decode()
        assert eget in html
        assert annet not in html
        # Ingen lenke på siden har en ID (AD-10). Bare README-lenken til GitHub
        # i testmodus (story 4.3) er unntatt, fordi den er en ekstern adresse.
        html = html.replace(meldinger.README_KI_MODUS_URL, "")
        assert not re.search(r'href="[^"]*\d', html)


def test_fremdriftslinjen_lenker_til_steg_4_med_brev(innlogget, med_cv):
    analyser(innlogget)
    Brev.objects.create(analyse=Analyse.objects.get())
    html = innlogget.get(URL).content.decode()
    assert '<a class="fremdrift-celle" href="/resultat/brev/">' in html


def test_analyse_slettet_underveis_gir_ikke_500(innlogget, med_cv, monkeypatch):
    # Analysen slettes i en annen fane mellom spørringene i steg3_kontekst.
    analyser(innlogget)
    monkeypatch.setattr(tjenester, "siste_steg", lambda bruker: 2)
    respons = innlogget.get(URL)
    assert respons.status_code == 200
    assert "Slik matcher CV-en annonsen" in respons.content.decode()


def test_steg_4_leser_ikke_annonsen_og_resultatet(innlogget, med_cv):
    # Kan annonsen, resultatet, gap-analysen og forklaringen ikke dekrypteres,
    # vises brevet likevel (forklaringen fra story 4.6, gjennomgangen av 4.6 del 2).
    analyser(innlogget)
    Brev.objects.create(analyse=Analyse.objects.get(), avsnitt=["Et avsnitt."])
    with connection.cursor() as cursor:
        cursor.execute(
            "UPDATE analyse_analyse SET annonse = 'ugyldig', onskede_nokkelord = 'ugyldig', "
            "nokkelordresultat = 'ugyldig', gap_analyse = 'ugyldig', forklaring = 'ugyldig'"
        )
    respons = innlogget.get("/resultat/brev/")
    assert respons.status_code == 200
    assert "Et avsnitt." in respons.content.decode()


def test_rettet_cv_tekst_sletter_analysen(innlogget, med_cv):
    analyser(innlogget)
    innlogget.post("/cv/tekst/", {"tekst": CV_TEKST + "\nSQL"})
    assert not Analyse.objects.exists()
    assert innlogget.get(URL)["Location"] == STEG2


def test_ny_innlogging_havner_i_steg_3(client, emma, med_cv):
    kjor_analyse(emma, ANNONSE, "nb", [])
    respons = client.post("/logg-inn/", {"username": "emma@eksempel.no", "password": "hemmelig1"}, follow=True)
    assert respons.redirect_chain[-1][0] == URL
    html = respons.content.decode()
    assert '<a class="fremdrift-celle" href="/cv/">' in html
    assert '<a class="fremdrift-celle" href="/analyse/">' in html


# Kryptering (FR-15, SM-8, AD-9)


def databasen_som_bytes(tmp_path) -> bytes:
    connection.ensure_connection()
    sti = tmp_path / "kopi.sqlite3"
    kopi = sqlite3.connect(sti)
    try:
        connection.connection.backup(kopi)
    finally:
        kopi.close()
    return sti.read_bytes()


# transaction=True, som i tests/test_slett_konto_data.py: uten den holder
# testtransaksjonen en lås, så kopieringen av databasen venter for alltid.
@pytest.mark.django_db(transaction=True)
def test_analysen_finnes_ikke_i_klartekst(emma, med_cv, tmp_path):
    kjor_analyse(emma, ANNONSE + " HEMMELIGANNONSE", "nb", ["Hemmeligord"])
    with connection.cursor() as cursor:
        cursor.execute("SELECT annonse, onskede_nokkelord, nokkelordresultat FROM analyse_analyse")
        rad = cursor.fetchone()
    assert all(kolonne.startswith("gAAAAA") for kolonne in rad)
    data = databasen_som_bytes(tmp_path)
    for klartekst in ("HEMMELIGANNONSE", "Hemmeligord", "Molde", '"funnet"', "andel"):
        assert klartekst.encode("utf-8") not in data
