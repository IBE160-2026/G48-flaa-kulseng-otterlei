"""FR-12, NFR-3, NFR-4, AD-2, AD-5, AD-11, AD-15, AD-20: registrering, personvernsiden og Min konto.

Hele matrisen i spec-en for story 1.1: skjemaet, vellykket registrering,
normalisering av e-posten (#60), dobbel e-post (også fra samtidige
forespørsler), kort passord, manglende avkrysning, ugyldig e-post,
personvernsiden, innlogget bruker på /registrer/, Min konto og at passordet
bare lagres som PBKDF2-hash.
"""

import re

import pytest
from django.conf import settings
from django.shortcuts import resolve_url
from django.urls import reverse

from kjerne import grenser, meldinger
from kontoer.models import Bruker
from kontoer.skjemaer import RegistreringSkjema

pytestmark = pytest.mark.django_db

PASSORD = "hemmelig1"


@pytest.fixture
def url():
    return reverse("kontoer:registrer")


def send(client, url, email="emma@eksempel.no", passord=PASSORD, personvern=True):
    data = {"email": email, "passord": passord}
    if personvern:
        data["personvern"] = "on"
    return client.post(url, data)


def input_tag(html: str, navn: str) -> str:
    return re.search(rf'<input[^>]*name="{navn}"[^>]*>', html).group(0)


def feltfeil(html: str, felt: str) -> str:
    """Teksten i feilblokken ved feltet (id_<felt>_error)."""
    blokk = re.search(rf'<div id="id_{felt}_error">(.*?)</div>', html, flags=re.S)
    return blokk.group(1) if blokk else ""


def oppsummering(html: str) -> str:
    blokk = re.search(r'<div class="feiloppsummering".*?</div>', html, flags=re.S)
    return blokk.group(0) if blokk else ""


def anta_feil(respons, felt: str, melding: str) -> None:
    """Feilkontrakten: status 200, feilen ved feltet og i oppsummeringen,
    aria-invalid og aria-describedby på feltet, og «Feil: » i tittelen."""
    html = respons.content.decode()
    assert respons.status_code == 200
    assert melding in feltfeil(html, felt)
    assert melding in oppsummering(html)
    assert f'href="#id_{felt}"' in oppsummering(html)
    tag = input_tag(html, felt)
    assert 'aria-invalid="true"' in tag
    assert re.search(rf'aria-describedby="[^"]*\bid_{felt}_error\b', tag)
    assert re.search(r"<title>Feil: ", html)


# Skjemaet


def test_skjemaet_har_feltene_og_knappen(client, url):
    respons = client.get(url)
    html = respons.content.decode()
    assert respons.status_code == 200

    email = input_tag(html, "email")
    assert 'type="email"' in email
    assert 'autocomplete="email"' in email
    assert '<label for="id_email">E-post</label>' in html

    passord = input_tag(html, "passord")
    assert 'type="password"' in passord
    assert 'autocomplete="new-password"' in passord
    assert '<label for="id_passord">Passord</label>' in html
    assert 'aria-describedby="id_passord_helptext"' in passord

    personvern = input_tag(html, "personvern")
    assert 'type="checkbox"' in personvern
    assert re.search(r'aria-describedby="[^"]*\bid_personvern_helptext\b', personvern)
    assert (
        '<label for="id_personvern">Jeg har lest hvordan appen behandler CV-en min</label>' in html
    )
    assert f'href="{reverse("kontoer:personvern")}"' in html
    assert reverse("kontoer:personvern") == "/personvern/"

    assert re.search(r'<button type="submit" class="knapp knapp--hoved">Registrer</button>', html)
    assert "<title>Registrer deg – Søknadshjelpen</title>" in html
    # Lenken til Logg inn (story 1.2), der bare «Logg inn» er lenke (issue
    # #106), og ikke to passordfelt.
    assert (
        f'<p>Har du allerede en konto? <a href="{reverse("kontoer:logg_inn")}">Logg inn</a></p>'
        in html
    )
    assert html.count('type="password"') == 1


def test_skjemaet_sendes_ikke_med_cache(client, url):
    respons = client.get(url)
    assert "no-store" in respons["Cache-Control"]


# Vellykket registrering


def test_gyldig_registrering_lager_konto_logger_inn_og_sender_til_start(client, url):
    # Fra story 2.2 går brukeren til `/`, som sender videre til steg 1.
    respons = send(client, url)
    assert respons.status_code == 302
    assert respons["Location"] == "/"
    assert client.get("/")["Location"] == reverse("dokumenter:cv")

    bruker = Bruker.objects.get()
    assert bruker.email == "emma@eksempel.no"
    assert bruker.check_password(PASSORD)
    assert int(client.session["_auth_user_id"]) == bruker.pk


def test_passord_med_akkurat_minstelengden_godtas(client, url):
    respons = send(client, url, passord="x" * grenser.PASSORD_MIN)
    assert respons.status_code == 302
    assert Bruker.objects.count() == 1


def test_passord_med_mellomrom_lagres_slik_det_ble_skrevet(client, url):
    respons = send(client, url, passord=" hemmelig1 ")
    assert respons.status_code == 302
    bruker = Bruker.objects.get()
    assert bruker.check_password(" hemmelig1 ")
    assert not bruker.check_password("hemmelig1")


def test_passordet_lagres_bare_som_pbkdf2_hash(client, url):
    send(client, url)
    bruker = Bruker.objects.get()
    assert bruker.password.startswith("pbkdf2_sha256$")
    assert PASSORD not in bruker.password


def test_epost_med_mellomrom_og_store_bokstaver_normaliseres(client, url):
    # Issue #60: normaliseres før valideringen, så adressen godtas.
    respons = send(client, url, email="  Emma@Eksempel.NO ")
    assert respons.status_code == 302
    assert Bruker.objects.get().email == "emma@eksempel.no"


# Feil


def test_dobbel_epost_med_andre_bokstaver_gir_melding_og_ingen_ny_konto(client, url):
    Bruker.objects.create_user("emma@eksempel.no", password=PASSORD)
    respons = send(client, url, email="EMMA@eksempel.no")

    anta_feil(respons, "email", meldinger.BRUKER_FINNES)
    assert Bruker.objects.count() == 1
    assert "_auth_user_id" not in client.session

    # E-posten står bare i feltet brukeren skrev i, ikke i meldingen eller
    # andre steder på siden, og den lagrede skrivemåten vises ikke.
    html = respons.content.decode()
    assert html.count("EMMA@eksempel.no") == 1
    assert 'value="EMMA@eksempel.no"' in input_tag(html, "email")
    assert "emma@eksempel.no" not in html


def test_samtidig_registrering_gir_samme_melding(client, url, monkeypatch):
    # En annen forespørsel lager kontoen etter sjekkene i skjemaet, men før
    # lagringen. IntegrityError skal gi samme melding, ikke en feilside.
    original = RegistreringSkjema.validate_unique

    def validate_unique_og_samtidig_konto(self):
        original(self)
        Bruker.objects.create_user("emma@eksempel.no", password="annet-passord")

    monkeypatch.setattr(RegistreringSkjema, "validate_unique", validate_unique_og_samtidig_konto)
    respons = send(client, url, email="Emma@eksempel.no")

    anta_feil(respons, "email", meldinger.BRUKER_FINNES)
    assert Bruker.objects.count() == 1
    assert Bruker.objects.get().check_password("annet-passord")
    assert "_auth_user_id" not in client.session
    html = respons.content.decode()
    assert html.count("Emma@eksempel.no") == 1
    assert "emma@eksempel.no" not in html


def test_samtidig_registrering_fanges_av_sjekken_av_unike_felt(client, url, monkeypatch):
    # En annen forespørsel lager kontoen etter clean_email, men før modellens
    # sjekk av unike felt. Den sjekken skal gi samme melding (error_messages).
    original = RegistreringSkjema.clean_email

    def clean_email_og_samtidig_konto(self):
        email = original(self)
        Bruker.objects.create_user("emma@eksempel.no", password="annet-passord")
        return email

    monkeypatch.setattr(RegistreringSkjema, "clean_email", clean_email_og_samtidig_konto)
    respons = send(client, url, email="Emma@eksempel.no")

    anta_feil(respons, "email", meldinger.BRUKER_FINNES)
    assert Bruker.objects.count() == 1


@pytest.mark.parametrize("passord", [" " * 8, " abcdefg "])
def test_passordlengden_telles_uten_mellomrom_forst_og_sist(client, url, passord):
    respons = send(client, url, passord=passord)
    anta_feil(respons, "passord", meldinger.PASSORD_FOR_KORT)
    assert Bruker.objects.count() == 0


def test_kort_passord_gir_melding_og_ingen_konto(client, url):
    respons = send(client, url, passord="x" * (grenser.PASSORD_MIN - 1))
    anta_feil(respons, "passord", meldinger.PASSORD_FOR_KORT)
    assert Bruker.objects.count() == 0


def test_uten_avkrysning_gir_melding_og_ingen_konto(client, url):
    respons = send(client, url, personvern=False)
    anta_feil(respons, "personvern", meldinger.PERSONVERN_MANGLER)
    assert Bruker.objects.count() == 0


def test_ugyldig_epost_gir_djangos_melding_pa_norsk(client, url):
    respons = send(client, url, email="emma@")
    anta_feil(respons, "email", "Oppgi en gyldig e-postadresse")
    assert Bruker.objects.count() == 0


def test_passordet_fylles_aldri_inn_igjen(client, url):
    respons = send(client, url, personvern=False)
    html = respons.content.decode()
    assert PASSORD not in html
    assert "value=" not in input_tag(html, "passord")
    # E-posten står fortsatt i feltet, så brukeren slipper å skrive den igjen.
    assert 'value="emma@eksempel.no"' in input_tag(html, "email")


def test_flere_feil_samtidig(client, url):
    respons = send(client, url, passord="kort", personvern=False)
    html = respons.content.decode()
    assert meldinger.PASSORD_FOR_KORT in oppsummering(html)
    assert meldinger.PERSONVERN_MANGLER in oppsummering(html)
    assert Bruker.objects.count() == 0


# Passordregelen (FR-12, AD-15). Tekstene og grensen sjekkes ordrett i
# kjerne/tests/test_felles_konstanter.py.


def test_passordreglene_bruker_grensen():
    assert settings.AUTH_PASSWORD_VALIDATORS == [
        {
            "NAME": "kontoer.validering.MinimumLengdeUtenMellomrom",
            "OPTIONS": {"min_length": grenser.PASSORD_MIN},
        },
    ]


# Innlogget bruker og Min konto


def test_innlogget_bruker_sendes_fra_registrer_til_start(client, url):
    bruker = Bruker.objects.create_user("emma@eksempel.no", password=PASSORD)
    client.force_login(bruker)
    respons = client.get(url)
    assert respons.status_code == 302
    assert respons["Location"] == "/"


def test_min_konto_viser_eposten_til_den_som_er_logget_inn(client):
    emma = Bruker.objects.create_user("emma@eksempel.no", password=PASSORD)
    Bruker.objects.create_user("jonas@eksempel.no", password=PASSORD)
    client.force_login(emma)

    respons = client.get(reverse("kontoer:min_konto"))
    html = respons.content.decode()
    assert respons.status_code == 200
    assert "<h1>Min konto</h1>" in html
    assert "emma@eksempel.no" in html
    assert "jonas@eksempel.no" not in html
    assert "no-store" in respons["Cache-Control"]


def test_min_konto_krever_innlogging(client):
    respons = client.get(reverse("kontoer:min_konto"))
    assert respons.status_code == 302
    # LOGIN_URL er et URL-navn fra story 1.2.
    assert respons["Location"].startswith(resolve_url(settings.LOGIN_URL))
    assert resolve_url(settings.LOGIN_URL) == reverse("kontoer:logg_inn")


def test_min_konto_godtar_ikke_post(client):
    client.force_login(Bruker.objects.create_user("emma@eksempel.no", password=PASSORD))
    assert client.post(reverse("kontoer:min_konto")).status_code == 405


# Personvernsiden (NFR-4, UX-DR27, AD-5, AD-15)


def test_personvernsiden_er_apen_og_bruker_maldelen(client):
    respons = client.get(reverse("kontoer:personvern"))
    assert respons.status_code == 200
    assert "kontoer/personvern.html" in [mal.name for mal in respons.templates]
    assert "<h1>Personvern</h1>" in respons.content.decode()


def test_personvernsiden_forklarer_alle_punktene(client):
    tekst = " ".join(
        re.sub(r"<[^>]+>", " ", client.get(reverse("kontoer:personvern")).content.decode()).split()
    )
    # Hva som lagres, og at det er kryptert
    for ord_ in ("siste CV-en", "teksten fra CV-en", "stillingsannonsen", "de ønskede nøkkelordene", "resultatet", "kryptert"):
        assert ord_ in tekst
    # Hvor lenge, og hva som slettes av seg selv (PR #141)
    assert "Appen tar bare vare på det siste" in tekst
    assert "retter CV-teksten eller kjører en ny analyse, slettes det forrige resultatet" in tekst
    assert "Med «Start ny søknad» slettes resultatet, men CV-en beholdes" in tekst
    assert "til du sletter det" in tekst
    # Hva som sendes til KI, og hva som aldri sendes
    assert "sender appen CV-teksten, stillingsannonsen, de ønskede nøkkelordene og valgene dine" in tekst
    assert "E-posten og passordet til kontoen sendes aldri" in tekst
    # Navn og kontaktinformasjon som kan fjernes når CV-teksten rettes
    assert "navnet ditt og kontaktinformasjon" in tekst
    assert "fjerne dem når du retter CV-teksten" in tekst
    # Hvem KI-tjenesten er
    assert "Claude fra Anthropic" in tekst
    # Hva Anthropic gjør med det som er sendt (PR #141)
    assert "bruker ikke det appen sender, til å trene KI-modeller" in tekst
    assert "sletter det innen 30 dager" in tekst
    assert "Det som allerede er sendt, slettes ikke" in tekst
    # Dokumentene kan slettes når som helst, og kontoen beholdes da. Bare
    # sletting av kontoen sletter alt (story 2.5 og 1.4, issue #103).
    assert "slette dokumentene dine i Min konto når som helst" in tekst
    assert "men kontoen beholdes" in tekst
    assert "Sletter du hele kontoen, slettes alt appen har lagret om deg i databasen, også e-posten og passordet" in tekst
    # Bekreftelsessiden for «Slett mine dokumenter» sier det samme (PR #141)
    assert meldinger.DOKUMENTER_SLETT_BEKREFTELSE.endswith("Kontoen din beholdes.")


def test_personvernsiden_godtar_ikke_post(client):
    assert client.post(reverse("kontoer:personvern")).status_code == 405


# Besøkende på `/` havner på Logg inn, som lenker til registreringen (story 2.2)


def test_besokende_finner_registreringen_fra_start(client):
    respons = client.get("/", follow=True)
    assert respons.redirect_chain == [("/logg-inn/?next=/", 302)]
    html = respons.content.decode()
    assert f'Har du ikke en konto? <a href="{reverse("kontoer:registrer")}">Registrer deg</a>' in html


@pytest.mark.parametrize("passord", [" " * grenser.PASSORD_MIN, " abc ", "	" * 10])
def test_passordregelen_gjelder_ogsa_utenfor_registreringen(passord):
    # createsuperuser og changepassword bruker AUTH_PASSWORD_VALIDATORS (#100).
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError

    with pytest.raises(ValidationError) as feil:
        validate_password(passord)
    assert feil.value.messages == [meldinger.PASSORD_FOR_KORT]


def test_passord_med_mellomrom_rundt_godtas_av_passordregelen():
    from django.contrib.auth.password_validation import validate_password

    validate_password("  hemmelig1  ")


def test_lenken_til_personvern_apnes_i_ny_fane(client):
    # Skjemaet blir stående i den første fanen (#100, funn B8).
    html = client.get(reverse("kontoer:registrer")).content.decode()
    lenke = re.search(r'<a href="/personvern/"[^>]*>[^<]*</a>', html).group(0)
    assert 'target="_blank"' in lenke
    assert 'rel="noopener"' in lenke
    assert "(åpnes i ny fane)" in lenke

