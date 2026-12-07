"""Brukermodellen med e-post som brukernavn (FR-12, FR-13, FR-17, AD-11).

`AUTH_USER_MODEL = "kontoer.Bruker"` står i settings fra første migrering.
E-posten lagres med små bokstaver og uten mellomrom først og sist, og den er
unik. Feltnavnene `email`, `is_active`, `is_staff` og `date_joined` er de
Django forventer, så Djangos innloggingsskjema virker, og skjemaene for
registrering kan arve fra Djangos egne (Epic 1, AD-2, AD-16).
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class BrukerManager(BaseUserManager):
    """Lager brukere og finner dem på e-post, alltid med normalisert e-post."""

    use_in_migrations = True

    @classmethod
    def normalize_email(cls, email: str | None) -> str:
        """Små bokstaver og ingen mellomrom først og sist (AD-11)."""
        return (email or "").strip().lower()

    def create_user(self, email: str, password: str | None = None, **ekstra):
        email = self.normalize_email(email)
        if not email:
            raise ValueError("E-post må fylles ut.")
        bruker = self.model(email=email, **ekstra)
        bruker.set_password(password)
        bruker.save(using=self._db)
        return bruker

    def get_by_natural_key(self, email: str):
        """Brukes ved innlogging, så e-posten normaliseres også der (AD-11)."""
        return self.get(email=self.normalize_email(email))


class Bruker(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("e-post", unique=True)
    is_active = models.BooleanField("aktiv", default=True)
    is_staff = models.BooleanField("ansatt", default=False)
    date_joined = models.DateTimeField("registrert", default=timezone.now)

    objects = BrukerManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        verbose_name = "bruker"
        verbose_name_plural = "brukere"

    def clean(self) -> None:
        super().clean()
        self.email = BrukerManager.normalize_email(self.email)

    def save(self, *args, **kwargs) -> None:
        # Gjelder også objects.create() og direkte save(), så samme adresse
        # aldri kan lagres to ganger med ulike store og små bokstaver (AD-11).
        self.email = BrukerManager.normalize_email(self.email)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.email
