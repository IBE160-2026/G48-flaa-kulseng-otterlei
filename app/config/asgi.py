"""ASGI-inngang for Django (AD-1). Appen kjøres med runserver (AD-18)."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_asgi_application()
