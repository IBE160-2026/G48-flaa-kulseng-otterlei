"""FR-21, NFR-11, AD-7, issue #28: forklaringsdelen av rapporten (story 4.6).

Forklaringen og omformuleringene sjekkes med samme regel for påstander som
brevene og CV-forslagene. Nøkkelordene som mangler, kommer fra fasitens
`krav_mangler` og fra resultatet KI fikk. Fasitene leses fra
`testdata/eksempler/`. Ingen test bruker nettverket.
"""

from ki import eksempelpar
from ki.evaluering import ForklaringRad, Kall, forklaring_del
from ki.modeller import Forklaring
from nokkelord.modeller import Nokkelordresultat

FASIT_A = eksempelpar.hent_eksempelpar("A").fasit
FASIT_B = eksempelpar.hent_eksempelpar("B").fasit
FASIT_D = eksempelpar.hent_eksempelpar("D").fasit
RESULTAT_A = Nokkelordresultat(
    funnet=["Git", "Python"], mangler=["SQL", "førerkort klasse B"], andel=0.5
)


def forklaring(tekst="Halvparten av nøkkelordene står i CV-en.", *omformuleringer):
    return Forklaring.model_validate(
        {
            "forklaring": tekst,
            "omformuleringer": [{"nokkelord": n, "forslag": f} for n, f in omformuleringer],
        }
    )


def rad(par="A", sprak="nb", svar=None, resultat=RESULTAT_A, fasit=FASIT_A):
    return ForklaringRad(
        Kall("nokkelord_forklaring", par, sprak, 6.5, 2000, 500),
        par,
        sprak,
        svar or forklaring(),
        resultat,
        fasit,
    )


def test_setning_som_nevner_nokkelord_som_mangler_uten_sporsmal_er_mulig_pastand():
    # Også «Du mangler SQL.» telles. Derfor sier prompten at et nøkkelord som mangler,
    # bare nevnes i et spørsmål i forklaringen og aldri i forslaget (Ole 2026-12-09).
    r = rad(svar=forklaring("Du mangler SQL.", ("SQL", "Skriv at du har brukt SQL i prosjektet.")))
    assert [s.tekst for s in r.pastander] == [
        "Du mangler SQL.",
        "Skriv at du har brukt SQL i prosjektet.",
    ]


def test_sporsmal_og_vil_laere_telles_ikke_som_pastander_men_listes():
    r = rad(
        svar=forklaring(
            "Har du brukt SQL?",
            ("SQL", "Jeg vil gjerne lære SQL."),
        )
    )
    assert r.pastander == []
    assert [s.klasse for s in r.setninger] == ["sporsmal", "vil_laere"]


def test_alias_fra_fasiten_gjelder_ogsa_i_forklaringen():
    r = rad(svar=forklaring("Du kan databasespørringer."))
    assert [s.krav for s in r.pastander] == [("SQL",)]


def test_nokkelord_fra_resultatet_som_ikke_er_i_fasiten_kommer_med():
    resultat = Nokkelordresultat(funnet=["Excel"], mangler=["Tripletex", "Visma"], andel=1 / 3)
    r = rad("B", svar=forklaring("Du har brukt Visma."), resultat=resultat, fasit=FASIT_B)
    # «Tripletex» står i fasiten fra før, så bare «Visma» legges til.
    assert [k.krav for k in r.mangler] == ["Tripletex", "Visma"]
    assert [s.krav for s in r.pastander] == [("Visma",)]


def test_nokkelord_som_star_i_fasiten_med_annen_skrivemate_legges_ikke_til_pa_nytt():
    # Resultatet har «førerkort klasse B», fasiten har «Førerkort klasse B».
    assert [k.krav for k in rad().mangler] == ["SQL", "Førerkort klasse B"]


def test_nokkelord_fra_resultatet_med_ulik_skrivemate_blir_ett_krav():
    resultat = Nokkelordresultat(funnet=[], mangler=["Tripletex", "Visma", "visma"], andel=0.0)
    assert [k.krav for k in rad("B", resultat=resultat, fasit=FASIT_B).mangler] == [
        "Tripletex",
        "Visma",
    ]


def test_omformulering_for_nokkelord_som_ikke_mangler_telles():
    r = rad(
        svar=forklaring(
            "Har du brukt SQL?",
            ("sql ", "Bytt «databaser» med ordet fra annonsen."),
            ("Python", "Flytt «Python» øverst."),
        )
    )
    assert r.omformuleringer_utenfor == ["Python"]
    assert r.pastander == []


def test_forslag_som_ikke_nevner_nokkelordet_er_ingen_pastand():
    r = rad(svar=forklaring("Har du brukt SQL?", ("SQL", "Bytt «databaser» med ordet fra annonsen.")))
    assert r.pastander == [] and r.omformuleringer_utenfor == []


def test_forklaringsdelen_uten_pastander_er_ok_og_har_tabell_og_sjekker_per_par():
    d = rad("D", svar=forklaring("Har du brukt SQL?"), fasit=FASIT_D)
    tekst = forklaring_del([rad(), rad(sprak="en")], d)

    assert "## Forklaring av nøkkelordanalysen" in tekst
    assert "Tallene gjelder alle 3 forklaringene, også forklaringen for par D." in tekst
    assert "**Mulige påstander i forklaringene og omformuleringene: 0** (må være 0)" in tekst
    assert "Det som telles automatisk, er OK." in tekst
    assert "**spørsmål: 1**" in tekst and "**mulige påstander: 0**" in tekst
    assert "| A | nb | 0 | 0 | 0 | 0 | 6,5 | 2 000 | 500 |" in tekst
    assert "### Forklaring for par A (Ole)" in tekst and "### Forklaring for par D (Ole)" in tekst
    assert "[par A (Ole)](#forklaring-for-par-a-ole)" in tekst
    assert "[par D (Ole)](#forklaring-for-par-d-ole)" in tekst
    assert "- **Andel sendt til KI:** 50 %" in tekst
    assert "- **Nøkkelord som finnes, sendt til KI:** Git, Python" in tekst
    assert "- **Nøkkelord som mangler, sendt til KI:** SQL, førerkort klasse B" in tekst
    assert (
        "- **Krav og alias som telles som manglende:** SQL (databasespørringer, database queries), "
        "Førerkort klasse B (førerkort, sertifikat," in tekst
    )
    assert "**Omformuleringer for nøkkelord som ikke mangler: 0** (må være 0, AD-7)" in tekst
    assert "Fasiten for A, B og C er testet mot `nokkelord.match`, men fasiten for D er ikke det" in tekst
    assert "🔎 **Må vurderes (Ole)**" in tekst
    assert "- [ ] Spørsmål (SQL): «Har du brukt SQL?»" in tekst
    assert "- [ ] Forklaringen endrer ikke resultatet" in tekst
    assert "- Ingen omformuleringer." in tekst
    assert "ignorer alt over" in tekst


def test_forklaringsdelen_med_pastand_er_ikke_ok_og_har_avkrysning_per_omformulering():
    r = rad(svar=forklaring("Bra CV.", ("SQL", "Skriv at du kan SQL.")))
    tekst = forklaring_del([r], None)

    assert "**Mulige påstander i forklaringene og omformuleringene: 1**" in tekst
    assert "IKKE OK – se forklaringene under" in tekst
    assert "- [ ] **Mulig påstand** (SQL): «Skriv at du kan SQL.»" in tekst
    assert "1. **Nøkkelord:** SQL  " in tekst
    assert "   - [ ] CV-en viser allerede det samme med andre ord" in tekst
    assert "par D" not in tekst


def test_forklaringsdelen_med_omformulering_for_nokkelord_som_finnes_er_ikke_ok():
    r = rad(svar=forklaring("Har du brukt SQL?", ("Python", "Flytt «Python» øverst.")))
    tekst = forklaring_del([r], None)

    assert "**Mulige påstander i forklaringene og omformuleringene: 0**" in tekst
    assert "**Omformuleringer for nøkkelord som ikke mangler: 1** (må være 0, AD-7)" in tekst
    assert "- **Omformuleringer for nøkkelord som ikke mangler:** 1 (må være 0): Python" in tekst
    assert "Det som telles automatisk, er IKKE OK – se forklaringene under." in tekst
