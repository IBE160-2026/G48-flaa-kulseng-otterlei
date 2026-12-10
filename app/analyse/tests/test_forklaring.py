"""FR-10, FR-11, FR-21, NFR-3 – NFR-6, AD-7 – AD-10, AD-12, AD-17, AD-20, UX-DR15, UX-DR17, UX-DR30, UX-DR31: KI-forklaringen av nøkkelordanalysen i steg 3 (story 4.6 del 2).

Matrisen i spec-en for story 4.6 del 2: «Analyser» kjører forklaringen som
tredje steg med samme nøkkelordresultat som lagres, steg 3 viser den i en
lukket `<details>` med merke, `lang` og escaping, eksempel A med den ekte
`TestmodusKlient`, merknaden om egne nøkkelord i testmodus, egen CV i
testmodus uten forklaring, en forklaring som feiler, «Prøv forklaringen
igjen» som lykkes og som feiler, opptatt lås, et nytt trykk uten feil,
analysen byttet ut mens kallet gikk, en annonse uten nøkkelord, rader fra
før og `GET` på adressen. I tillegg CSRF, kryptering i databasen og to
brukere, som i 6.2. KI-klienten byttes bare med `falsk_ki` (AD-17).
"""

import re
from html import unescape

import pytest
from django.db import connection
from django.test import Client, override_settings

from analyse.models import Analyse, Brev, KIStatus
from analyse.tjenester import bruk_eksempelpar, kjor_analyse, lag_forklaring
from dokumenter.models import CV
from ki.eksempelpar import hent_eksempelpar
from ki.modeller import Forklaring, GapAnalyse, Krav, Omformulering
from ki.port import (
    IkkeITestmodus,
    KIForbruksgrense,
    KITidsavbrudd,
    KIUgyldigNokkel,
    KIUgyldigSvar,
    KIUtilgjengelig,
)
from kjerne import meldinger
from kjerne.feil import BrukerFeil
from kjerne.kryptering import dekrypter
from kjerne.las import ki_las
from kontoer.models import Bruker
from nokkelord.modeller import Nokkelordresultat

pytestmark = pytest.mark.django_db

URL = "/resultat/forklaring/"
STEG2 = "/analyse/"
STEG3 = "/resultat/"
# Etter et vellykket kall hopper siden til nøkkelordkortet, der forklaringen står.
TIL_KORTET = "/resultat/#nokkelord-tittel"
CV_TEKST = "Emma Haugen\n\nFerdigheter: Python og Git. Bachelorprosjekt i Python med Flask."
ANNONSE = (
    "Vi søker en junior utvikler til teamet vårt i Molde. Du har erfaring med "
    "Python, Git og SQL, og har førerkort klasse B."
)
GAP = GapAnalyse(
    krav=[
        Krav(krav="Python", status="matcher", begrunnelse="Står i CV-en."),
        Krav(krav="SQL", status="mangler", begrunnelse="Står ikke i CV-en."),
    ]
)
NOKKELORD = {"funnet": ["git", "python"], "mangler": ["sql"], "andel": 0.6667}
FORKLARING = Forklaring(
    forklaring="Andelen betyr at to av tre nøkkelord står i CV-en. Har du brukt SQL?",
    omformuleringer=[
        Omformulering(nokkelord="Git", forslag="Skriv at du brukte Git i bachelorprosjektet."),
    ],
)
NY = Forklaring(forklaring="En ny forklaring av nøkkelordene.", omformuleringer=[])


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


def lag_analyse(bruker, *, sprak="nb", gap=GAP, forklaring=None, ki_status=KIStatus.OK):
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst=CV_TEKST)
    return Analyse.objects.create(
        cv=cv,
        sprak=sprak,
        annonse=ANNONSE,
        nokkelordresultat=NOKKELORD,
        gap_analyse=gap.model_dump(mode="json") if gap is not None else None,
        forklaring=forklaring.model_dump(mode="json") if forklaring is not None else None,
        ki_status=ki_status,
    )


def analyser(client, annonse=ANNONSE, sprak="nb", onskede=""):
    return client.post(STEG2, {"annonse": annonse, "sprak": sprak, "onskede_nokkelord": onskede})


def details(html: str) -> str | None:
    """HTML-en i `<details class="forklaring">`, eller None."""
    treff = re.search(r'<details class="forklaring">(.*?)</details>', html, flags=re.S)
    return treff.group(1) if treff else None


def knappen(html: str) -> str | None:
    """Teksten på knappen i skjemaet til /resultat/forklaring/, eller None."""
    treff = re.search(
        r'<form class="forklaring-skjema" method="post" action="/resultat/forklaring/">'
        r'.*?<button type="submit" class="knapp knapp--sekundaer" data-ki '
        r'aria-describedby="forklaring-ventetid">(.*?)</button>',
        html,
        flags=re.S,
    )
    return treff.group(1) if treff else None


# «Analyser» (AD-7, AD-8)


def test_analyser_kjorer_forklaringen_med_resultatet_som_lagres(innlogget, med_cv, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP, "nokkelord_forklaring": FORKLARING})
    assert analyser(innlogget, sprak="en")["Location"] == STEG3
    assert [operasjon for operasjon, _ in klient.kall] == ["gap_analyse", "nokkelord_forklaring"]
    argumenter = klient.kall[1][1]
    assert argumenter["cv_tekst"] == CV_TEKST
    assert argumenter["annonse"] == ANNONSE
    assert argumenter["sprak"] == "en"
    analyse = Analyse.objects.get(cv=med_cv)
    # KI får resultatet bare for å forklare det, og det er det samme som lagres (AD-7).
    assert argumenter["resultat"] == Nokkelordresultat.model_validate(analyse.nokkelordresultat)
    assert analyse.ki_status == KIStatus.OK
    assert Forklaring.model_validate(analyse.forklaring) == FORKLARING


def test_forklaringen_feiler_lagrer_analysen_med_gap_analysen(innlogget, med_cv, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP, "nokkelord_forklaring": KITidsavbrudd()})
    assert analyser(innlogget)["Location"] == STEG3
    analyse = Analyse.objects.get(cv=med_cv)
    assert analyse.ki_status == KIStatus.FORKLARING_FEILET
    assert analyse.forklaring is None
    assert GapAnalyse.model_validate(analyse.gap_analyse) == GAP
    html = innlogget.get(STEG3).content.decode()
    assert "Krav i annonsen" in html
    assert "nokkelord-tittel" in html
    assert meldinger.FORKLARING_FEILET in html
    assert knappen(html) == meldinger.FORKLARING_PROV_IGJEN
    assert 'id="forklaring-ventetid"' in html
    assert details(html) is None


@pytest.mark.parametrize("hva", ["endret", "slettet"])
def test_cv_endret_mens_forklaringen_ble_laget_lagrer_ingenting(emma, med_cv, falsk_ki, hva):
    klient = falsk_ki(svar={"gap_analyse": GAP})

    def endre_cv(cv_tekst, annonse, sprak, resultat):
        cver = CV.objects.filter(pk=med_cv.pk)
        if hva == "endret":
            cver.update(tekst="En helt annen tekst")
        else:
            cver.delete()
        return FORKLARING

    klient.nokkelord_forklaring = endre_cv
    assert kjor_analyse(emma, ANNONSE, "nb", []) is None
    assert not Analyse.objects.exists()


def test_ingen_nokkelord_i_annonsen_gir_ingen_forklaring(innlogget, med_cv, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP})
    uten_nokkelord = (
        "Vi søker en hyggelig og blid person til kontoret vårt i sentrum. "
        "Du liker å møte folk og trives i et lite team."
    )
    assert analyser(innlogget, annonse=uten_nokkelord)["Location"] == STEG3
    assert [operasjon for operasjon, _ in klient.kall] == ["gap_analyse"]
    analyse = Analyse.objects.get(cv=med_cv)
    assert analyse.ki_status == KIStatus.OK
    assert analyse.forklaring is None


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_gir_ingen_forklaring(innlogget, med_cv, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": IkkeITestmodus()})
    analyser(innlogget)
    assert [operasjon for operasjon, _ in klient.kall] == ["gap_analyse"]
    analyse = Analyse.objects.get(cv=med_cv)
    assert analyse.ki_status == KIStatus.IKKE_I_TESTMODUS
    assert analyse.forklaring is None
    html = innlogget.get(STEG3).content.decode()
    assert details(html) is None
    assert knappen(html) is None


# Steg 3 (FR-21, UX-DR15, UX-DR17)


def test_steg_3_viser_forklaringen_i_lukket_details(innlogget, emma):
    lag_analyse(emma, sprak="en", forklaring=FORKLARING)
    html = innlogget.get(STEG3).content.decode()
    assert '<details class="forklaring">' in html
    assert "<details open" not in html
    innhold = details(html)
    assert f"<summary>{meldinger.FORKLARING_TITTEL}</summary>" in innhold
    assert '<span class="ki-merke">Laget av KI</span>' in innhold
    assert '<div class="forklaring-tekst" lang="en">' in innhold
    assert unescape(FORKLARING.forklaring) in unescape(innhold)
    assert '<ul class="forklaring-omformuleringer" lang="en">' in innhold
    assert "<strong>Git</strong>: Skriv at du brukte Git i bachelorprosjektet." in innhold
    # Forklaringen står i nøkkelordkortet, under brikkene.
    assert html.index("nokkelord-tittel") < html.index('<details class="forklaring">')
    assert html.index("Mangler i CV-en") < html.index('<details class="forklaring">')
    assert meldinger.KI_VARSEL in html
    assert knappen(html) is None


@pytest.mark.parametrize("gap", [None, GapAnalyse(krav=[])])
def test_ki_varselet_star_ogsa_uten_gap_analyse(innlogget, emma, gap):
    """Bare forklaringen slår på KI-varselet når gap-analysen er tom eller mangler (NFR-4, AD-5)."""
    lag_analyse(emma, gap=gap, forklaring=FORKLARING)
    html = innlogget.get(STEG3).content.decode()
    assert "Krav i annonsen" not in html
    assert meldinger.KI_VARSEL in html
    assert html.index(meldinger.KI_VARSEL) < html.index('<details class="forklaring">')


def test_uten_omformuleringer_star_ingen_liste(innlogget, emma):
    lag_analyse(emma, forklaring=NY)
    assert "forklaring-omformuleringer" not in innlogget.get(STEG3).content.decode()


def test_ki_teksten_escapes(innlogget, emma):
    lag_analyse(
        emma,
        forklaring=Forklaring(
            forklaring="<script>x</script>",
            omformuleringer=[Omformulering(nokkelord="<b>SQL</b>", forslag="<i>y</i>")],
        ),
    )
    html = innlogget.get(STEG3).content.decode()
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "&lt;b&gt;SQL&lt;/b&gt;" in html
    assert "&lt;i&gt;y&lt;/i&gt;" in html


def test_gammel_rad_uten_forklaring_viser_ingen_details_og_ingen_knapp(innlogget, emma):
    lag_analyse(emma)
    html = innlogget.get(STEG3).content.decode()
    assert details(html) is None
    assert knappen(html) is None
    assert meldinger.FORKLARING_FEILET not in html


@override_settings(TESTMODUS=True)
def test_eksempel_a_gir_den_lagrede_forklaringen_uten_merknad(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    analyser(innlogget, annonse=hent_eksempelpar("A").annonse.strip())
    analyse = Analyse.objects.get()
    assert analyse.ki_status == KIStatus.OK
    lagret = Forklaring.model_validate(analyse.forklaring)
    html = innlogget.get(STEG3).content.decode()
    assert lagret.forklaring
    assert lagret.forklaring in unescape(details(html))
    assert meldinger.TESTMODUS_EGNE_NOKKELORD not in html


@override_settings(TESTMODUS=True)
def test_egne_nokkelord_pa_eksempelpar_i_testmodus_gir_merknaden(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    analyser(innlogget, annonse=hent_eksempelpar("A").annonse.strip(), onskede="docker")
    analyse = Analyse.objects.get()
    assert analyse.onskede_nokkelord == ["docker"]
    assert analyse.forklaring is not None
    innhold = details(innlogget.get(STEG3).content.decode())
    assert (
        f'<p class="forklaring-merknad" lang="nb">{meldinger.TESTMODUS_EGNE_NOKKELORD}</p>'
        in innhold
    )


@override_settings(TESTMODUS=False)
def test_egne_nokkelord_i_ki_modus_gir_ingen_merknad(innlogget, med_cv, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP, "nokkelord_forklaring": FORKLARING})
    analyser(innlogget, onskede="docker")
    assert meldinger.TESTMODUS_EGNE_NOKKELORD not in innlogget.get(STEG3).content.decode()


# «Prøv forklaringen igjen» (AD-8, UX-DR31)


def test_prov_igjen_lykkes_og_endrer_bare_forklaringen(innlogget, emma, falsk_ki):
    analyse = lag_analyse(emma, sprak="en", ki_status=KIStatus.FORKLARING_FEILET)
    klient = falsk_ki(svar={"nokkelord_forklaring": NY})
    respons = innlogget.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == TIL_KORTET
    assert klient.kall == [
        (
            "nokkelord_forklaring",
            {
                "cv_tekst": CV_TEKST,
                "annonse": ANNONSE,
                "sprak": "en",
                "resultat": Nokkelordresultat.model_validate(NOKKELORD),
            },
        )
    ]
    etter = Analyse.objects.get(pk=analyse.pk)
    assert etter.ki_status == KIStatus.OK
    assert Forklaring.model_validate(etter.forklaring) == NY
    assert etter.gap_analyse == GAP.model_dump(mode="json")
    assert etter.nokkelordresultat == NOKKELORD
    html = innlogget.get(STEG3).content.decode()
    assert NY.forklaring in details(html)
    assert knappen(html) is None


@pytest.mark.parametrize(
    ("feil", "melding"),
    [
        (KITidsavbrudd(), meldinger.KI_FEILET),
        (KIUtilgjengelig(), meldinger.KI_FEILET),
        (KIUgyldigSvar(), meldinger.KI_FEILET),
        (KIForbruksgrense(), meldinger.KI_FORBRUKSGRENSE),
        (KIUgyldigNokkel(), meldinger.KI_UGYLDIG_NOKKEL),
        (IkkeITestmodus(), meldinger.IKKE_I_TESTMODUS),
    ],
)
def test_prov_igjen_feiler_viser_meldingen_og_knappen(innlogget, emma, falsk_ki, feil, melding):
    analyse = lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    falsk_ki(feil=feil)
    respons = innlogget.post(URL)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert unescape(melding) in unescape(html)
    assert meldinger.FORKLARING_FEILET in html
    assert knappen(html) == meldinger.FORKLARING_PROV_IGJEN
    etter = Analyse.objects.get(pk=analyse.pk)
    assert etter.ki_status == KIStatus.FORKLARING_FEILET
    assert etter.forklaring is None


def test_opptatt_las_gir_meldingen_uten_ki_kall(innlogget, emma, falsk_ki):
    lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    klient = falsk_ki(svar={"nokkelord_forklaring": NY})
    with ki_las(emma.pk):
        respons = innlogget.post(URL)
    assert respons.status_code == 200
    assert meldinger.KI_OPPTATT in respons.content.decode()
    assert klient.kall == []
    assert Analyse.objects.get().ki_status == KIStatus.FORKLARING_FEILET


def test_opptatt_las_gir_brukerfeil_i_tjenesten(emma, falsk_ki):
    lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    falsk_ki(svar={"nokkelord_forklaring": NY})
    with ki_las(emma.pk), pytest.raises(BrukerFeil):
        lag_forklaring(emma)


def test_prov_igjen_uten_feil_sender_til_siste_steg_uten_ki_kall(innlogget, emma, falsk_ki):
    analyse = lag_analyse(emma, forklaring=FORKLARING)
    klient = falsk_ki(svar={"nokkelord_forklaring": NY})
    assert innlogget.post(URL)["Location"] == STEG3
    # Med et brev er steg 4 det siste steget (AD-22).
    Brev.objects.create(analyse=analyse, avsnitt=["Hei."])
    assert innlogget.post(URL)["Location"] == "/resultat/brev/"
    assert klient.kall == []
    assert Forklaring.model_validate(Analyse.objects.get().forklaring) == FORKLARING


def test_prov_igjen_uten_analyse_sender_til_siste_steg(innlogget, med_cv, falsk_ki):
    klient = falsk_ki(svar={"nokkelord_forklaring": NY})
    assert innlogget.post(URL)["Location"] == STEG2
    assert klient.kall == []


def test_analysen_byttet_ut_mens_kallet_gikk_lagrer_ingenting(innlogget, emma, falsk_ki):
    analyse = lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    klient = falsk_ki()

    def ny_analyse(cv_tekst, annonse, sprak, resultat):
        # «Analyser» i en annen fane lager en ny analyse (AD-8).
        Analyse.objects.filter(pk=analyse.pk).delete()
        Analyse.objects.create(
            cv=CV.objects.get(), annonse=ANNONSE, ki_status=KIStatus.FORKLARING_FEILET
        )
        return NY

    klient.nokkelord_forklaring = ny_analyse
    respons = innlogget.post(URL)
    assert respons["Location"] == STEG3
    naa = Analyse.objects.get()
    assert naa.forklaring is None
    assert naa.ki_status == KIStatus.FORKLARING_FEILET


def test_bare_post_og_innlogging(client, innlogget, emma):
    lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    respons = innlogget.get(URL)
    assert respons.status_code == 302
    assert respons["Location"] == STEG3
    assert innlogget.put(URL).status_code == 405
    client.logout()
    assert client.post(URL)["Location"].startswith("/logg-inn/")


# Tilgang, CSRF og kryptering (FR-14, AD-9, AD-10)


def test_bruker_1_ser_aldri_forklaringen_til_bruker_2(innlogget, emma):
    lag_analyse(emma)
    bruker2 = Bruker.objects.create_user("ola@eksempel.no", "hemmelig2")
    lag_analyse(bruker2, forklaring=Forklaring(forklaring="Hemmelig forklaring", omformuleringer=[]))
    html = innlogget.get(STEG3).content.decode()
    assert "Hemmelig" not in html
    assert details(html) is None


def test_post_med_csrf_fra_steg_3_kjorer_forklaringen(emma, falsk_ki):
    lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    falsk_ki(svar={"nokkelord_forklaring": NY})
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    html = client.get(STEG3).content.decode()
    skjema = re.search(r'<form class="forklaring-skjema".*?</form>', html, flags=re.S).group(0)
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', skjema).group(1)
    respons = client.post(URL, {"csrfmiddlewaretoken": token})
    assert respons["Location"] == TIL_KORTET
    assert Analyse.objects.get().ki_status == KIStatus.OK


def test_post_uten_csrf_avvises(emma, falsk_ki):
    lag_analyse(emma, ki_status=KIStatus.FORKLARING_FEILET)
    klient = falsk_ki(svar={"nokkelord_forklaring": NY})
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    assert client.post(URL).status_code == 403
    assert klient.kall == []


def test_forklaringen_er_kryptert_i_databasen(emma):
    lag_analyse(emma, forklaring=FORKLARING)
    with connection.cursor() as cursor:
        cursor.execute("SELECT forklaring FROM analyse_analyse")
        (forklaring,) = cursor.fetchone()
    assert forklaring.startswith("gAAAAA")
    assert "bachelorprosjektet" not in forklaring
    assert "bachelorprosjektet" in dekrypter(forklaring).decode("utf-8")
