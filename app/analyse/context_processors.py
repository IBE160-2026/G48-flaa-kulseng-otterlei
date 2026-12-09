"""`siste_steg` til alle maler (UX-DR7, AD-2, AD-22, story 3.2).

Fremdriftslinjen trenger det siste steget brukeren kan nå. Det regnes bare ut
i `analyse.tjenester.siste_steg` (AD-22), og `dokumenter` får ikke importere
`analyse` (AD-2). Derfor gir denne context processoren `siste_steg` til
malene, så steg 1 ikke trenger å regne den ut selv.

Verdien er en funksjon uten argumenter. Django kaller den først når en mal
bruker variabelen, så sider uten fremdriftslinje ikke spør databasen.
Besøkende får ingen verdi. Et view som setter `siste_steg` selv (steg 2 og
4), går foran, fordi konteksten fra viewet legges over den fra context
processorene.
"""

from django.http import HttpRequest

from analyse.tjenester import siste_steg


def fremdrift(request: HttpRequest) -> dict:
    bruker = getattr(request, "user", None)
    if bruker is None or not bruker.is_authenticated:
        return {}
    return {"siste_steg": lambda: siste_steg(bruker)}
