"""Lager app/.env fra .env.example med nye nøkler (AD-14, NFR-1, NFR-3).

Kjøres fra mappen app/:

    python lag_env.py

Skriptet kopierer .env.example til .env og fyller inn en ny tilfeldig
DJANGO_SECRET_KEY og en ny Fernet-nøkkel i KRYPTERINGSNOKKEL. Resten kopieres
som det står. Finnes .env fra før, røres den ikke, fordi en ny
krypteringsnøkkel gjør alle lagrede dokumenter uleselige.

Skriptet bruker bare standardbiblioteket, så det virker før
`pip install -r requirements.txt`.
"""

import base64
import os
import secrets
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent


def ny_hemmelig_nokkel() -> str:
    """Tilfeldig verdi for DJANGO_SECRET_KEY."""
    return secrets.token_urlsafe(50)


def ny_krypteringsnokkel() -> str:
    """Ny Fernet-nøkkel: 32 tilfeldige byte, base64-kodet for URL-er (AD-9)."""
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")


NYE_VERDIER = {
    "DJANGO_SECRET_KEY": ny_hemmelig_nokkel,
    "KRYPTERINGSNOKKEL": ny_krypteringsnokkel,
}


def lag_env(mappe: Path) -> bool:
    """Lager mappe/.env fra mappe/.env.example.

    Returnerer True når fila ble laget, og False når .env fantes fra før.
    """
    env = mappe / ".env"
    if env.exists():
        return False

    linjer = []
    for linje in (mappe / ".env.example").read_text(encoding="utf-8").splitlines():
        navn = linje.split("=", 1)[0].strip()
        if "=" in linje and not linje.lstrip().startswith("#") and navn in NYE_VERDIER:
            linje = f"{navn}={NYE_VERDIER[navn]()}"
        linjer.append(linje)

    # Fila lages med rettigheter 0o600 med en gang, så nøklene aldri kan
    # leses av andre brukere. O_EXCL feiler hvis fila finnes fra før.
    try:
        fd = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return False
    with open(fd, "w", encoding="utf-8") as fil:
        fil.write("\n".join(linjer) + "\n")
    return True


def main() -> None:
    if lag_env(APP_DIR):
        print(
            "Laget .env med ny DJANGO_SECRET_KEY og KRYPTERINGSNOKKEL.\n"
            "Appen kjører i testmodus til du legger inn ANTHROPIC_API_KEY i .env."
        )
    else:
        print(
            ".env finnes allerede, så den er ikke endret.\n"
            "En ny KRYPTERINGSNOKKEL ville gjort dokumentene som er lagret i "
            "databasen, uleselige. Vil du starte helt på nytt, sletter du både "
            ".env og db.sqlite3 og kjører skriptet igjen."
        )


if __name__ == "__main__":
    main()
