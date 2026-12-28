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


def test_approval_decision_accepts_an_empty_note():
    from apps.ai_assistant.serializers import ApprovalDecisionSerializer

    assert ApprovalDecisionSerializer(data={"approved": True, "note": ""}).is_valid()


def _portal(body):
    from apps.ai_assistant.rpa_views import PortalActionCreateView

    request = APIRequestFactory().post("/api/v1/portal/actions", body, format="json")
    with patch("apps.ai_assistant.rpa_views.create_portal_action") as create:
        create.return_value = SimpleNamespace(id="1", incident_id="INC-1", action_type="a", portal_reference="MP-1", status="submitted", payload={}, created_at=None)
        response = PortalActionCreateView.as_view()(request)
    return response, create


def test_portal_action_rejects_non_object_payload():
    response, create = _portal({"incident_id": "INC-1", "payload": ["not", "an", "object"]})

    assert response.status_code == 422
    create.assert_not_called()


def test_portal_action_rejects_blank_or_overlong_action_type():
    for action_type in ("   ", "x" * 81, None):
        response, create = _portal({"incident_id": "INC-1", "action_type": action_type})

        assert response.status_code == 422
        create.assert_not_called()


def test_payload_cannot_override_the_incident_reference():
    from services.rpa.portal import create_portal_action

    with patch("services.rpa.portal.Incident.objects"), patch("services.rpa.portal.PortalAction.objects") as actions:
        create_portal_action("INC-1", "create-work-order", {"incident": "INC-999"})

    assert actions.create.call_args.kwargs["payload"]["incident"] == "INC-1"


def test_investigation_without_auto_approval_waits_for_a_human():
    from services.agentic_ai import investigation

    run = SimpleNamespace(output_payload={}, status="running", completed_at=None, save=MagicMock())
    with patch.object(investigation, "Incident") as incident, patch.object(investigation, "AgentRun") as agent_run, patch.object(investigation, "ApprovalRequest") as approval, patch.object(investigation, "AgentExecutionLog"):
        incident.objects.filter.return_value.first.return_value = None
        agent_run.objects.create.return_value = run
        result = investigation.start_investigation(None, auto_approve=False)

    assert result.status == "awaiting_approval"
    approval.objects.create.assert_called_once()
    assert agent_run.objects.create.call_args.kwargs["requires_approval"] is True


def test_decide_run_requires_a_pending_approval():
    import pytest
    from services.agentic_ai import investigation

    with patch.object(investigation, "AgentRun") as agent_run:
        agent_run.objects.filter.return_value.first.return_value = SimpleNamespace(approvals=SimpleNamespace(filter=lambda **_: SimpleNamespace(first=lambda: None)))
        with pytest.raises(ValueError, match="No pending approval"):
            investigation.decide_run("run-1", True)
