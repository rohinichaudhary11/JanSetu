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


def test_malformed_password_hash_fails_verification():
    from apps.accounts.services import verify_password

    assert verify_password("secret-password", "not-an-argon2-hash") is False


def test_user_list_rejects_negative_offset():
    from apps.accounts.views import UserListView

    request = APIRequestFactory().get("/api/v1/users?offset=-1")
    force_authenticate(request, user=make_user("Super Admin"))
    with patch("apps.accounts.views.User.objects"):
        response = UserListView.as_view()(request)

    assert response.status_code == 422
