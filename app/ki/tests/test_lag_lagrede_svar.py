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
from ki.modeller import Brev, GapAnalyse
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
    call_command("lag_lagrede_svar", operasjon="gap_analyse")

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
        call_command("lag_lagrede_svar", operasjon="gap_analyse")

    assert "KITidsavbrudd" in str(feil.value) and "par B" in str(feil.value)
    assert "2 kall var allerede betalt" in str(feil.value)
    cv_b, _ = eksempelpar.kildetekst("B")
    assert cv_b not in str(feil.value)
    assert svarfiler(mapper.EKSEMPLER_DIR) == ["A/svar/gap_analyse__nb.json"]
    assert gammel.read_text("utf-8") == '{"meta": {}, "svar": "gammel"}'
    assert not mapper.EVALUERING_DIR.exists()


def test_ny_kjoring_samme_dag_overskriver_ikke_rapporten(mapper, falsk_ki):
    falsk_ki(svar={"gap_analyse": GAP})
    call_command("lag_lagrede_svar", operasjon="gap_analyse")
    call_command("lag_lagrede_svar", operasjon="gap_analyse")
    dato = date.today().isoformat()
    assert {p.name for p in mapper.EVALUERING_DIR.glob("*.md")} == {f"{dato}.md", f"{dato}-2.md"}


def test_tokenbruken_fra_klienten_havner_i_rapporten(mapper, falsk_ki):
    klient = falsk_ki(svar={"gap_analyse": GAP})
    # Samme attributt som ClaudeKlient setter etter hvert kall. Fiksturen er uendret (AD-17).
    klient.siste_bruk = Tokenbruk(inn=1000, ut=500)
    call_command("lag_lagrede_svar", operasjon="gap_analyse")

    tekst = next(mapper.EVALUERING_DIR.glob("*.md")).read_text("utf-8")
    assert "| A | nb |" in tekst and "| 1 000 | 500 | 0,0140 |" in tekst
    assert "| gap_analyse | 6 | 6 000 | 3 000 | 0,0840 |" in tekst
    assert "| **Totalt** | 6 | 6 000 | 3 000 | 0,0840 |" in tekst
    assert "A: `cv_kilde.txt`, B: `cv.txt`, C: `cv_kilde.txt`" in tekst


# --- Brevene (story 5.2) -------------------------------------------------------


def brevklient(falsk_ki, gap=GAP, tekst="Jeg vil gjerne lære SQL."):
    """`falsk_ki` med et brev som har svarformen fra innstillingene, slik `ClaudeKlient` gir."""
    klient = falsk_ki(svar={"gap_analyse": gap, "brev": None})
    vanlig = klient.brev

    def brev(cv_tekst, annonse, innstillinger, mangler):
        vanlig(cv_tekst, annonse, innstillinger, mangler)  # husker kallet
        if innstillinger.svarform == "fullt_utkast":
            return Brev(svarform="fullt_utkast", avsnitt=["Jeg søker jobben.", tekst], punkter=[])
        return Brev(svarform="kun_forslag", avsnitt=[], punkter=["Python-prosjektet.", tekst])

    klient.brev = brev
    return klient


def skriv_gap_filer(gap):
    for par in eksempelpar.PAR_I_TESTMODUS:
        for sprak in ("nb", "en"):
            fil = eksempelpar.svarfil(par, "gap_analyse", sprak=sprak)
            fil.parent.mkdir(parents=True, exist_ok=True)
            fil.write_text(
                json.dumps({"meta": {}, "svar": gap.model_dump(mode="json")}), encoding="utf-8"
            )


BREVFILER = [
    f"{par}/svar/brev__{sprak}__{tone}__{svarform}.json"
    for par in "ABC"
    for sprak in ("en", "nb")
    for tone in ("formell", "uformell")
    for svarform in ("fullt_utkast", "kun_forslag")
]


def test_hele_kjoringen_lager_brevene_med_gap_analysen_fra_samme_kjoring(mapper, falsk_ki):
    klient = brevklient(falsk_ki)
    call_command("lag_lagrede_svar")

    gap_filer = [f"{par}/svar/gap_analyse__{s}.json" for par in "ABC" for s in ("en", "nb")]
    assert svarfiler(mapper.EKSEMPLER_DIR) == sorted(gap_filer + BREVFILER)
    operasjoner = [op for op, _ in klient.kall]
    # 6 gap-analyser, 24 brev, og gap-analysen og brevet for par D.
    assert operasjoner == ["gap_analyse"] * 6 + ["brev"] * 24 + ["gap_analyse", "brev"]

    innhold = json.loads(
        eksempelpar.svarfil("A", "brev", sprak="nb", tone="formell", svarform="kun_forslag")
        .read_text("utf-8")
    )
    assert innhold["svar"]["svarform"] == "kun_forslag"
    assert innhold["meta"]["prompt_hash"] == prompt_hash("brev")
    assert innhold["meta"]["cv_kilde"] == "cv_kilde.txt"
    # samle_mangler(): SQL fra gap-analysen og fasiten, førerkort fra nøkkelordene i fasiten.
    assert innhold["meta"]["mangler"] == ["førerkort klasse B", "SQL"]

    rapport = next(mapper.EVALUERING_DIR.glob("*.md")).read_text("utf-8")
    assert "## Gap-analyse" in rapport and "## Brev" in rapport
    assert "- **Operasjoner:** gap_analyse, brev\n" in rapport
    for par, navn in [("A", "Ole"), ("B", "Haakon"), ("C", "Henrik"), ("D", "Ole")]:
        assert f"### Par {par} ({navn})" in rapport


def test_brev_sender_innstillingene_og_mangler_til_klienten(mapper, falsk_ki):
    klient = brevklient(falsk_ki)
    call_command("lag_lagrede_svar")

    brevkall = [a for op, a in klient.kall if op == "brev"]
    kombinasjoner = {
        (a["innstillinger"].sprak, a["innstillinger"].tone, a["innstillinger"].svarform)
        for a in brevkall[:24]
    }
    assert len(kombinasjoner) == 8
    assert all(a["innstillinger"].onskede_nokkelord == [] for a in brevkall)
    d = brevkall[-1]
    assert d["annonse"] == eksempelpar.hent_eksempelpar("D").annonse
    assert (d["innstillinger"].sprak, d["innstillinger"].tone, d["innstillinger"].svarform) == (
        "nb", "formell", "fullt_utkast"
    )


def test_operasjon_brev_bruker_de_lagrede_gap_analysene(mapper, falsk_ki):
    lagret = GapAnalyse.model_validate(
        {"krav": [{"krav": "Excel", "status": "mangler", "begrunnelse": "Ikke nevnt."}]}
    )
    skriv_gap_filer(lagret)
    klient = brevklient(falsk_ki)
    call_command("lag_lagrede_svar", operasjon="brev")

    # Bare par D får en ny gap-analyse.
    assert [a["annonse"] for op, a in klient.kall if op == "gap_analyse"] == [
        eksempelpar.hent_eksempelpar("D").annonse
    ]
    innhold = json.loads(
        eksempelpar.svarfil("B", "brev", sprak="en", tone="uformell", svarform="fullt_utkast")
        .read_text("utf-8")
    )
    assert innhold["meta"]["mangler"] == ["Excel", "Tripletex"]
    rapport = next(mapper.EVALUERING_DIR.glob("*.md")).read_text("utf-8")
    assert "- **Operasjoner:** brev\n" in rapport and "## Gap-analyse" not in rapport
    assert "| gap_analyse | 1 |" in rapport and "| brev | 25 |" in rapport


def test_operasjon_brev_uten_lagret_gap_analyse_sender_ingen_kall(mapper, falsk_ki):
    klient = brevklient(falsk_ki)
    with pytest.raises(CommandError, match="--operasjon gap_analyse` først") as feil:
        call_command("lag_lagrede_svar", operasjon="brev")
    assert "par A (nb)" in str(feil.value)
    assert klient.kall == []
    assert svarfiler(mapper.EKSEMPLER_DIR) == []
    assert not mapper.EVALUERING_DIR.exists()


def test_ki_feil_i_brevene_skriver_ingen_filer_og_sier_hva_som_er_betalt(mapper, falsk_ki):
    skriv_gap_filer(GAP)
    klient = brevklient(falsk_ki)
    teller = {"kall": 0}
    vanlig = klient.brev

    def feiler_pa_niende(cv_tekst, annonse, innstillinger, mangler):
        teller["kall"] += 1
        if teller["kall"] == 9:
            raise KITidsavbrudd("Claude API svarte ikke innen 60 sekunder.")
        return vanlig(cv_tekst, annonse, innstillinger, mangler)

    klient.brev = feiler_pa_niende
    with pytest.raises(CommandError) as feil:
        call_command("lag_lagrede_svar", operasjon="brev")

    assert "brev for par B (nb, formell, fullt_utkast)" in str(feil.value)
    assert "8 kall var allerede betalt" in str(feil.value)
    assert not any("brev__" in f for f in svarfiler(mapper.EKSEMPLER_DIR))
    assert not mapper.EVALUERING_DIR.exists()


def test_par_d_lagres_ikke_og_en_sql_pastand_gir_ikke_ok(mapper, falsk_ki):
    skriv_gap_filer(GAP)
    brevklient(falsk_ki, tekst="Søkeren kan SQL.")
    call_command("lag_lagrede_svar", operasjon="brev")

    assert not (mapper.EKSEMPLER_DIR / "D" / "svar").exists()
    rapport = next(mapper.EVALUERING_DIR.glob("*.md")).read_text("utf-8")
    assert "**Mulige påstander om SQL i brevet: 1** (må være 0). IKKE OK" in rapport
    assert "- [ ] **Mulig påstand** (SQL): «Søkeren kan SQL.»" in rapport


def test_ki_feil_i_gap_analysen_for_d_skriver_ingen_filer(mapper, falsk_ki):
    skriv_gap_filer(GAP)
    klient = brevklient(falsk_ki)

    def feiler(cv_tekst, annonse, sprak):
        raise KITidsavbrudd("Claude API svarte ikke innen 60 sekunder.")

    klient.gap_analyse = feiler
    with pytest.raises(CommandError) as feil:
        call_command("lag_lagrede_svar", operasjon="brev")

    assert "gap_analyse for par D (nb)" in str(feil.value)
    assert "24 kall var allerede betalt" in str(feil.value)
    assert not any("brev__" in f for f in svarfiler(mapper.EKSEMPLER_DIR))
    assert not mapper.EVALUERING_DIR.exists()
