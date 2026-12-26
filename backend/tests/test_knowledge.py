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


def test_corrupt_documents_raise_value_error():
    from services.rag.document import extract_upload

    for name in ("broken.pdf", "broken.docx"):
        try:
            extract_upload(name, b"this is not a real document")
        except ValueError:
            continue
        raise AssertionError(f"{name} should be rejected")
