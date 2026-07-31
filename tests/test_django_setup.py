# tests/test_django_setup.py

from __future__ import annotations

from django.conf import settings


def test_django_settings_load() -> None:
    assert settings.ROOT_URLCONF == "config.urls"
