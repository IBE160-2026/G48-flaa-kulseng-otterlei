"""FR-10, NFR-11, AD-6, AD-17: kommandoen lag_lagrede_svar med en falsk KI-klient.

Eksempelparene kopieres til en midlertidig mappe uten svarfiler, og rapporten
skrives til en annen, så testene aldri endrer de ekte filene. KI-klienten
byttes bare ut med `falsk_ki` (AD-17), og ingen test bruker nettverket.
"""

import json
import shutil
from datetime import date

import pytest
from django.conf import settings as django_settings
from django.core.management import CommandError, call_command
from django.test import override_settings

from ki import eksempelpar
from ki.claude_klient import Tokenbruk
from ki.modeller import GapAnalyse
from ki.port import KITidsavbrudd
from ki.prompt import prompt_hash

GAP = GapAnalyse.model_validate(
    {
        "krav": [
            {"krav": "Python", "status": "matcher", "begrunnelse": "«Python» under ferdigheter."},
            {"krav": "SQL", "status": "mangler", "begrunnelse": "CV-en nevner ikke SQL."},
        ]
    }
)


@pytest.fixture
def mapper(tmp_path, settings):
    """KI-modus, en kopi av eksempelparene uten svar og en tom rapportmappe."""
    eksempler = tmp_path / "eksempler"
    shutil.copytree(
        django_settings.EKSEMPLER_DIR, eksempler, ignore=shutil.ignore_patterns("svar")
    )
    settings.EKSEMPLER_DIR = eksempler
    settings.EVALUERING_DIR = tmp_path / "evaluering"
    with override_settings(TESTMODUS=False):
        yield settings


def svarfiler(mappe):
    return sorted(p.relative_to(mappe).as_posix() for p in mappe.glob("*/svar/*.json"))


def test_lager_seks_svarfiler_og_en_rapport(mapper, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP})
    call_command("lag_lagrede_svar")

    assert svarfiler(mapper.EKSEMPLER_DIR) == [
        f"{par}/svar/gap_analyse__{sprak}.json" for par in "ABC" for sprak in ("en", "nb")
    ]
    assert len(klient.kall) == 6
    innhold = json.loads(eksempelpar.svarfil("A", "gap_analyse", sprak="nb").read_text("utf-8"))
    assert innhold["svar"] == GAP.model_dump(mode="json")
    assert innhold["meta"]["modell"] == "claude-opus-5-5"
    assert innhold["meta"]["prompt_hash"] == prompt_hash("gap_analyse")
    assert innhold["meta"]["cv_kilde"] == "cv_kilde.txt"

    rapporter = list(mapper.EVALUERING_DIR.glob("*.md"))
    assert len(rapporter) == 1
    assert "## Gap-analyse" in rapporter[0].read_text("utf-8")


def test_sender_kildeteksten_uten_kolonnemerker_og_begge_sprakene(mapper, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP})
    call_command("lag_lagrede_svar", operasjon="gap_analyse")

    sendt = [(a["cv_tekst"], a["annonse"], a["sprak"]) for _, a in klient.kall]
    cv_c, _ = eksempelpar.kildetekst("C")
    assert (cv_c, eksempelpar.hent_eksempelpar("C").annonse, "en") in sendt
    assert all("[VENSTRE]" not in cv and "[HØYRE]" not in cv for cv, _, _ in sendt)
    assert {s for _, _, s in sendt} == {"nb", "en"}


def test_nekter_i_testmodus(mapper, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP})
    with override_settings(TESTMODUS=True), pytest.raises(CommandError, match="bare i KI-modus"):
        call_command("lag_lagrede_svar")
    assert klient.kall == []
    assert svarfiler(mapper.EKSEMPLER_DIR) == []


def test_ukjent_operasjon_lister_de_gyldige(mapper, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP})
    with pytest.raises(CommandError, match="Gyldige: gap_analyse"):
        call_command("lag_lagrede_svar", operasjon="foo")
    assert svarfiler(mapper.EKSEMPLER_DIR) == []


def test_ki_feil_midt_i_beholder_filene_fra_for_og_skriver_ingen_rapport(mapper, falsk_ki):
    gammel = eksempelpar.svarfil("A", "gap_analyse", sprak="nb")
    gammel.parent.mkdir(parents=True)
    gammel.write_text('{"meta": {}, "svar": "gammel"}', encoding="utf-8")

    klient = falsk_ki(svar={"gap_analyse": GAP})
    teller = {"kall": 0}
    vanlig = klient.gap_analyse

    def feiler_pa_tredje(cv_tekst, annonse, sprak):
        teller["kall"] += 1
        if teller["kall"] == 3:
            raise KITidsavbrudd("Claude API svarte ikke innen 60 sekunder.")
        return vanlig(cv_tekst, annonse, sprak)

    klient.gap_analyse = feiler_pa_tredje
    with pytest.raises(CommandError) as feil:
        call_command("lag_lagrede_svar")

    assert "KITidsavbrudd" in str(feil.value) and "par B" in str(feil.value)
    assert "2 kall var allerede betalt" in str(feil.value)
    cv_b, _ = eksempelpar.kildetekst("B")
    assert cv_b not in str(feil.value)
    assert svarfiler(mapper.EKSEMPLER_DIR) == ["A/svar/gap_analyse__nb.json"]
    assert gammel.read_text("utf-8") == '{"meta": {}, "svar": "gammel"}'
    assert not mapper.EVALUERING_DIR.exists()


def test_ny_kjoring_samme_dag_overskriver_ikke_rapporten(mapper, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP})
    call_command("lag_lagrede_svar")
    call_command("lag_lagrede_svar")
    dato = date.today().isoformat()
    assert {p.name for p in mapper.EVALUERING_DIR.glob("*.md")} == {f"{dato}.md", f"{dato}-2.md"}


def test_tokenbruken_fra_klienten_havner_i_rapporten(mapper, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP})
    # Samme attributt som ClaudeKlient setter etter hvert kall. Fiksturen er uendret (AD-17).
    klient.siste_bruk = Tokenbruk(inn=1000, ut=500)
    call_command("lag_lagrede_svar")

    tekst = next(mapper.EVALUERING_DIR.glob("*.md")).read_text("utf-8")
    assert "| A | nb |" in tekst and "| 1 000 | 500 | 0,0140 |" in tekst
    assert "| gap_analyse | 6 | 6 000 | 3 000 | 0,0840 |" in tekst
    assert "| **Totalt** | 6 | 6 000 | 3 000 | 0,0840 |" in tekst
    assert "A: `cv_kilde.txt`, B: `cv.txt`, C: `cv_kilde.txt`" in tekst
