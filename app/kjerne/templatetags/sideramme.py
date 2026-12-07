"""Mal-tagger til siderammen (UX-DR7, AD-15, AD-22).

`{% lag_fremdrift aktivt_steg siste_steg as stegliste %}` gir stegene til
`templates/felles/fremdriftslinje.html` fra `kjerne.fremdrift`. Mangler
`siste_steg`, brukes det aktive steget.
"""

from django import template

from kjerne.fremdrift import Fremdriftssteg
from kjerne.fremdrift import lag_fremdrift as _lag_fremdrift

register = template.Library()


@register.simple_tag
def lag_fremdrift(aktivt_steg, siste_steg=None) -> list[Fremdriftssteg]:
    aktivt = int(aktivt_steg)
    siste = aktivt if siste_steg in (None, "") else int(siste_steg)
    return _lag_fremdrift(aktivt, siste)
