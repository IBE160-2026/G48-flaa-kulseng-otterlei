"""FR-5, FR-10, FR-11, NFR-1 – NFR-6, AD-6, AD-8, AD-9, AD-12, AD-15, AD-17, AD-20, UX-DR15, UX-DR16, UX-DR29 – UX-DR32: gap-analysen i steg 3 (story 4.2) og egen CV i testmodus (story 4.3).

Matrisen i spec-en for story 4.2 og 4.3: gap-analysen med `falsk_ki` (rekkefølge,
oppsummering, merke, `lang`, KI-varsel og escaping), eksempel A med den ekte
`TestmodusKlient`, hver KI-feil med sin melding og en analyse fra før som
beholdes, opptatt lås, egen CV i testmodus med forklaringen, README-lenken
og «Prøv eksempel A», CV endret mens KI-kallet gikk, og en analyse fra før
story 4.2 uten gap-analyse. KI-klienten byttes bare med `falsk_ki` (AD-17).
"""

import re
import sqlite3
from html import unescape
from pathlib import Path

import pytest
from django.db import connection
from django.test import override_settings

from analyse.models import Analyse, Brev, KIStatus
from analyse.tjenester import bruk_eksempelpar, kjor_analyse
from dokumenter.models import CV
from ki.eksempelpar import hent_eksempelpar
from ki.modeller import Forklaring, GapAnalyse, Krav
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

URL = "/resultat/"
STEG2 = "/analyse/"
CV_TEKST = "Emma Haugen\n\nFerdigheter: Python og Git. Bachelorprosjekt i Python med Flask."
ANNONSE = (
    "Vi søker en junior utvikler til teamet vårt i Molde. Du har erfaring med "
    "Python, Git og SQL, og har førerkort klasse B."
)
GAP_A = GapAnalyse(
    krav=[
        Krav(krav="SQL", status="mangler", begrunnelse="Står ikke i CV-en."),
        Krav(krav="Python", status="matcher", begrunnelse="«Bachelorprosjekt i Python med Flask»"),
        Krav(krav="Førerkort klasse B", status="mangler", begrunnelse="Står ikke i CV-en."),
        Krav(krav="Git", status="matcher", begrunnelse="«Ferdigheter: Python og Git»"),
    ]
)
# Når gap-analysen lykkes, kjører «Analyser» også forklaringen (story 4.6).
FORKLARING = Forklaring(forklaring="To av fire nøkkelord står i CV-en.", omformuleringer=[])
README = Path(__file__).resolve().parents[3] / "README.md"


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


def analyser(client, annonse=ANNONSE, sprak="nb"):
    return client.post(STEG2, {"annonse": annonse, "sprak": sprak, "onskede_nokkelord": ""})


def kravrader(html: str) -> list[tuple[str, str]]:
    """(krav, status) for hver rad i kravlista, i rekkefølgen på siden."""
    rader = re.findall(
        r'<li class="kravrad kravrad--(\w+)">.*?<p class="kravrad-krav">(.*?) <span',
        html,
        flags=re.S,
    )
    return [(unescape(krav), status) for status, krav in rader]


# Gap-analysen (FR-5, UX-DR15, UX-DR16)


def test_analyser_kaller_gap_analyse_og_lagrer_svaret(innlogget, med_cv, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP_A, "nokkelord_forklaring": FORKLARING})
    assert analyser(innlogget, sprak="en")["Location"] == URL
    assert klient.kall[0] == (
        "gap_analyse",
        {"cv_tekst": CV_TEKST, "annonse": ANNONSE, "sprak": "en"},
    )
    # Forklaringen er tredje steg og testes i test_forklaring.py (story 4.6).
    assert [operasjon for operasjon, _ in klient.kall] == ["gap_analyse", "nokkelord_forklaring"]
    analyse = Analyse.objects.get(cv=med_cv)
    assert analyse.ki_status == KIStatus.OK
    assert GapAnalyse.model_validate(analyse.gap_analyse) == GAP_A


def test_steg_3_viser_kravene_med_matcher_forst(innlogget, med_cv, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP_A, "nokkelord_forklaring": FORKLARING})
    analyser(innlogget)
    html = innlogget.get(URL).content.decode()
    assert "2 av 4 krav dekket" in html
    assert kravrader(html) == [
        ("Python", "matcher"),
        ("Git", "matcher"),
        ("SQL", "mangler"),
        ("Førerkort klasse B", "mangler"),
    ]
    assert html.count("Matcher</span>") == 2
    assert html.count("Mangler</span>") == 2
    assert "«Bachelorprosjekt i Python med Flask»" in unescape(html)


def test_kortet_har_merke_lang_og_ki_varselet_over_nokkelordene(innlogget, med_cv, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP_A, "nokkelord_forklaring": FORKLARING})
    analyser(innlogget, sprak="en")
    html = innlogget.get(URL).content.decode()
    assert meldinger.KI_VARSEL in html
    assert "Laget av KI" in html
    assert '<ul class="kravliste" lang="en">' in html
    assert html.index(meldinger.KI_VARSEL) < html.index("Krav i annonsen") < html.index(
        "nokkelord-tittel"
    )


def test_ki_teksten_escapes(innlogget, med_cv, falsk_ki):
    falsk_ki(
        svar={
            "gap_analyse": GapAnalyse(
                krav=[Krav(krav="<b>SQL</b>", status="mangler", begrunnelse="<script>x</script>")]
            ),
            "nokkelord_forklaring": FORKLARING,
        }
    )
    analyser(innlogget)
    html = innlogget.get(URL).content.decode()
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "&lt;b&gt;SQL&lt;/b&gt;" in html


@override_settings(TESTMODUS=True)
def test_eksempel_a_gir_det_lagrede_svaret(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    analyser(innlogget, annonse=hent_eksempelpar("A").annonse.strip())
    analyse = Analyse.objects.get()
    assert analyse.ki_status == KIStatus.OK
    html = innlogget.get(URL).content.decode()
    assert "2 av 4 krav dekket" in html
    assert kravrader(html) == [
        ("Python", "matcher"),
        ("Git", "matcher"),
        ("SQL", "mangler"),
        ("Førerkort klasse B", "mangler"),
    ]


def test_analyse_fra_for_story_4_2_viser_bare_nokkelordene(innlogget, med_cv):
    Analyse.objects.create(cv=med_cv)
    html = innlogget.get(URL).content.decode()
    assert "Krav i annonsen" not in html
    assert meldinger.KI_VARSEL not in html
    assert meldinger.IKKE_I_TESTMODUS not in html


# KI-feil (NFR-5, AD-8, AD-20, UX-DR29, UX-DR31)


@pytest.mark.parametrize(
    ("feil", "melding"),
    [
        (KITidsavbrudd(), meldinger.KI_FEILET),
        (KIUtilgjengelig(), meldinger.KI_FEILET),
        (KIUgyldigSvar(), meldinger.KI_FEILET),
        (KIForbruksgrense(), meldinger.KI_FORBRUKSGRENSE),
        (KIUgyldigNokkel(), meldinger.KI_UGYLDIG_NOKKEL),
    ],
)
def test_ki_feil_viser_meldingen_og_beholder_analysen(innlogget, med_cv, falsk_ki, feil, melding):
    gammel = Analyse.objects.create(cv=med_cv, annonse="Den gamle annonsen")
    Brev.objects.create(analyse=gammel, avsnitt=["Hei"])
    falsk_ki(feil=feil)
    respons = analyser(innlogget)
    assert respons.status_code == 200
    html = unescape(respons.content.decode())
    assert "Noe må rettes" in html
    assert melding in html
    assert ANNONSE in html
    analyse = Analyse.objects.get()
    assert analyse.pk == gammel.pk
    assert analyse.annonse == "Den gamle annonsen"
    assert Brev.objects.filter(analyse=analyse).exists()


def test_ki_feil_uten_analyse_fra_for_lagrer_ingenting(innlogget, med_cv, falsk_ki):
    falsk_ki(feil=KITidsavbrudd())
    assert analyser(innlogget).status_code == 200
    assert not Analyse.objects.exists()


def test_opptatt_las_gir_meldingen_uten_ki_kall(innlogget, emma, med_cv, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP_A, "nokkelord_forklaring": FORKLARING})
    with ki_las(emma.pk):
        respons = analyser(innlogget)
    assert respons.status_code == 200
    assert meldinger.KI_OPPTATT in unescape(respons.content.decode())
    assert klient.kall == []
    assert not Analyse.objects.exists()


@override_settings(TESTMODUS=False)
def test_analyser_har_jobber_knappen(innlogget, med_cv):
    html = innlogget.get(STEG2).content.decode()
    assert re.search(r'<button type="submit" class="knapp knapp--hoved" data-ki[^>]*>Analyser', html)
    assert 'id="ki-ventetid"' in html


def test_cv_endret_mens_ki_kallet_gikk_lagrer_ingenting(emma, med_cv, falsk_ki):
    klient = falsk_ki(svar={"nokkelord_forklaring": FORKLARING})

    def endre_cv(cv_tekst, annonse, sprak):
        CV.objects.filter(pk=med_cv.pk).update(tekst="En helt annen tekst")
        return GAP_A

    klient.gap_analyse = endre_cv
    assert kjor_analyse(emma, ANNONSE, "nb", []) is None
    assert not Analyse.objects.exists()


def test_cv_slettet_mens_ki_kallet_gikk_lagrer_ingenting(emma, med_cv, falsk_ki):
    klient = falsk_ki(svar={"nokkelord_forklaring": FORKLARING})

    def slett_cv(cv_tekst, annonse, sprak):
        CV.objects.filter(pk=med_cv.pk).delete()
        return GAP_A

    klient.gap_analyse = slett_cv
    assert kjor_analyse(emma, ANNONSE, "nb", []) is None
    assert not Analyse.objects.exists()


# Egen CV i testmodus (story 4.3, FR-11, UX-DR32)


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_lagrer_nokkelordene_uten_ki_felt(innlogget, med_cv):
    # Den ekte TestmodusKlient gir IkkeITestmodus for en CV som ikke er et par.
    assert analyser(innlogget)["Location"] == URL
    analyse = Analyse.objects.get()
    assert analyse.ki_status == KIStatus.IKKE_I_TESTMODUS
    assert analyse.gap_analyse is None
    assert "Python" in analyse.nokkelordresultat["funnet"]


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_viser_forklaringen_og_prov_eksempel_a(innlogget, med_cv, falsk_ki):
    falsk_ki(feil=IkkeITestmodus())
    analyser(innlogget)
    html = innlogget.get(URL).content.decode()
    assert meldinger.IKKE_I_TESTMODUS in html
    assert f'<a href="{meldinger.README_KI_MODUS_URL}">{meldinger.README_KI_MODUS_TEKST}</a>' in html
    assert "nokkelord-tittel" in html
    assert meldinger.KI_VARSEL not in html
    assert '<form method="post" action="/eksempel/A/">' in html
    # Varselet står over knappen og er koblet til den (UX-DR11, PR #154).
    assert f'<p id="eksempel-erstatter">{meldinger.EKSEMPEL_ERSTATTER}</p>' in html
    assert re.search(
        r'class="knapp knapp--hoved" aria-describedby="eksempel-erstatter">Prøv eksempel A</button>',
        html,
    )


@override_settings(TESTMODUS=True)
def test_prov_eksempel_a_gir_steg_1_med_teksten_til_a(innlogget, emma, med_cv, falsk_ki):
    falsk_ki(feil=IkkeITestmodus())
    analyser(innlogget)
    respons = innlogget.post("/eksempel/A/")
    assert respons["Location"] == "/cv/"
    eksempel = hent_eksempelpar("A")
    assert CV.objects.get(bruker=emma).filnavn == eksempel.cv_fil.name
    assert not Analyse.objects.exists()


@override_settings(TESTMODUS=False)
def test_utsatt_feil_testmodustekst_i_ki_modus_uten_prov_eksempel_a(innlogget, med_cv):
    # Viser dagens oppførsel for den utsatte feilen i deferred-work.md (spec
    # 4.2): en analyse fra testmodus viser testmodusteksten også i KI-modus.
    # Testen sjekker at «Prøv eksempel A» ikke vises, fordi den gir 404 i
    # KI-modus. Rettes feilen, skal teksten-sjekken her endres.
    Analyse.objects.create(cv=med_cv, ki_status=KIStatus.IKKE_I_TESTMODUS)
    html = innlogget.get(URL).content.decode()
    assert meldinger.IKKE_I_TESTMODUS in html
    assert "/eksempel/A/" not in html


def test_readme_har_overskriften_lenken_peker_pa():
    tekst = README.read_text(encoding="utf-8")
    assert meldinger.README_KI_MODUS_OVERSKRIFT in tekst.splitlines()
    # Ankeret slik GitHub lager det: små bokstaver og bindestrek for mellomrom.
    anker = meldinger.README_KI_MODUS_OVERSKRIFT.lstrip("# ").lower().replace(" ", "-")
    assert meldinger.README_KI_MODUS_URL.endswith("#" + anker)
    assert "ANTHROPIC_API_KEY" in tekst


def test_tom_gap_analyse_gir_ikke_kravkortet(innlogget, med_cv, falsk_ki):
    falsk_ki(svar={"gap_analyse": GapAnalyse(krav=[]), "nokkelord_forklaring": FORKLARING})
    analyser(innlogget)
    html = innlogget.get(URL).content.decode()
    assert "Krav i annonsen" not in html
    assert "0 av 0" not in html


# Kryptering (AD-9, FR-15, gjennomgangen av PR #154). transaction=True, som i
# test_steg3.py, så kopieringen av databasen ikke venter på testtransaksjonen.


@pytest.mark.django_db(transaction=True)
def test_gap_analysen_finnes_ikke_i_klartekst(emma, med_cv, falsk_ki, tmp_path):
    falsk_ki(
        svar={
            "gap_analyse": GapAnalyse(
                krav=[Krav(krav="Hemmeligkrav", status="matcher", begrunnelse="«Hemmeligsitat»")]
            ),
            "nokkelord_forklaring": FORKLARING,
        }
    )
    kjor_analyse(emma, ANNONSE, "nb", [])
    with connection.cursor() as cursor:
        cursor.execute("SELECT gap_analyse FROM analyse_analyse")
        (kolonne,) = cursor.fetchone()
    assert kolonne.startswith("gAAAAA")
    connection.ensure_connection()
    sti = tmp_path / "kopi.sqlite3"
    kopi = sqlite3.connect(sti)
    try:
        connection.connection.backup(kopi)
    finally:
        kopi.close()
    data = sti.read_bytes()
    for klartekst in ("Hemmeligkrav", "Hemmeligsitat", "begrunnelse", '"matcher"'):
        assert klartekst.encode("utf-8") not in data


# Eksempel-CV med en annen annonse (gjennomgangen av PR #154)


@override_settings(TESTMODUS=True)
def test_eksempel_cv_med_annen_annonse_ber_om_annonsen_til_eksempelet(innlogget, emma):
    bruk_eksempelpar(emma, "B")
    analyser(innlogget)  # ANNONSE hører ikke til B
    assert Analyse.objects.get().ki_status == KIStatus.IKKE_I_TESTMODUS
    html = unescape(innlogget.get(URL).content.decode())
    assert meldinger.IKKE_I_TESTMODUS_ANNEN_ANNONSE.format(par="B") in html
    assert meldinger.IKKE_I_TESTMODUS not in html
    assert meldinger.README_KI_MODUS_URL not in html
    assert "/eksempel/A/" not in html
    assert '<a class="knapp knapp--sekundaer" href="/analyse/">Tilbake</a>' in html


# AD-12: KI-kallet går utenfor databasetransaksjonen (gjennomgangen av PR #154).
# transaction=True, fordi testene ellers alltid kjører i en transaksjon.


@pytest.mark.django_db(transaction=True)
def test_ki_kallet_gar_utenfor_transaksjonen(emma, med_cv, falsk_ki):
    # Forklaringen fra story 4.6 kjøres etter gap-analysen i samme ki_las.
    klient = falsk_ki(svar={"nokkelord_forklaring": FORKLARING})
    i_transaksjon = []

    def gap_analyse(cv_tekst, annonse, sprak):
        i_transaksjon.append(connection.in_atomic_block)
        return GAP_A

    klient.gap_analyse = gap_analyse
    assert kjor_analyse(emma, ANNONSE, "nb", []) is not None
    assert i_transaksjon == [False]
