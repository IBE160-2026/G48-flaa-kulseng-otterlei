#!/usr/bin/env python
"""Djangos kommandolinje for appen (AD-1, AD-18). Kjøres fra mappen app/."""

import os
import sys


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as feil:
        raise ImportError(
            "Fant ikke Django. Har du aktivert det virtuelle miljøet og kjørt "
            "`pip install -r requirements.txt`? Se «Kom i gang» i README."
        ) from feil
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
