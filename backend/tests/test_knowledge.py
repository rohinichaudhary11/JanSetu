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


def test_upload_rejects_overlong_verification_status():
    from apps.knowledge_base.views import KnowledgeUploadView

    upload = SimpleUploadedFile("guide.txt", b"Civic drainage guidance for ward officers.")
    request = APIRequestFactory().post("/api/v1/knowledge/upload", {"file": upload, "verification_status": "x" * 31}, format="multipart")
    with patch("apps.knowledge_base.views.ingest_document") as ingest, patch("apps.knowledge_base.views.KnowledgeDocumentSerializer") as serializer:
        serializer.return_value.data = {}
        response = KnowledgeUploadView.as_view()(request)

    assert response.status_code == 400
    ingest.assert_not_called()
