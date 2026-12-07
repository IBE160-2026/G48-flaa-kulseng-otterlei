"""AD-3, AD-17: ki.hent_klient() og fiksturen falsk_ki."""

import inspect

import pytest

import ki
from ki.modeller import Brev, Innstillinger
from ki.port import KIFeil, KIKlient, KITidsavbrudd


def test_uten_overstyring_finnes_ingen_klient_for_story_4_1():
    with pytest.raises(NotImplementedError, match="story 4.1"):
        ki.hent_klient()


def test_falsk_ki_gir_svaret_og_husker_kallet(falsk_ki):
    brev = Brev(avsnitt=["Hei."], punkter=[])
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
    with pytest.raises(NotImplementedError):
        ki.hent_klient()


@pytest.mark.parametrize(
    "operasjon", ["gap_analyse", "brev", "cv_forbedring", "nokkelord_forklaring"]
)
def test_falsk_klient_har_de_samme_signaturene_som_kiklient(falsk_ki, operasjon):
    falsk_klient = type(falsk_ki())
    assert list(inspect.signature(getattr(falsk_klient, operasjon)).parameters) == list(
        inspect.signature(getattr(KIKlient, operasjon)).parameters
    )
