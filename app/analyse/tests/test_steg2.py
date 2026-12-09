"""FR-3, FR-4, NFR-3, NFR-4, AD-6, AD-10, AD-15, AD-20, AD-22, UX-DR7, UX-DR11 – UX-DR14, UX-DR33, UX-DR35: steg 2 på `/analyse/` (story 3.2).

Hele matrisen i spec-en for story 3.2: «Bruk denne og gå videre», uten CV,
utfylling fra eksempelparet og fra en lagret `Analyse`, annonse som er for
kort, for lang eller har `\\r\\n`, de ønskede nøkkelordene, ugyldig språk,
gyldig skjema og andre metoder. I tillegg: personvernpåminnelsen i KI-modus
og testmodus, attributtene fra `kjerne/grenser.py`, fremdriftslinjen (også i
steg 1, fra `analyse.context_processors`), og at annonsen ikke havner i
økten eller adressen (AD-10). Fra story 3.3 lagres et gyldig skjema og
sender til steg 3, og analysen fyller inn steg 2. Det testes også i
`test_steg3.py`.
Testene logger inn med `force_login`.
"""

import logging
import re
from html import unescape

import pytest
from django.test import override_settings

from analyse.forms import AnnonseSkjema, del_opp_nokkelord
from analyse.models import Analyse, Brev
from analyse.tjenester import bruk_eksempelpar, steg2_startverdier
from dokumenter.models import CV
from ki.eksempelpar import hent_eksempelpar
from kjerne import meldinger
from kjerne.grenser import ANNONSE_MAKS, ANNONSE_MIN, ONSKEDE_NOKKELORD_MAKS
from kontoer.models import Bruker

pytestmark = pytest.mark.django_db

URL = "/analyse/"
GYLDIG = "Vi søker en junior utvikler med Python og SQL. " * 4  # 192 tegn


@pytest.fixture
def emma():
    return Bruker.objects.create_user("emma@eksempel.no", "hemmelig1")


@pytest.fixture
def innlogget(client, emma):
    client.force_login(emma)
    return client


@pytest.fixture
def med_cv(emma):
    return CV.objects.create(bruker=emma, filnavn="cv.txt", fil=b"CV", tekst="Emma Haugen\n\nPython")


def send(client, annonse=GYLDIG, sprak="nb", onskede=""):
    return client.post(URL, {"annonse": annonse, "sprak": sprak, "onskede_nokkelord": onskede})


def annonsefelt(html: str) -> str:
    treff = re.search(r'<textarea name="annonse"[^>]*>(.*?)</textarea>', html, flags=re.S)
    assert treff, "Fant ikke annonsefeltet"
    return unescape(treff.group(1)).removeprefix("\n")


def feltfeil(html: str, felt: str) -> list[str]:
    blokk = re.search(rf'<div id="id_{felt}_error">(.*?)</div>', html, flags=re.S)
    return re.findall(r'<p class="feltfeil">(.*?)</p>', blokk.group(1)) if blokk else []


def oppsummering(html: str) -> str:
    blokk = re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S)
    return blokk.group(0) if blokk else ""


# Adressen, metodene og veien hit


def test_adressen_og_fremdriftslinjen_peker_hit():
    from django.urls import reverse

    from kjerne.fremdrift import STEG

    assert reverse("analyse:annonse") == URL == str(STEG[1].sti)


def test_bruk_denne_og_ga_videre_sender_til_steg_2(innlogget, med_cv):
    respons = innlogget.post("/cv/tekst/", {"tekst": med_cv.tekst})
    assert respons.status_code == 302
    assert respons["Location"] == URL


def test_besokende_sendes_til_logg_inn(client):
    assert client.get(URL)["Location"] == "/logg-inn/?next=/analyse/"


@pytest.mark.parametrize("metode", ["get", "post"])
def test_uten_cv_til_steg_1(innlogget, metode):
    respons = getattr(innlogget, metode)(URL)
    assert respons.status_code == 302
    assert respons["Location"] == "/cv/"


@pytest.mark.parametrize("innlogget_bruker", [True, False])
def test_andre_metoder_gir_405(client, emma, innlogget_bruker):
    if innlogget_bruker:
        client.force_login(emma)
    assert client.put(URL).status_code == 405
    assert client.delete(URL).status_code == 405


def test_siden_har_never_cache(innlogget, med_cv):
    assert "no-store" in innlogget.get(URL)["Cache-Control"]


# Siden


@override_settings(TESTMODUS=False)
def test_steg_2_viser_skjemaet(innlogget, med_cv):
    respons = innlogget.get(URL)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert "<title>Steg 2 av 4: Annonse og valg – Søknadshjelpen</title>" in html
    assert "<h1>Hvilken stilling søker du?</h1>" in html
    # novalidate: feilene vises med oppsummeringen, ikke nettleserens bobler (UX-DR33)
    assert '<form method="post" action="/analyse/" novalidate>' in html
    assert '<label for="id_annonse">Stillingsannonse</label>' in html
    felt = re.search(r'<textarea name="annonse"[^>]*>', html).group(0)
    # Ikke maxlength: nettleseren ville kuttet en lang annonse uten å si fra
    assert "maxlength" not in felt
    assert f'minlength="{ANNONSE_MIN}"' in felt
    assert "required" in felt
    # Kravet til lengden står før brukeren skriver (M-12), koblet til feltet
    assert 'aria-describedby="id_annonse_helptext"' in felt
    assert '<p class="hjelpetekst" id="id_annonse_helptext">Mellom 100 og 15\u00a0000 tegn.</p>' in html
    assert annonsefelt(html) == ""
    # Språket i en fieldset med legend, norsk forhåndsvalgt (UX-DR13)
    fieldset = re.search(r'<fieldset class="valg".*?</fieldset>', html, flags=re.S).group(0)
    assert "<legend>Språk i svaret fra KI</legend>" in fieldset
    assert re.search(r'<input type="radio" name="sprak" value="nb"[^>]*checked', fieldset)
    assert not re.search(r'<input type="radio" name="sprak" value="en"[^>]*checked', fieldset)
    assert '<label for="id_sprak_1">Engelsk</label>' in fieldset
    assert '<label for="id_onskede_nokkelord">Ønskede nøkkelord (valgfritt)</label>' in html
    assert f"Skill med komma. Maks {ONSKEDE_NOKKELORD_MAKS}." in html
    # Tegntelleren er skjult til skriptet viser den (UX-DR12, UX-DR36)
    assert re.search(r'<p class="hjelpetekst tegnteller"[^>]*data-teller-for="id_annonse"[^>]*data-maks="15000" hidden>', html)
    assert '<script src="/static/js/tegnteller.js" defer></script>' in html
    # Knapperaden: Tilbake til steg 1 og Analyser med KI-venting (story 4.2, UX-DR30)
    assert '<a class="knapp knapp--sekundaer" href="/cv/">Tilbake</a>' in html
    assert (
        '<button type="submit" class="knapp knapp--hoved" data-ki '
        'aria-describedby="ki-ventetid">Analyser</button>'
    ) in html


def test_fremdriftslinjen_har_steg_2_aktivt(innlogget, med_cv):
    html = innlogget.get(URL).content.decode()
    assert '<a class="fremdrift-celle" href="/cv/">' in html
    aktivt = re.search(r'<li class="fremdrift-steg fremdrift-steg--aktivt" aria-current="step">.*?</li>', html, flags=re.S)
    assert "Annonse og valg" in aktivt.group(0)
    assert '<a class="fremdrift-celle" href="/resultat/">' not in html


@override_settings(TESTMODUS=False)
def test_personvernpaminnelsen_i_ki_modus(innlogget, med_cv):
    html = innlogget.get(URL).content.decode()
    assert (
        f'<div class="melding"><p>{meldinger.PERSONVERN_PAMINNELSE} '
        f'<a href="/min-konto/">{meldinger.PERSONVERN_LES_MER}</a></p></div>'
    ) in html
    assert meldinger.TESTMODUS_PAMINNELSE not in html
    # Rett over «Analyser» (UX-DR14)
    assert html.index(meldinger.PERSONVERN_LES_MER) < html.index(">Analyser</button>")
    assert html.index('<fieldset class="valg"') < html.index(meldinger.PERSONVERN_LES_MER)


@override_settings(TESTMODUS=True)
def test_personvernpaminnelsen_i_testmodus(innlogget, med_cv):
    html = innlogget.get(URL).content.decode()
    assert f'<div class="melding"><p>{meldinger.TESTMODUS_PAMINNELSE}</p></div>' in html
    assert meldinger.PERSONVERN_PAMINNELSE not in html


def test_tekstene_i_meldinger():
    assert meldinger.ANNONSE_FOR_KORT == "Annonsen må ha minst 100 tegn."
    assert meldinger.ANNONSE_FOR_LANG == "Annonsen kan ha maks 15\u00a0000 tegn."
    assert meldinger.TESTMODUS_PAMINNELSE == (
        "Testmodus: ingenting sendes til KI-tjenesten. Appen bruker lagrede svar."
    )
    assert "Claude fra Anthropic" in meldinger.PERSONVERN_PAMINNELSE


# Utfylling (UX-DR11, UX-DR12, AD-6, AD-22)


@override_settings(TESTMODUS=True)
@pytest.mark.parametrize("par", ["A", "B", "C"])
def test_annonsen_til_eksempelparet_fylles_inn(innlogget, emma, par):
    bruk_eksempelpar(emma, par)
    html = innlogget.get(URL).content.decode()
    assert annonsefelt(html) == hent_eksempelpar(par).annonse.strip()
    assert re.search(r'<input type="radio" name="sprak" value="nb"[^>]*checked', html)
    assert meldinger.ANALYSEN_ERSTATTES not in html


@override_settings(TESTMODUS=True)
def test_endret_eksempel_cv_gir_tomt_felt(innlogget, emma):
    cv = bruk_eksempelpar(emma, "A")
    cv.tekst += "\nSertifikat klasse B"
    cv.save()
    assert annonsefelt(innlogget.get(URL).content.decode()) == ""


def test_lagret_analyse_fyller_inn_skjemaet_og_gir_varselet(innlogget, med_cv):
    Analyse.objects.create(
        cv=med_cv, sprak="en", annonse="Vi søker <b>en</b> utvikler.", onskede_nokkelord=["Jira", "C#"]
    )
    html = innlogget.get(URL).content.decode()
    assert re.search(r'<input type="radio" name="sprak" value="en"[^>]*checked', html)
    assert not re.search(r'<input type="radio" name="sprak" value="nb"[^>]*checked', html)
    assert f"<p>{meldinger.ANALYSEN_ERSTATTES}</p>" in html
    assert html.index(meldinger.ANALYSEN_ERSTATTES) < html.index(">Analyser</button>")
    # Annonsen og de ønskede nøkkelordene fylles inn fra analysen (story 3.3).
    assert annonsefelt(html) == "Vi søker <b>en</b> utvikler."
    assert "<b>en</b>" not in html
    assert 'value="Jira, C#"' in html


def test_ingen_startverdier_uten_cv(emma):
    # CV-en kan være slettet i en annen fane etter sjekken i viewet.
    assert steg2_startverdier(emma) == {}


@override_settings(TESTMODUS=True)
def test_analysen_gar_foran_eksempelparet(emma):
    cv = bruk_eksempelpar(emma, "A")
    Analyse.objects.create(cv=cv, sprak="en", annonse="Annonsen fra analysen")
    assert steg2_startverdier(emma) == {
        "annonse": "Annonsen fra analysen",
        "sprak": "en",
        "onskede_nokkelord": "",
    }


def test_varselet_vises_ogsa_med_brev(innlogget, med_cv):
    # Med et brev har brukeren mest å miste.
    Brev.objects.create(analyse=Analyse.objects.create(cv=med_cv))
    html = innlogget.get(URL).content.decode()
    assert f"<p>{meldinger.ANALYSEN_ERSTATTES}</p>" in html
    assert html.index(meldinger.ANALYSEN_ERSTATTES) < html.index(">Analyser</button>")


@pytest.mark.parametrize("med_brev", [False, True], ids=["analyse", "brev"])
def test_fremdriftslinjen_lenker_til_stegene_som_finnes(innlogget, med_cv, med_brev):
    analyse = Analyse.objects.create(cv=med_cv)
    if med_brev:
        Brev.objects.create(analyse=analyse)
    html = innlogget.get(URL).content.decode()
    assert '<a class="fremdrift-celle" href="/cv/">' in html
    assert '<a class="fremdrift-celle" href="/resultat/">' in html
    assert ('<a class="fremdrift-celle" href="/resultat/brev/">' in html) is med_brev


def test_nul_tegn_gir_meldingen_fra_meldinger(innlogget, med_cv):
    respons = send(innlogget, annonse=GYLDIG + "\x00", onskede="Django\x00")
    assert respons.status_code == 200
    skjema = respons.context["skjema"]
    assert skjema.errors["annonse"] == [meldinger.UGYLDIG_TEGN]
    assert skjema.errors["onskede_nokkelord"] == [meldinger.UGYLDIG_TEGN]


def test_ingen_varsel_uten_analyse(innlogget, med_cv):
    assert meldinger.ANALYSEN_ERSTATTES not in innlogget.get(URL).content.decode()


# Annonsen (FR-3, UX-DR33, AD-20)


@pytest.mark.parametrize(
    ("annonse", "melding"),
    [
        pytest.param("", meldinger.ANNONSE_FOR_KORT, id="tom"),
        pytest.param(" " * 120, meldinger.ANNONSE_FOR_KORT, id="bare mellomrom"),
        pytest.param("a" * (ANNONSE_MIN - 1), meldinger.ANNONSE_FOR_KORT, id="99 tegn"),
        pytest.param("  " + "a" * (ANNONSE_MIN - 1) + "  ", meldinger.ANNONSE_FOR_KORT, id="99 tegn med mellomrom"),
        pytest.param("a" * (ANNONSE_MAKS + 1), meldinger.ANNONSE_FOR_LANG, id="15 001 tegn"),
    ],
)
def test_ugyldig_annonse_vises_pa_nytt_med_feil(innlogget, med_cv, annonse, melding):
    respons = send(innlogget, annonse=annonse)
    assert respons.status_code == 200
    html = respons.content.decode()
    assert html.startswith("<!doctype html>")
    assert "<title>Feil: Steg 2 av 4" in html
    assert feltfeil(html, "annonse") == [melding]
    assert f'<li><a href="#id_annonse">{melding}</a></li>' in oppsummering(html)
    assert annonsefelt(html) == annonse
    assert not Analyse.objects.exists()


@pytest.mark.parametrize(
    "annonse",
    [
        pytest.param("a" * ANNONSE_MIN, id="100 tegn"),
        pytest.param("  " + "a" * ANNONSE_MAKS + "  \n", id="15 000 tegn med mellomrom"),
        # 150 linjer på 99 tegn med 149 linjeskift mellom og 1 tegn til slutt:
        # 15 000 tegn når linjeskiftet telles som ett, 15 149 med CRLF som to.
        pytest.param("\r\n".join(["a" * 99] * 150) + "a", id="15 000 tegn med CRLF"),
        pytest.param("\r".join(["a" * 99] * 150) + "a", id="15 000 tegn med CR"),
    ],
)
def test_annonse_pa_grensene_er_gyldig(annonse):
    skjema = AnnonseSkjema({"annonse": annonse, "sprak": "nb"})
    assert skjema.is_valid(), skjema.errors
    assert "\r" not in skjema.cleaned_data["annonse"]
    assert len(skjema.cleaned_data["annonse"]) <= ANNONSE_MAKS


def test_15_000_tegn_med_crlf_er_akkurat_pa_grensen():
    annonse = "\r\n".join(["a" * 99] * 150) + "a"
    skjema = AnnonseSkjema({"annonse": annonse, "sprak": "nb"})
    assert skjema.is_valid()
    assert len(skjema.cleaned_data["annonse"]) == ANNONSE_MAKS
    skjema = AnnonseSkjema({"annonse": annonse + "a", "sprak": "nb"})
    assert skjema.errors["annonse"] == [meldinger.ANNONSE_FOR_LANG]


def test_gyldig_skjema_sender_til_steg_3(innlogget, med_cv):
    # Fra story 3.3: Post/Redirect/Get til steg 3. Resten testes i test_steg3.py.
    respons = send(innlogget, sprak="en", onskede="Django, Jira")
    assert respons.status_code == 302
    assert respons["Location"] == "/resultat/"
    analyse = Analyse.objects.get()
    assert (analyse.annonse, analyse.sprak, analyse.onskede_nokkelord) == (GYLDIG.strip(), "en", ["Django", "Jira"])
    assert CV.objects.get().tekst == med_cv.tekst


def test_ugyldig_skjema_beholder_en_lagret_analyse(innlogget, med_cv):
    Brev.objects.create(analyse=Analyse.objects.create(cv=med_cv, annonse="Den gamle"))
    assert send(innlogget, annonse="for kort").status_code == 200
    assert Analyse.objects.get().annonse == "Den gamle"
    assert Brev.objects.exists()


@pytest.mark.parametrize(
    ("annonse", "status"), [("HEMMELIG-ANNONSE " * 10, 302), ("HEMMELIG", 200)], ids=["gyldig", "for kort"]
)
def test_annonsen_havner_ikke_i_okten_meldingene_eller_loggen(innlogget, med_cv, caplog, annonse, status):
    caplog.set_level(logging.DEBUG)
    respons = send(innlogget, annonse=annonse)
    assert respons.status_code == status
    if status == 302:
        assert respons["Location"] == "/resultat/"
        respons = innlogget.get(respons["Location"])
    assert "HEMMELIG" not in str(dict(innlogget.session.items()))
    assert all("HEMMELIG" not in str(melding) for melding in respons.context["messages"])
    assert "HEMMELIG" not in caplog.text


# Språket (FR-4, AD-16)


@pytest.mark.parametrize("sprak", ["de", ""])
def test_ugyldig_sprak_gir_melding_ved_feltet(innlogget, med_cv, sprak):
    respons = send(innlogget, sprak=sprak)
    html = respons.content.decode()
    assert respons.status_code == 200
    assert feltfeil(html, "sprak") == [meldinger.SPRAK_UGYLDIG]
    assert f'<li><a href="#id_sprak">{meldinger.SPRAK_UGYLDIG}</a></li>' in oppsummering(html)
    assert '<fieldset class="valg" id="id_sprak" tabindex="-1" aria-describedby="id_sprak_error">' in html


# De ønskede nøkkelordene (AD-7, AD-15)


@pytest.mark.parametrize(
    ("tekst", "forventet"),
    [
        ("Django, django\nSQL,, ", ["Django", "SQL"]),
        ("", []),
        (" , \r\n ,", []),
        ("Machine   learning,  Power BI ", ["Machine learning", "Power BI"]),
        ("SQL\r\nsql\rPython", ["SQL", "Python"]),
        ("Straße, STRASSE", ["Straße"]),
        ("Django; SQL;C#", ["Django", "SQL", "C#"]),
        ("-, --, ..., Git", ["Git"]),
    ],
)
def test_nokkelordene_deles_opp_og_duplikater_fjernes(tekst, forventet):
    assert del_opp_nokkelord(tekst) == forventet
    skjema = AnnonseSkjema({"annonse": GYLDIG, "sprak": "nb", "onskede_nokkelord": tekst})
    assert skjema.is_valid(), skjema.errors
    assert skjema.cleaned_data["onskede_nokkelord"] == forventet


def test_maks_antall_nokkelord_er_gyldig_og_duplikater_teller_ikke():
    ord_ = [f"ord{i}" for i in range(ONSKEDE_NOKKELORD_MAKS)]
    tekst = ", ".join(ord_ + [o.upper() for o in ord_])
    skjema = AnnonseSkjema({"annonse": GYLDIG, "sprak": "nb", "onskede_nokkelord": tekst})
    assert skjema.is_valid(), skjema.errors
    assert skjema.cleaned_data["onskede_nokkelord"] == ord_


def test_for_mange_nokkelord_gir_melding_ved_feltet(innlogget, med_cv):
    tekst = ", ".join(f"ord{i}" for i in range(ONSKEDE_NOKKELORD_MAKS + 1))
    respons = send(innlogget, onskede=tekst)
    html = respons.content.decode()
    assert respons.status_code == 200
    assert feltfeil(html, "onskede_nokkelord") == [meldinger.FOR_MANGE_NOKKELORD]
    assert meldinger.FOR_MANGE_NOKKELORD == "Du kan ha maks 20 ønskede nøkkelord."
    assert f'value="{tekst}"' in html


# Fremdriftslinjen i steg 1 får siste_steg fra analyse.context_processors (AD-22)


def test_steg_1_uten_cv_har_steg_2_last(innlogget):
    html = innlogget.get("/cv/").content.decode()
    assert '<a class="fremdrift-celle" href="/analyse/">' not in html
    assert "(ikke tilgjengelig ennå)" in html


def test_steg_1_med_cv_lenker_til_steg_2(innlogget, med_cv):
    html = innlogget.get("/cv/").content.decode()
    assert '<a class="fremdrift-celle" href="/analyse/">' in html
    assert '<a class="fremdrift-celle" href="/resultat/">' not in html


def test_steg_1_med_analyse_og_brev_lenker_til_steg_3_og_4(innlogget, med_cv):
    Brev.objects.create(analyse=Analyse.objects.create(cv=med_cv))
    html = innlogget.get("/cv/").content.decode()
    assert '<a class="fremdrift-celle" href="/resultat/">' in html
    assert '<a class="fremdrift-celle" href="/resultat/brev/">' in html


def test_context_processoren_sporr_ikke_databasen_uten_fremdriftslinje(client, emma, django_assert_max_num_queries):
    # Min konto har ingen fremdriftslinje, så siste_steg regnes aldri ut.
    client.force_login(emma)
    with django_assert_max_num_queries(3):
        assert client.get("/min-konto/").status_code == 200
