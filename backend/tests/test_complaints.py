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


def _submit(data):
    from apps.reports.views import ComplaintListCreateView

    request = APIRequestFactory().post("/api/v1/complaints", data, format="multipart")
    force_authenticate(request, user=make_user("Citizen"))
    with patch("apps.reports.views.Complaint.objects") as complaints, patch("apps.reports.views.ComplaintSerializer") as serializer:
        serializer.return_value.data = {}
        response = ComplaintListCreateView.as_view()(request)
    return response, complaints


def test_rejected_photograph_does_not_leave_an_orphan_complaint():
    photo = SimpleUploadedFile("notes.gif", b"GIF89a", content_type="image/gif")
    response, complaints = _submit({"category": "Road Damage", "description": "Large pothole near the market", "photograph": photo})

    assert response.status_code == 415
    complaints.create.assert_not_called()


def test_invalid_complaint_coordinates_are_rejected():
    for latitude in ("north", "nan", "91"):
        response, complaints = _submit({"category": "Road Damage", "description": "Large pothole near the market", "latitude": latitude})

        assert response.status_code == 422
        complaints.create.assert_not_called()


def test_zero_coordinates_are_preserved():
    response, complaints = _submit({"category": "Road Damage", "description": "Large pothole near the market", "latitude": "0", "longitude": "0"})

    assert response.status_code == 201
    assert complaints.create.call_args.kwargs["latitude"] == 0


def test_overlong_complaint_category_is_rejected():
    response, complaints = _submit({"category": "x" * 81, "description": "Large pothole near the market"})

    assert response.status_code == 422
    complaints.create.assert_not_called()


def _change_status(body):
    from apps.reports.views import ComplaintStatusView

    item = MagicMock(internal_remarks="Crew dispatched", updated_at=None)
    request = APIRequestFactory().patch("/api/v1/complaints/c1/status", body, format="json")
    force_authenticate(request, user=make_user("Ward Officer"))
    with patch("apps.reports.views.Complaint.objects") as complaints, patch("apps.reports.views.ComplaintSerializer") as serializer:
        serializer.return_value.data = {}
        complaints.filter.return_value.first.return_value = item
        assert ComplaintStatusView.as_view()(request, complaint_id="c1").status_code == 200
    return item


def test_status_change_keeps_remarks_when_none_are_sent():
    assert _change_status({"status": "Resolved"}).internal_remarks == "Crew dispatched"


def test_status_change_stamps_updated_at():
    assert isinstance(_change_status({"status": "Assigned"}).updated_at, datetime)


def test_stored_photograph_extension_follows_content_type(tmp_path):
    from apps.reports.views import ComplaintListCreateView

    photo = SimpleUploadedFile("shell.php", b"\x89PNG\r\n", content_type="image/png")
    request = APIRequestFactory().post("/api/v1/complaints", {"category": "Road Damage", "description": "Large pothole near the market", "photograph": photo}, format="multipart")
    force_authenticate(request, user=make_user("Citizen"))
    with patch("apps.reports.views.settings.UPLOAD_DIR", tmp_path), patch("apps.reports.views.Complaint.objects") as complaints, patch("apps.reports.views.ComplaintAttachment.objects") as attachments, patch("apps.reports.views.ComplaintSerializer") as serializer:
        complaints.create.return_value = SimpleNamespace(id="complaint-1")
        serializer.return_value.data = {}
        response = ComplaintListCreateView.as_view()(request)

    assert response.status_code == 201
    assert attachments.create.call_args.kwargs["stored_path"].endswith(".png")
    assert [path.suffix for path in (tmp_path / "complaints").iterdir()] == [".png"]
