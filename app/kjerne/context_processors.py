"""Variabler som alle maler får (FR-9, UX-DR4, AD-14).

`testmodus` styrer testmodus-banneret i `templates/felles/testmodus_banner.html`.
Malene leser bare denne variabelen, aldri `settings` (AD-14).
"""

from django.http import HttpRequest

from kjerne.testmodus import er_testmodus


def testmodus(request: HttpRequest) -> dict[str, bool]:
    return {"testmodus": er_testmodus()}
