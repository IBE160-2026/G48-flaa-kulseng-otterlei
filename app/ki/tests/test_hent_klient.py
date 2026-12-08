"""FR-9, AD-3, AD-14, AD-17: ki.hent_klient() og fiksturen falsk_ki."""

import inspect

import pytest
from django.test import override_settings

import ki
from ki.modeller import Brev, Innstillinger
from ki.claude_klient import ClaudeKlient
from ki.port import KIFeil, KIKlient, KITidsavbrudd
from ki.testmodus_klient import TestmodusKlient


def test_i_testmodus_gir_hent_klient_testmodus_klienten():
    assert isinstance(ki.hent_klient(), TestmodusKlient)


@override_settings(TESTMODUS=False, ANTHROPIC_API_KEY="sk-ant-testnokkel")
def test_i_ki_modus_gir_hent_klient_claude_klienten():
    assert isinstance(ki.hent_klient(), ClaudeKlient)


@override_settings(TESTMODUS=False)
def test_overstyringen_brukes_ogsa_i_ki_modus(falsk_ki):
    klient = falsk_ki()
    assert ki.hent_klient() is klient


def test_falsk_ki_gir_svaret_og_husker_kallet(falsk_ki):
    brev = Brev(svarform="fullt_utkast", avsnitt=["Hei."], punkter=[])
    klient = falsk_ki(svar={"brev": brev})
    innstillinger = Innstillinger(
        sprak="nb", tone="formell", svarform="fullt_utkast", onskede_nokkelord=[]
    )

    assert ki.hent_klient() is klient
    assert isinstance(klient, KIKlient)
    assert ki.hent_klient().brev("CV", "Annonse", innstillinger, ["SQL"]) is brev
    assert klient.kall == [
        (
            "brev",
            {
                "cv_tekst": "CV",
                "annonse": "Annonse",
                "innstillinger": innstillinger,
                "mangler": ["SQL"],
            },
        )
    ]


def test_falsk_ki_kaster_feilen(falsk_ki):
    klient = falsk_ki(feil=KITidsavbrudd())
    with pytest.raises(KITidsavbrudd):
        ki.hent_klient().gap_analyse("CV", "Annonse", "nb")
    assert issubclass(KITidsavbrudd, KIFeil)
    assert [operasjon for operasjon, _ in klient.kall] == ["gap_analyse"]


def test_falsk_ki_uten_svar_for_operasjonen_sier_fra(falsk_ki):
    falsk_ki(svar={})
    with pytest.raises(AssertionError, match="cv_forbedring"):
        ki.hent_klient().cv_forbedring("CV", "Annonse", "nb", [])


def test_overstyringen_fjernes_nar_testen_rydder_opp(falsk_ki, monkeypatch):
    # falsk_ki bruker monkeypatch, så undo() gjør det samme som slutten av testen.
    falsk_ki()
    monkeypatch.undo()
    assert isinstance(ki.hent_klient(), TestmodusKlient)


@pytest.mark.parametrize(
    "operasjon", ["gap_analyse", "brev", "cv_forbedring", "nokkelord_forklaring"]
)
def test_falsk_klient_har_de_samme_signaturene_som_kiklient(falsk_ki, operasjon):
    falsk_klient = type(falsk_ki())
    assert list(inspect.signature(getattr(falsk_klient, operasjon)).parameters) == list(
        inspect.signature(getattr(KIKlient, operasjon)).parameters
    )
