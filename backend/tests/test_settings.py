import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIRequestFactory, force_authenticate


def make_user(role):
    return SimpleNamespace(id="user-1", is_authenticated=True, account_status="active", role_id="r1", role=SimpleNamespace(role_name=role))


def test_database_password_with_reserved_characters_round_trips(monkeypatch):
    from config.settings import database_config

    for name, value in {"DB_USER": "civic user", "DB_PASSWORD": "p@ss word#1", "DB_HOST": "localhost", "DB_PORT": "5432", "DB_NAME": "db"}.items():
        monkeypatch.setenv(name, value)
    config = database_config()

    assert config["USER"] == "civic user"
    assert config["PASSWORD"] == "p@ss word#1"
