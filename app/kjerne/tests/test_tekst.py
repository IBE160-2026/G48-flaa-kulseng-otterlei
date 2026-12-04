"""AD-6: normaliser(tekst) gjør tekst lik før sammenligning og hashing."""

import unicodedata

from kjerne.tekst import normaliser


def test_eksempelet_i_spec_en():
    assert normaliser("  a \r\nb\r\r\n\n\nc  ") == "a\nb\n\nc"


def test_nfd_blir_nfc():
    nfd = unicodedata.normalize("NFD", "Søknad på bokmål")
    assert nfd != "Søknad på bokmål"
    assert normaliser(nfd) == "Søknad på bokmål"


def test_crlf_gir_det_samme_som_lf():
    assert normaliser("a\r\nb\r\n\r\nc") == normaliser("a\nb\n\nc") == "a\nb\n\nc"


def test_cr_alene_blir_linjeskift():
    assert normaliser("a\rb") == "a\nb"


def test_mellomrom_pa_slutten_av_linjene_fjernes():
    assert normaliser("a  \nb\t\nc") == "a\nb\nc"


def test_hardt_mellomrom_pa_slutten_av_linjene_fjernes():
    assert normaliser("a \nb   \nc") == "a\nb\nc"


def test_mellomrom_forst_pa_linjene_beholdes():
    assert normaliser("a\n  b") == "a\n  b"


def test_tre_eller_flere_linjeskift_blir_to():
    assert normaliser("a\n\n\nb") == "a\n\nb"
    assert normaliser("a\n\n\n\n\n\nb") == "a\n\nb"
    assert normaliser("a\n\nb") == "a\n\nb"


def test_linjer_med_bare_mellomrom_regnes_som_tomme():
    assert normaliser("a\n  \n \n\nb") == "a\n\nb"


def test_mellomrom_forst_og_sist_fjernes():
    assert normaliser("\n\n  a b  \n\n") == "a b"


def test_tom_tekst():
    assert normaliser("") == ""
    assert normaliser(" \r\n ") == ""
