"""WSGI-inngang for Django (AD-1). Appen kjøres med runserver (AD-18)."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
