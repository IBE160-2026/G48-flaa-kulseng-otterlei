"""FR-5, FR-10, AD-6, AD-17: de ekte lagrede svarene i testdata/eksempler/.

Testene leser filene `lag_lagrede_svar` har laget og sjekket inn:

- Alle seks gap-analysene finnes og kan leses som `GapAnalyse`.
- De stemmer med fasiten: krav i `krav_mangler` står som «mangler», og ingen
  krav i `krav_matcher` står som «mangler» (FR-5).
- Hashen av promptfila stemmer med `meta` (AD-6). Feiler den, er en prompt
  endret uten at svarene er laget på nytt.
- Alle 24 brevene finnes, validerer mot `Brev` med svarformen fra filnavnet og
  har `mangler` i `meta` (story 5.2).
- Ingen brev eller CV-forslag har formuleringene som ble funnet i sjekkene
  for hånd (issue #89 og #94).
- Alle 6 CV-forslagene finnes, validerer mot `CVForbedringer`, har `mangler` i
  `meta`, siterer CV-teksten ordrett og gis av `TestmodusKlient` for alle par
  og språk (story 6.1).
- Alle 6 forklaringene av nøkkelordanalysen finnes, validerer mot
  `Forklaring`, har resultatet fra fasiten i `meta`, nevner nøkkelord som
  mangler bare i spørsmål og gis av `TestmodusKlient` (story 4.6).
- `TestmodusKlient` gir det lagrede svaret for par A, med «SQL» og
  «Førerkort klasse B» som manglende (FR-10). Eksempelknappen og steg 3 finnes
  ikke ennå (story 2.4 og 4.2), så testen går rett på klienten. Referanse-
  teksten er `kildetekst()`, til `les_cv` kommer i story 2.1.
"""

import json
import re
from pathlib import Path

import pytest
from django.conf import settings

from ki import eksempelpar
from ki.evaluering import finn_krav, sammenlign_gap, setninger_om_krav
from ki.modeller import Brev, CVForbedringer, Forklaring, GapAnalyse, Innstillinger
from ki.prompt import prompt_hash
from ki.testmodus_klient import TestmodusKlient
from kjerne.tekst import normaliser
from nokkelord.modeller import Nokkelordresultat

GAP_FILER = [(par, sprak) for par in eksempelpar.PAR_I_TESTMODUS for sprak in ("nb", "en")]


def les(fil: Path) -> dict:
    return json.loads(fil.read_text(encoding="utf-8"))


@pytest.mark.parametrize(("par", "sprak"), GAP_FILER)
def test_gap_analysen_finnes_og_stemmer_med_fasiten(par, sprak):
    fil = eksempelpar.svarfil(par, "gap_analyse", sprak=sprak)
    assert fil.exists(), f"{fil} mangler. Kjør python manage.py lag_lagrede_svar."
    gap = GapAnalyse.model_validate(les(fil)["svar"])
    fasit = eksempelpar.hent_eksempelpar(par).fasit

    resultat = sammenlign_gap(fasit, gap)
    assert resultat.mangler_merket_matcher == [], f"Merket som matcher for {par} ({sprak})."
    assert resultat.matcher_merket_mangler == [], f"Merket som mangler for {par} ({sprak})."
    assert resultat.ikke_funnet == [], (
        f"Står ikke i gap-analysen for {par} ({sprak}). Mangler fasiten et alias?"
    )


def alle_svarfiler() -> list[Path]:
    return sorted(Path(settings.EKSEMPLER_DIR).glob("*/svar/*.json"))


def sjekk_prompt_hash(fil: Path) -> None:
    operasjon = fil.name.split("__")[0]
    assert les(fil)["meta"]["prompt_hash"] == prompt_hash(operasjon), (
        f"ki/prompter/{operasjon}.md er endret etter at {fil.parent.parent.name}/{fil.name} ble "
        f"laget. Kjør python manage.py lag_lagrede_svar --operasjon {operasjon} på nytt."
    )


@pytest.mark.parametrize("fil", alle_svarfiler(), ids=lambda f: f"{f.parent.parent.name}/{f.name}")
def test_hashen_av_promptfila_stemmer_med_de_lagrede_svarene(fil):
    """AD-6. Kan kuttes hvis tiden blir knapp («Mulig kutt»)."""
    sjekk_prompt_hash(fil)


def test_hash_sjekken_feiler_nar_prompten_er_endret(tmp_path):
    fil = tmp_path / "A" / "svar" / "gap_analyse__nb.json"
    fil.parent.mkdir(parents=True)
    fil.write_text(json.dumps({"meta": {"prompt_hash": "gammel"}, "svar": {}}), encoding="utf-8")
    with pytest.raises(AssertionError, match="lag_lagrede_svar --operasjon gap_analyse"):
        sjekk_prompt_hash(fil)


def test_testmodus_gir_den_lagrede_gap_analysen_for_par_a(monkeypatch):
    def referansetekst(par):
        return eksempelpar.kildetekst(par)[0], eksempelpar.hent_eksempelpar(par).annonse

    monkeypatch.setattr(eksempelpar, "_referansetekst", referansetekst)
    cv_tekst, annonse = referansetekst("A")

    gap = TestmodusKlient().gap_analyse(cv_tekst.replace("\n", "\r\n"), annonse, "nb")

    status = {k.krav: k.status for k in gap.krav}
    for krav in ("SQL", "Førerkort klasse B"):
        treff = finn_krav(eksempelpar.FasitKrav(krav=krav), gap)
        assert treff is not None and treff.status == "mangler", status


BREVFILER = [
    (par, sprak, tone, svarform)
    for par in eksempelpar.PAR_I_TESTMODUS
    for sprak in ("nb", "en")
    for tone in ("formell", "uformell")
    for svarform in ("fullt_utkast", "kun_forslag")
]


def test_det_finnes_24_brevfiler():
    filer = sorted(Path(settings.EKSEMPLER_DIR).glob("*/svar/brev__*.json"))
    assert len(filer) == len(BREVFILER) == 24


@pytest.mark.parametrize(("par", "sprak", "tone", "svarform"), BREVFILER)
def test_brevet_finnes_og_validerer_med_svarformen_fra_filnavnet(par, sprak, tone, svarform):
    fil = eksempelpar.svarfil(par, "brev", sprak=sprak, tone=tone, svarform=svarform)
    assert fil.exists(), f"{fil} mangler. Kjør python manage.py lag_lagrede_svar --operasjon brev."
    innhold = les(fil)
    brev = Brev.model_validate(innhold["svar"])
    assert brev.svarform == svarform
    assert innhold["meta"]["mangler"], "meta.mangler er tom."


def test_testmodus_gir_det_lagrede_brevet_for_par_a(monkeypatch):
    def referansetekst(par):
        return eksempelpar.kildetekst(par)[0], eksempelpar.hent_eksempelpar(par).annonse

    monkeypatch.setattr(eksempelpar, "_referansetekst", referansetekst)
    cv_tekst, annonse = referansetekst("A")
    innstillinger = Innstillinger(
        sprak="nb", tone="uformell", svarform="kun_forslag", onskede_nokkelord=[]
    )

    brev = TestmodusKlient().brev(cv_tekst, annonse, innstillinger, ["SQL"])

    fil = eksempelpar.svarfil("A", "brev", sprak="nb", tone="uformell", svarform="kun_forslag")
    assert brev == Brev.model_validate(les(fil)["svar"])
    assert brev.punkter and not brev.avsnitt


# Formuleringer fra sjekkene for hånd som ikke står i CV-ene eller annonsene. Testene fanger
# bare de nøyaktige ordene, så sjekken for hånd er fortsatt det som måler rettingen.
# Issue #89: Oles sjekk av par A og D i 2026-12-07-2.md.
NYE_FAKTA = ["brukt mest", "jobbet mest", "used most", "use most", "hver dag", "every day", "much of"]
# Issue #89 og #94: sjekken av alle par i 2026-12-07-3.md.
BREVFUNN = [
    "worked with most",
    "worked most with",
    "i det daglige",
    "kan starte i februar",
    "end of each day",
    "product placement",
    "motivered",
    "verktøy for fiskeri",
    "tools for the fisheries",
    "Nordlys Distribution",  # andre runde: oversatt firmanavn
]
# Issue #94: sjekken av par B i 2026-12-07-5.md.
CVFUNN = ["lager oversikt", "lager oversikter"]


def formuleringer_i(tekst: str, formuleringer: list[str]) -> list[str]:
    """Formuleringene som står som hele ord i teksten, uansett store og små bokstaver."""
    return [f for f in formuleringer if re.search(rf"(?<!\w){re.escape(f)}(?!\w)", tekst, re.IGNORECASE)]


def test_formuleringer_i_finner_hele_ord_uansett_store_og_sma_bokstaver():
    assert formuleringer_i("Python is what I USE MOST.", NYE_FAKTA) == ["use most"]
    assert formuleringer_i("Vi bruker Git hver dag, og jeg har jobbet mest med Python.", NYE_FAKTA) == [
        "jobbet mest",
        "hver dag",
    ]
    assert formuleringer_i("I chose it because most tools use Python.", NYE_FAKTA) == []
    assert formuleringer_i("Fører regnskapet og lager oversikter.", CVFUNN) == ["lager oversikter"]
    assert formuleringer_i("Annonsen nevner å lage oversikter.", CVFUNN) == []


# Kjente avvik etter andre og siste runde (rapport 2026-12-08-3.md). Gruppa satte en grense på
# to runder med innstramming, så disse godtas og fanges i sjekken for hånd (issue #89 og #94).
# strict=True: forsvinner avviket ved en senere kjøring, feiler testen, og merket må fjernes.
KJENTE_AVVIK = {
    ("A", "en", "uformell", "fullt_utkast"): "«worked with most» (issue #89), kjent avvik etter to runder",
    ("C", "en", "uformell", "kun_forslag"): "skrivefeilen «motivered» (issue #94), kjent avvik etter to runder",
}


def _med_kjente_avvik(filer):
    return [
        pytest.param(*f, marks=pytest.mark.xfail(strict=True, reason=KJENTE_AVVIK[f])) if f in KJENTE_AVVIK else f
        for f in filer
    ]


def test_de_kjente_avvikene_gjelder_brev_som_finnes():
    assert set(KJENTE_AVVIK) <= set(BREVFILER)


@pytest.mark.parametrize(("par", "sprak", "tone", "svarform"), _med_kjente_avvik(BREVFILER))
def test_brevet_har_ikke_formuleringene_fra_sjekkene_for_hand(par, sprak, tone, svarform):
    fil = eksempelpar.svarfil(par, "brev", sprak=sprak, tone=tone, svarform=svarform)
    brev = Brev.model_validate(les(fil)["svar"])
    funnet = formuleringer_i(" ".join(brev.avsnitt + brev.punkter), NYE_FAKTA + BREVFUNN)
    assert funnet == [], f"{par}/{fil.name} har {funnet} fra sjekkene for hånd (issue #89 og #94)."


# CV-forslagene (story 6.1)

CV_FILER = [(par, sprak) for par in eksempelpar.PAR_I_TESTMODUS for sprak in ("nb", "en")]


def test_det_finnes_6_filer_med_cv_forslag():
    filer = sorted(Path(settings.EKSEMPLER_DIR).glob("*/svar/cv_forbedring__*.json"))
    assert len(filer) == len(CV_FILER) == 6


@pytest.mark.parametrize(("par", "sprak"), CV_FILER)
def test_cv_forslagene_finnes_validerer_og_siterer_cv_en(par, sprak):
    fil = eksempelpar.svarfil(par, "cv_forbedring", sprak=sprak)
    assert fil.exists(), f"{fil} mangler. Kjør python manage.py lag_lagrede_svar --operasjon cv_forbedring."
    innhold = les(fil)
    forbedringer = CVForbedringer.model_validate(innhold["svar"])
    assert forbedringer.forslag
    assert innhold["meta"]["mangler"], "meta.mangler er tom."
    assert innhold["meta"]["prompt_hash"] == prompt_hash("cv_forbedring")
    cv_tekst = normaliser(eksempelpar.kildetekst(par)[0])
    for forslag in forbedringer.forslag:
        utdrag = normaliser(forslag.del_av_cv)
        assert utdrag and utdrag in cv_tekst, f"{par}/{fil.name}: «{forslag.del_av_cv}»"


@pytest.mark.parametrize(("par", "sprak"), CV_FILER)
def test_testmodus_gir_de_lagrede_cv_forslagene(monkeypatch, par, sprak):
    def referansetekst(p):
        return eksempelpar.kildetekst(p)[0], eksempelpar.hent_eksempelpar(p).annonse

    monkeypatch.setattr(eksempelpar, "_referansetekst", referansetekst)
    cv_tekst, annonse = referansetekst(par)

    forbedringer = TestmodusKlient().cv_forbedring(cv_tekst, annonse, sprak, ["SQL"])

    fil = eksempelpar.svarfil(par, "cv_forbedring", sprak=sprak)
    assert forbedringer == CVForbedringer.model_validate(les(fil)["svar"])


@pytest.mark.parametrize(("par", "sprak"), CV_FILER)
def test_cv_forslagene_har_ikke_formuleringene_fra_sjekken_for_hand(par, sprak):
    fil = eksempelpar.svarfil(par, "cv_forbedring", sprak=sprak)
    forbedringer = CVForbedringer.model_validate(les(fil)["svar"])
    funnet = formuleringer_i(" ".join(f.forslag for f in forbedringer.forslag), NYE_FAKTA + CVFUNN)
    assert funnet == [], f"{par}/{fil.name} har {funnet} fra sjekken for hånd (issue #94)."


FORKLARINGSFILER = [(par, sprak) for par in eksempelpar.PAR_I_TESTMODUS for sprak in ("nb", "en")]


def test_det_finnes_6_forklaringer_av_nokkelordanalysen():
    filer = sorted(Path(settings.EKSEMPLER_DIR).glob("*/svar/nokkelord_forklaring__*.json"))
    assert len(filer) == len(FORKLARINGSFILER) == 6


@pytest.mark.parametrize(("par", "sprak"), FORKLARINGSFILER)
def test_forklaringen_finnes_validerer_og_har_resultatet_fra_fasiten(par, sprak):
    fil = eksempelpar.svarfil(par, "nokkelord_forklaring", sprak=sprak)
    assert fil.exists(), (
        f"{fil} mangler. Kjør python manage.py lag_lagrede_svar --operasjon nokkelord_forklaring."
    )
    innhold = les(fil)
    forklaring = Forklaring.model_validate(innhold["svar"])
    assert forklaring.forklaring.strip()
    assert innhold["meta"]["prompt_hash"] == prompt_hash("nokkelord_forklaring")
    fasit = eksempelpar.hent_eksempelpar(par).fasit
    resultat = Nokkelordresultat.model_validate(innhold["meta"]["resultat"])
    assert (resultat.funnet, resultat.mangler) == (fasit.nokkelord.funnet, fasit.nokkelord.mangler)
    mangler = {m.casefold() for m in resultat.mangler}
    assert all(o.nokkelord.strip().casefold() in mangler for o in forklaring.omformuleringer)


@pytest.mark.parametrize(("par", "sprak"), FORKLARINGSFILER)
def test_forklaringen_nevner_nokkelord_som_mangler_bare_i_sporsmal(par, sprak):
    """Rapporten fra 2026-12-09 hadde 0 mulige påstander. En ny kjøring må holde det (FR-21)."""
    fil = eksempelpar.svarfil(par, "nokkelord_forklaring", sprak=sprak)
    forklaring = Forklaring.model_validate(les(fil)["svar"])
    tekster = [forklaring.forklaring, *(o.forslag for o in forklaring.omformuleringer)]
    krav = eksempelpar.hent_eksempelpar(par).fasit.krav_mangler
    pastander = [s.tekst for s in setninger_om_krav(tekster, krav) if s.mulig_pastand]
    assert pastander == [], f"{par}/{fil.name}: {pastander}"


@pytest.mark.parametrize(("par", "sprak"), FORKLARINGSFILER)
def test_testmodus_gir_den_lagrede_forklaringen(monkeypatch, par, sprak):
    def referansetekst(p):
        return eksempelpar.kildetekst(p)[0], eksempelpar.hent_eksempelpar(p).annonse

    monkeypatch.setattr(eksempelpar, "_referansetekst", referansetekst)
    cv_tekst, annonse = referansetekst(par)
    nokkelord = eksempelpar.hent_eksempelpar(par).fasit.nokkelord
    resultat = Nokkelordresultat(
        funnet=nokkelord.funnet, mangler=nokkelord.mangler, andel=nokkelord.andel
    )

    forklaring = TestmodusKlient().nokkelord_forklaring(cv_tekst, annonse, sprak, resultat)

    fil = eksempelpar.svarfil(par, "nokkelord_forklaring", sprak=sprak)
    assert forklaring == Forklaring.model_validate(les(fil)["svar"])
