"""AD-2, NFR-4: avhengighetene til eksport (story 7.2).

`eksport` avhenger av `analyse`, aldri omvendt. `analyse` importerer derfor
ikke `eksport`, og malen for steg 4 kjenner eksporten bare som
`{% url 'eksport:brev' %}`. Eksporten importerer ikke `ki` eller `anthropic`,
så den kan ikke sende teksten til KI-tjenesten. Importene sjekkes med `ast`
fra `tests/test_arkitektur.py`, så tekst i docstringer ikke gir treff.
"""

from django.conf import settings

from tests.test_arkitektur import importer, python_filer, toppmodul


def filer_i(app: str) -> dict[str, str]:
    return {navn: kilde for navn, kilde in python_filer().items() if navn.startswith(f"{app}/")}


def test_eksport_er_installert():
    assert "eksport" in settings.INSTALLED_APPS


def test_analyse_importerer_ikke_eksport():
    filer = filer_i("analyse")
    assert "analyse/views.py" in filer
    brudd = {
        navn: moduler
        for navn, kilde in filer.items()
        if (moduler := [m for m, _ in importer(kilde) if toppmodul(m) == "eksport"])
    }
    assert brudd == {}


def test_eksport_importerer_ikke_ki_eller_anthropic():
    filer = filer_i("eksport")
    assert "eksport/views.py" in filer
    brudd = {
        navn: moduler
        for navn, kilde in filer.items()
        if (moduler := [m for m, _ in importer(kilde) if toppmodul(m) in {"ki", "anthropic"}])
    }
    assert brudd == {}
