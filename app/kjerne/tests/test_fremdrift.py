"""UX-DR7, AD-22: fremdriftslinjen viser fullførte, aktive og låste steg."""

import re

import pytest
from django.template.loader import render_to_string

from kjerne.fremdrift import AKTIVT, FULLFORT, LAST, lag_fremdrift


def statuser(aktivt_steg, siste_steg):
    return [steg.status for steg in lag_fremdrift(aktivt_steg, siste_steg)]


def test_stegene_har_navn_kortnavn_og_sti_fra_ad22():
    steg = lag_fremdrift(1, 1)
    assert [(s.nr, s.navn, s.kortnavn, s.sti) for s in steg] == [
        (1, "CV", "CV", "/cv/"),
        (2, "Annonse og valg", "Annonse", "/analyse/"),
        (3, "Analyse", "Analyse", "/resultat/"),
        (4, "Søknad", "Søknad", "/resultat/brev/"),
    ]


@pytest.mark.parametrize(
    ("aktivt_steg", "siste_steg", "forventet"),
    [
        (1, 1, [AKTIVT, LAST, LAST, LAST]),
        (3, 3, [FULLFORT, FULLFORT, AKTIVT, LAST]),
        # Tilbake til steg 1: lenke når nr <= siste_steg og ikke aktivt
        (1, 3, [AKTIVT, FULLFORT, FULLFORT, LAST]),
        (2, 4, [FULLFORT, AKTIVT, FULLFORT, FULLFORT]),
        (4, 4, [FULLFORT, FULLFORT, FULLFORT, AKTIVT]),
    ],
)
def test_status_for_hvert_steg(aktivt_steg, siste_steg, forventet):
    assert statuser(aktivt_steg, siste_steg) == forventet


@pytest.mark.parametrize(
    ("aktivt_steg", "siste_steg"), [(0, 1), (5, 4), (1, 0), (1, 5), (3, 1), (4, 3)]
)
def test_steg_utenfor_1_til_4_gir_feil(aktivt_steg, siste_steg):
    with pytest.raises(ValueError):
        lag_fremdrift(aktivt_steg, siste_steg)


def celler(html: str) -> list[str]:
    """Innholdet i hver <li> i fremdriftslinjen."""
    return re.findall(r"<li\b.*?</li>", html, flags=re.S)


def tekst(html: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def test_maldelen_med_aktivt_steg_3_og_siste_steg_3():
    html = render_to_string(
        "felles/fremdriftslinje.html", {"aktivt_steg": 3, "siste_steg": 3}
    )
    steg1, steg2, steg3, steg4 = celler(html)

    assert '<a class="fremdrift-celle" href="/cv/">' in steg1
    assert tekst(steg1) == "Steg 1: CV CV (fullført)"
    assert '<a class="fremdrift-celle" href="/analyse/">' in steg2
    assert tekst(steg2) == "Steg 2: Annonse Annonse og valg (fullført)"

    assert 'aria-current="step"' in steg3
    assert "<a " not in steg3
    assert "(fullført)" not in steg3

    assert "<a " not in steg4
    assert '<span class="skjult">(ikke tilgjengelig ennå)</span>' in steg4
    assert html.count('aria-current="step"') == 1
    assert html.count('aria-hidden="true"></span>') == 4  # strekene er pynt


def test_maldelen_tilbake_til_steg_1():
    html = render_to_string(
        "felles/fremdriftslinje.html", {"aktivt_steg": 1, "siste_steg": 3}
    )
    steg1, steg2, steg3, steg4 = celler(html)
    assert 'aria-current="step"' in steg1 and "<a " not in steg1
    assert '<a class="fremdrift-celle" href="/analyse/">' in steg2
    assert "(fullført)" in steg2
    assert '<a class="fremdrift-celle" href="/resultat/">' in steg3
    assert "(fullført)" in steg3
    assert "<a " not in steg4
    assert "(ikke tilgjengelig ennå)" in steg4


def test_maldelen_uten_siste_steg_bruker_det_aktive():
    html = render_to_string("felles/fremdriftslinje.html", {"aktivt_steg": 3})
    steg1, steg2, steg3, steg4 = celler(html)
    for fullfort in (steg1, steg2):
        assert "<a " in fullfort and "(fullført)" in fullfort
    assert 'aria-current="step"' in steg3 and "<a " not in steg3
    assert "<a " not in steg4
    assert "(ikke tilgjengelig ennå)" in steg4


def test_siste_steg_0_er_ugyldig_og_ikke_tomt():
    with pytest.raises(ValueError):
        render_to_string("felles/fremdriftslinje.html", {"aktivt_steg": 1, "siste_steg": 0})


def test_kortnavnet_er_skjult_for_skjermlesere():
    html = render_to_string(
        "felles/fremdriftslinje.html", {"aktivt_steg": 2, "siste_steg": 2}
    )
    assert '<span class="fremdrift-kortnavn" aria-hidden="true">Annonse</span>' in html
    assert '<span class="fremdrift-navn">Annonse og valg</span>' in html
