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


def test_pincode_rejects_non_ascii_digits():
    from apps.incidents.serializers import IncidentWriteSerializer
    from rest_framework.exceptions import ValidationError

    try:
        IncidentWriteSerializer().validate_pincode("\u0968\u096b\u0966\u0966\u0966\u0967")
    except ValidationError:
        return
    raise AssertionError("Devanagari digits should be rejected")
