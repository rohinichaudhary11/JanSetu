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


def test_password_reset_revokes_existing_sessions():
    from apps.accounts.views import ResetPasswordView

    record = MagicMock(expires_at=datetime.now(timezone.utc) + timedelta(minutes=5))
    body = {"token": "t" * 32, "password": "new-password-1", "confirm_password": "new-password-1"}
    request = APIRequestFactory().post("/api/v1/auth/reset-password", body, format="json")
    with patch("apps.accounts.views.PasswordResetToken.objects") as tokens, patch("apps.accounts.views.RefreshToken.objects") as sessions, patch("apps.accounts.views.audit"):
        tokens.select_related.return_value.filter.return_value.first.return_value = record
        response = ResetPasswordView.as_view()(request)

    assert response.status_code == 200
    sessions.filter.assert_called_once_with(user=record.user, revoked_at__isnull=True)
    sessions.filter.return_value.update.assert_called_once()


def test_used_invitation_cannot_be_revoked():
    from apps.accounts.views import InvitationRevokeView

    invitation = MagicMock(used_at=datetime.now(timezone.utc))
    request = APIRequestFactory().post("/api/v1/invitations/abc/revoke")
    force_authenticate(request, user=make_user("Super Admin"))
    with patch("apps.accounts.views.Invitation.objects") as invitations, patch("apps.accounts.views.audit"):
        invitations.filter.return_value.first.return_value = invitation
        response = InvitationRevokeView.as_view()(request, invitation_id="abc")

    assert response.status_code == 409
    invitation.save.assert_not_called()
