"""FR-11, FR-14, FR-18, NFR-3 – NFR-7, AD-8 – AD-10, AD-12, AD-17, AD-20, UX-DR15, UX-DR18, UX-DR29 – UX-DR32, UX-DR35: CV-forslagene i steg 3 (story 6.2).

Matrisen i spec-en for story 6.2: knappen før og etter forslagene, et kall med
`falsk_ki` (Post/Redirect/Get, kort, merke, `lang`, `mangler` fra
`samle_mangler` og escaping), eksempel A med den ekte `TestmodusKlient`,
forslag som vises uten nytt kall også med et brev, et nytt kall som bare
overskriver `CVForbedring`, merknaden når `del_av_cv` ikke står i CV-en
(issue #97), hver KI-feil med sin melding, opptatt lås, egen CV i testmodus,
analysen byttet ut mens KI-kallet gikk, `POST` uten analyse og to brukere.
Fra gjennomgangen av 6.2 kommer KI-varselet uten gap-analyse, CSRF,
kryptering i databasen, KI-feil etter at analysen ble slettet og CV slettet
mens steg 3 lastes. NFR-7 (tastatur, 360 px, mørk modus) sjekkes for hånd
etter testplanen. KI-klienten byttes bare med `falsk_ki` (AD-17).
"""

import re
from html import unescape

import pytest
from django.db import connection
from django.test import Client, override_settings

from analyse.models import Analyse, Brev, CVForbedring, KIStatus
from analyse.tjenester import bruk_eksempelpar, lag_cv_forbedring
from dokumenter.models import CV
from ki.eksempelpar import hent_eksempelpar
from ki.modeller import CVForbedringer, CVForslag, GapAnalyse, Krav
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

pytestmark = pytest.mark.django_db

URL = "/resultat/cv-forbedring/"
STEG3 = "/resultat/"
# Etter et vellykket kall hopper siden til kortet (Ole 2026-12-09).
TIL_KORTET = "/resultat/#cv-forslag-tittel"
CV_TEKST = "Emma Haugen\n\nFerdigheter: Python og Git. Bachelorprosjekt i Python med Flask."
ANNONSE = "Vi søker en junior utvikler med Python, Git og SQL, og førerkort klasse B."
GAP = GapAnalyse(
    krav=[
        Krav(krav="Python", status="matcher", begrunnelse="Står i CV-en."),
        Krav(krav="SQL", status="mangler", begrunnelse="Står ikke i CV-en."),
        Krav(krav="Førerkort klasse B", status="mangler", begrunnelse="Står ikke i CV-en."),
    ]
)
NOKKELORD = {"funnet": ["python", "git"], "mangler": ["sql", "docker"], "andel": 0.5}
FORSLAG = CVForbedringer(
    forslag=[
        CVForslag(
            del_av_cv="Bachelorprosjekt i Python med Flask.",
            forslag="Flytt prosjektet øverst, siden annonsen ber om Python.",
        ),
        CVForslag(
            del_av_cv="Ferdigheter: Python og Git.",
            forslag="Har du erfaring med SQL? I så fall bør det stå i CV-en.",
        ),
    ]
)
NYE = CVForbedringer(
    forslag=[CVForslag(del_av_cv="Python og Git", forslag="Nevn Git i prosjektet.")]
)


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


def lag_analyse(bruker, *, tekst=CV_TEKST, sprak="nb", gap=GAP, ki_status=KIStatus.OK):
    cv = CV.objects.create(bruker=bruker, filnavn="cv.txt", fil=b"CV", tekst=tekst)
    return Analyse.objects.create(
        cv=cv,
        sprak=sprak,
        annonse=ANNONSE,
        nokkelordresultat=NOKKELORD,
        gap_analyse=gap.model_dump(mode="json") if gap is not None else None,
        ki_status=ki_status,
    )


@pytest.fixture
def analyse(emma):
    return lag_analyse(emma)


def forslagsrader(html: str) -> list[tuple[str, str, bool]]:
    """(utdrag, forslag, har merknad) for hvert CV-forslag, i rekkefølgen på siden."""
    rader = re.findall(r'<li class="cv-forslag-rad">(.*?)</li>', html, flags=re.S)
    resultat = []
    for rad in rader:
        utdrag = re.search(r'<p class="cv-forslag-utdrag">«(.*?)»</p>', rad, flags=re.S)
        tekst = re.search(r'<p class="cv-forslag-tekst" lang="\w+">(.*?)</p>', rad, flags=re.S)
        resultat.append(
            (unescape(utdrag.group(1)), unescape(tekst.group(1)), "cv-forslag-merknad" in rad)
        )
    return resultat


def knappen(html: str) -> str | None:
    """Teksten på knappen i skjemaet til /resultat/cv-forbedring/, eller None."""
    treff = re.search(
        r'<form class="cv-forslag-skjema" method="post" action="/resultat/cv-forbedring/">'
        r'.*?<button type="submit" class="knapp knapp--sekundaer" data-ki '
        r'aria-describedby="cv-ventetid">(.*?)</button>',
        html,
        flags=re.S,
    )
    return treff.group(1) if treff else None


# Knappen og kortet (FR-18, UX-DR18, UX-DR30, beslutningen om knappestilen)


def test_uten_forslag_star_knappen_under_nokkelordkortet(innlogget, analyse):
    html = innlogget.get(STEG3).content.decode()
    assert knappen(html) == meldinger.CV_FORSLAG_VIS
    assert html.index("nokkelord-tittel") < html.index('class="cv-forslag-skjema"')
    assert 'id="cv-ventetid"' in html
    assert meldinger.CV_FORSLAG_TITTEL not in html
    # Én hovedknapp per steg: knappen er ikke en hovedknapp (Ole 2026-12-09).
    assert "knapp--hoved" not in html


def test_knappen_lager_forslagene_og_sender_til_steg_3(innlogget, analyse, falsk_ki):
    klient = falsk_ki(svar={"cv_forbedring": FORSLAG})
    respons = innlogget.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == TIL_KORTET
    assert klient.kall == [
        (
            "cv_forbedring",
            {
                "cv_tekst": CV_TEKST,
                "annonse": ANNONSE,
                "sprak": "nb",
                "mangler": ["docker", "Førerkort klasse B", "SQL"],
            },
        )
    ]
    lagret = CVForbedring.objects.get(analyse=analyse)
    assert lagret.forslag == [f.model_dump(mode="json") for f in FORSLAG.forslag]


def test_steg_3_viser_forslagene_i_kortet(innlogget, emma, falsk_ki):
    lag_analyse(emma, sprak="en")
    falsk_ki(svar={"cv_forbedring": FORSLAG})
    innlogget.post(URL)
    html = innlogget.get(STEG3).content.decode()
    assert forslagsrader(html) == [
        ("Bachelorprosjekt i Python med Flask.", FORSLAG.forslag[0].forslag, False),
        ("Ferdigheter: Python og Git.", FORSLAG.forslag[1].forslag, False),
    ]
    # Bare forslaget har lang etter språket. Utdraget er et sitat fra CV-en,
    # som kan være skrevet på et annet språk (gjennomgangen av 6.2).
    assert '<ul class="cv-forslag">' in html
    assert html.count('<p class="cv-forslag-tekst" lang="en">') == 2
    assert '<p class="cv-forslag-utdrag">' in html
    assert re.search(
        r'<h2 id="cv-forslag-tittel">Forslag til CV-en</h2>\s*<span class="ki-merke">Laget av KI</span>',
        html,
    )
    assert meldinger.KI_VARSEL in html
    assert html.index("nokkelord-tittel") < html.index("cv-forslag-tittel")
    assert html.index("cv-forslag-tittel") < html.index('class="cv-forslag-skjema"')


def test_ki_teksten_escapes(innlogget, analyse, falsk_ki):
    falsk_ki(
        svar={
            "cv_forbedring": CVForbedringer(
                forslag=[CVForslag(del_av_cv="<b>Python</b>", forslag="<script>x</script>")]
            )
        }
    )
    innlogget.post(URL)
    html = innlogget.get(STEG3).content.decode()
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "&lt;b&gt;Python&lt;/b&gt;" in html


def test_tom_forslagsliste_gir_kortet_med_meldingen(innlogget, analyse, falsk_ki):
    falsk_ki(svar={"cv_forbedring": CVForbedringer(forslag=[])})
    innlogget.post(URL)
    html = innlogget.get(STEG3).content.decode()
    assert meldinger.CV_FORSLAG_INGEN in html
    assert knappen(html) == meldinger.CV_FORSLAG_NYE


@override_settings(TESTMODUS=True)
def test_eksempel_a_gir_de_lagrede_forslagene(innlogget, emma):
    bruk_eksempelpar(emma, "A")
    innlogget.post(
        "/analyse/",
        {"annonse": hent_eksempelpar("A").annonse.strip(), "sprak": "nb", "onskede_nokkelord": ""},
    )
    assert innlogget.post(URL)["Location"] == TIL_KORTET
    lagret = CVForbedring.objects.get()
    assert lagret.forslag, "eksempel A skal ha minst ett lagret forslag"
    html = innlogget.get(STEG3).content.decode()
    rader = forslagsrader(html)
    assert [utdrag for utdrag, _, _ in rader] == [f["del_av_cv"] for f in lagret.forslag]
    # Alle utdragene i de lagrede svarene står i CV-en (sjekket i 6.1).
    assert not any(merknad for _, _, merknad in rader)


# Forslag fra før (AD-8)


def test_forslag_fra_for_vises_uten_nytt_kall_ogsa_med_brev(innlogget, analyse, falsk_ki):
    CVForbedring.objects.create(
        analyse=analyse, forslag=[f.model_dump(mode="json") for f in FORSLAG.forslag]
    )
    Brev.objects.create(analyse=analyse, avsnitt=["Hei."])
    klient = falsk_ki()
    html = innlogget.get(STEG3).content.decode()
    assert len(forslagsrader(html)) == 2
    assert knappen(html) == meldinger.CV_FORSLAG_NYE
    assert klient.kall == []


def test_nye_forslag_overskriver_bare_cv_forbedring(innlogget, analyse, falsk_ki):
    gammel = CVForbedring.objects.create(
        analyse=analyse, forslag=[f.model_dump(mode="json") for f in FORSLAG.forslag]
    )
    brev = Brev.objects.create(analyse=analyse, avsnitt=["Hei."])
    falsk_ki(svar={"cv_forbedring": NYE})
    innlogget.post(URL)
    assert CVForbedring.objects.count() == 1
    assert CVForbedring.objects.get().pk == gammel.pk
    assert CVForbedring.objects.get().forslag == [NYE.forslag[0].model_dump(mode="json")]
    assert Brev.objects.get().pk == brev.pk
    assert Brev.objects.get().avsnitt == ["Hei."]
    naa = Analyse.objects.get()
    assert naa.pk == analyse.pk
    assert naa.annonse == ANNONSE
    assert naa.nokkelordresultat == NOKKELORD


# Sitat som ikke står i CV-en (issue #97, beslutningen om merknaden)


@pytest.mark.parametrize(
    ("utdrag", "merknad"),
    [
        ("Bachelorprosjekt i Python med Flask.", False),
        ("Bachelorprosjekt i Python med Flask.  \r\n", False),
        ("Fem års erfaring med SQL", True),
        ("", True),
        ("   ", True),
    ],
)
def test_merknad_nar_utdraget_ikke_star_i_cv_en(innlogget, analyse, utdrag, merknad):
    CVForbedring.objects.create(
        analyse=analyse, forslag=[{"del_av_cv": utdrag, "forslag": "Et forslag."}]
    )
    html = innlogget.get(STEG3).content.decode()
    assert forslagsrader(html)[0][2] is merknad
    assert (meldinger.CV_SITAT_IKKE_FUNNET in unescape(html)) is merknad
    if merknad:
        assert '<p class="cv-forslag-merknad" lang="nb">' in html


# KI-feil (NFR-5, AD-12, AD-20, UX-DR29, UX-DR31)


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
def test_ki_feil_viser_steg_3_med_meldingen_og_beholder_forslagene(
    innlogget, analyse, falsk_ki, feil, melding
):
    CVForbedring.objects.create(
        analyse=analyse, forslag=[f.model_dump(mode="json") for f in FORSLAG.forslag]
    )
    brev = Brev.objects.create(analyse=analyse, avsnitt=["Hei."])
    falsk_ki(feil=feil)
    respons = innlogget.post(URL)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert "Noe må rettes" in html
    assert unescape(melding) in unescape(html)
    assert "<title>Feil: " in html
    assert len(forslagsrader(html)) == 2
    assert CVForbedring.objects.get().forslag == [
        f.model_dump(mode="json") for f in FORSLAG.forslag
    ]
    # Analysen og brevet er urørt (NFR-5, AD-8).
    naa = Analyse.objects.get()
    assert naa.pk == analyse.pk
    assert naa.annonse == ANNONSE
    assert naa.nokkelordresultat == NOKKELORD
    assert Brev.objects.get().pk == brev.pk
    assert Brev.objects.get().avsnitt == ["Hei."]


@override_settings(TESTMODUS=False)
def test_ki_feil_beholder_kortet_lag_soknad_med_valgene(innlogget, analyse, falsk_ki):
    # Feilen legges på BrevSkjema, så kortet «Hvordan vil du ha søknaden?»
    # (story 5.4) står med valgene fra det siste brevet (fletting av 4.2).
    Brev.objects.create(analyse=analyse, avsnitt=["Hei."], tone="uformell", svarform="kun_forslag")
    falsk_ki(feil=KITidsavbrudd())
    html = innlogget.post(URL).content.decode()
    assert unescape(meldinger.KI_FEILET) in unescape(html)
    assert 'action="/resultat/brev/"' in html
    assert re.search(r'name="tone" value="uformell"[^>]*\bchecked\b', html)
    assert re.search(r'name="svarform" value="kun_forslag"[^>]*\bchecked\b', html)
    assert 'name="fra" value="steg3"' in html


def test_tidsavbrudd_lagrer_ingenting(emma, analyse, falsk_ki):
    """Kriteriet flyttet fra story 6.1: `falsk_ki(feil=KITidsavbrudd())` lagrer ingenting (AD-17)."""
    falsk_ki(feil=KITidsavbrudd())
    with pytest.raises(BrukerFeil) as unntak:
        lag_cv_forbedring(emma)
    assert unntak.value.melding == meldinger.KI_FEILET
    assert not CVForbedring.objects.exists()


def test_opptatt_las_gir_meldingen_uten_ki_kall(innlogget, emma, analyse, falsk_ki):
    klient = falsk_ki(svar={"cv_forbedring": FORSLAG})
    with ki_las(emma.pk):
        respons = innlogget.post(URL)
    assert respons.status_code == 200
    assert meldinger.KI_OPPTATT in unescape(respons.content.decode())
    assert klient.kall == []
    assert not CVForbedring.objects.exists()


# Egen CV i testmodus (FR-11, UX-DR32)


@override_settings(TESTMODUS=True)
def test_egen_cv_i_testmodus_viser_ikke_knappen(innlogget, emma):
    lag_analyse(emma, gap=None, ki_status=KIStatus.IKKE_I_TESTMODUS)
    html = innlogget.get(STEG3).content.decode()
    assert knappen(html) is None
    assert "/resultat/cv-forbedring/" not in html


def test_egen_cv_i_testmodus_gir_meldingen_og_lagrer_ingenting(innlogget, emma, falsk_ki):
    lag_analyse(emma, gap=None, ki_status=KIStatus.IKKE_I_TESTMODUS)
    klient = falsk_ki(feil=IkkeITestmodus())
    respons = innlogget.post(URL)
    assert respons.status_code == 200
    assert meldinger.IKKE_I_TESTMODUS in unescape(respons.content.decode())
    # Uten gap-analyse lages `mangler` bare av nøkkelordene (Ole 2026-12-09).
    assert klient.kall[0][1]["mangler"] == ["docker", "sql"]
    assert not CVForbedring.objects.exists()


# Analysen byttet ut eller borte (AD-8, AD-22)


def test_ny_analyse_mens_ki_kallet_gikk_lagrer_ingenting(innlogget, emma, analyse, falsk_ki):
    klient = falsk_ki()

    def ny_analyse(cv_tekst, annonse, sprak, mangler):
        Analyse.objects.filter(pk=analyse.pk).delete()
        Analyse.objects.create(cv=analyse.cv, annonse="En annen annonse")
        return FORSLAG

    klient.cv_forbedring = ny_analyse
    respons = innlogget.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == STEG3
    assert not CVForbedring.objects.exists()


def test_analysen_slettet_mens_ki_kallet_gikk_lagrer_ingenting(innlogget, emma, analyse, falsk_ki):
    klient = falsk_ki()

    def ny_cv_tekst(cv_tekst, annonse, sprak, mangler):
        # Ny CV-tekst sletter analysen (AD-8).
        Analyse.objects.filter(pk=analyse.pk).delete()
        return FORSLAG

    klient.cv_forbedring = ny_cv_tekst
    respons = innlogget.post(URL)
    assert respons["Location"] == "/analyse/"
    assert not CVForbedring.objects.exists()


def test_post_uten_analyse_sender_til_siste_steg_uten_ki_kall(innlogget, emma, falsk_ki):
    CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst=CV_TEKST)
    klient = falsk_ki(svar={"cv_forbedring": FORSLAG})
    respons = innlogget.post(URL)
    assert respons["Location"] == "/analyse/"
    assert klient.kall == []


def test_bare_post_og_innlogging(client, innlogget, analyse):
    # Etter en KI-feil står brukeren på adressen. GET sender til steg 3 i
    # stedet for å gi 405 (gjennomgangen av 6.2).
    respons = innlogget.get(URL)
    assert respons.status_code == 302
    assert respons["Location"] == STEG3
    assert innlogget.put(URL).status_code == 405
    client.logout()
    assert client.post(URL).status_code == 302
    assert client.post(URL)["Location"].startswith("/logg-inn/")


# Tilgang (FR-14, AD-10)


def test_bruker_1_ser_aldri_forslagene_til_bruker_2(innlogget, emma, falsk_ki):
    lag_analyse(emma)
    bruker2 = Bruker.objects.create_user("ola@eksempel.no", "hemmelig2")
    analyse2 = lag_analyse(bruker2)
    CVForbedring.objects.create(
        analyse=analyse2,
        forslag=[{"del_av_cv": "Hemmelig utdrag", "forslag": "Hemmelig forslag"}],
    )
    html = innlogget.get(STEG3).content.decode()
    assert "Hemmelig" not in html
    assert forslagsrader(html) == []
    assert knappen(html) == meldinger.CV_FORSLAG_VIS
    assert 'action="/resultat/cv-forbedring/"' in html


# Fra gjennomgangen av 6.2


@pytest.mark.parametrize("gap", [None, GapAnalyse(krav=[])])
def test_ki_varselet_star_ogsa_uten_gap_analyse(innlogget, emma, gap):
    """Bare CV-forslagene slår på KI-varselet når gap-analysen er tom eller mangler (NFR-4, AD-5)."""
    analyse = lag_analyse(emma, gap=gap)
    CVForbedring.objects.create(
        analyse=analyse, forslag=[f.model_dump(mode="json") for f in FORSLAG.forslag]
    )
    html = innlogget.get(STEG3).content.decode()
    assert "Krav i annonsen" not in html
    assert meldinger.KI_VARSEL in html
    assert html.index(meldinger.KI_VARSEL) < html.index("cv-forslag-tittel")


def test_post_med_csrf_fra_steg_3_lager_forslagene(emma, analyse, falsk_ki):
    falsk_ki(svar={"cv_forbedring": FORSLAG})
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    html = client.get(STEG3).content.decode()
    skjema = re.search(r'<form class="cv-forslag-skjema".*?</form>', html, flags=re.S).group(0)
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', skjema).group(1)
    respons = client.post(URL, {"csrfmiddlewaretoken": token})
    assert respons.status_code == 302
    assert respons["Location"] == TIL_KORTET
    assert CVForbedring.objects.exists()


def test_post_uten_csrf_avvises(emma, analyse, falsk_ki):
    klient = falsk_ki(svar={"cv_forbedring": FORSLAG})
    client = Client(enforce_csrf_checks=True)
    client.force_login(emma)
    assert client.post(URL).status_code == 403
    assert klient.kall == []
    assert not CVForbedring.objects.exists()


def test_forslagene_er_kryptert_i_databasen(innlogget, analyse, falsk_ki):
    falsk_ki(svar={"cv_forbedring": FORSLAG})
    innlogget.post(URL)
    with connection.cursor() as cursor:
        cursor.execute("SELECT forslag FROM analyse_cvforbedring")
        (forslag,) = cursor.fetchone()
    assert forslag.startswith("gAAAAA")
    assert "Bachelorprosjekt" not in forslag
    assert "Bachelorprosjekt" in dekrypter(forslag).decode("utf-8")


def test_ki_feil_etter_at_analysen_ble_slettet_sender_til_siste_steg(
    innlogget, analyse, falsk_ki
):
    klient = falsk_ki()

    def slett_og_feil(cv_tekst, annonse, sprak, mangler):
        Analyse.objects.filter(pk=analyse.pk).delete()
        raise KITidsavbrudd()

    klient.cv_forbedring = slett_og_feil
    respons = innlogget.post(URL)
    assert respons.status_code == 302
    assert respons["Location"] == "/analyse/"
    assert not CVForbedring.objects.exists()


def test_cv_slettet_mens_steg_3_lastes_gir_ingen_feil(emma, analyse, monkeypatch):
    """`_cv_forslag` tåler at CV-en er borte mellom spørringene (gjennomgangen av 6.2)."""
    from analyse import tjenester

    CVForbedring.objects.create(
        analyse=analyse, forslag=[f.model_dump(mode="json") for f in FORSLAG.forslag]
    )
    hent = CVForbedring.objects.filter

    def slett_cv_etterpa(*args, **kwargs):
        resultat = hent(*args, **kwargs).first()
        CV.objects.filter(pk=analyse.cv_id).delete()

        class Treff:
            def only(self, *felt):
                return self

            def first(self):
                return resultat

        return Treff()

    monkeypatch.setattr(CVForbedring.objects, "filter", slett_cv_etterpa)
    assert tjenester._cv_forslag(analyse) is None
