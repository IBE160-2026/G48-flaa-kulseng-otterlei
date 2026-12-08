"""Story 2.1: filnavnet, fila og teksten i dokumenter.CV, kryptert (FR-1, AD-9).

Kolonnene er NOT NULL. Standardverdiene under fyller bare rader som finnes fra
før (`preserve_default=False`), og krypteres som alt annet innhold.
"""

import kjerne.felt
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('dokumenter', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='cv',
            name='filnavn',
            field=kjerne.felt.KryptertTekstFelt(default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='cv',
            name='fil',
            field=kjerne.felt.KryptertBinaerFelt(default=b''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='cv',
            name='tekst',
            field=kjerne.felt.KryptertTekstFelt(default=''),
            preserve_default=False,
        ),
    ]
