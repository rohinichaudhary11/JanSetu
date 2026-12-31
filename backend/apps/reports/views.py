from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.services import role_name

from .models import Complaint, ComplaintAttachment
from .serializers import ComplaintSerializer, ComplaintStatusSerializer

# Stored files take their extension from the validated content type, never from
# the client-supplied filename.
ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_FILE_BYTES = 5 * 1024 * 1024
ADMIN_ROLES = {"Super Admin", "Municipal Admin", "Ward Officer"}


def _coordinate(value, limit):
    if value is None or value == "":
        return None
    number = float(value)
    if not isfinite(number) or abs(number) > limit:
        raise ValueError("Coordinate is outside the allowed range")
    return number


class ComplaintListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = Complaint.objects.order_by("-created_at")
        current_role = role_name(request.user)
        if current_role == "Citizen":
            query = query.filter(citizen=request.user)
        elif current_role not in ADMIN_ROLES:
            return Response({"detail": "Insufficient permissions"}, status=403)
        return Response(ComplaintSerializer(query[:100], many=True).data)

    def post(self, request):
        """Submit a complaint; only citizen accounts may do so."""
        if role_name(request.user) != "Citizen":
            return Response({"detail": "Only Citizen accounts can submit citizen complaints"}, status=403)
        category = str(request.data.get("category", "")).strip()
        description = str(request.data.get("description", "")).strip()
        if not category or len(description) < 10:
            return Response({"detail": "Category and a meaningful description are required"}, status=422)
        if len(category) > 80:
            return Response({"detail": "Category must be 80 characters or fewer"}, status=422)
        try:
            latitude = _coordinate(request.data.get("latitude"), 90)
            longitude = _coordinate(request.data.get("longitude"), 180)
        except (TypeError, ValueError):
            return Response({"detail": "latitude and longitude must be valid coordinates"}, status=422)
        photograph = request.FILES.get("photograph")
        if photograph:
            if photograph.content_type not in ALLOWED_TYPES:
                return Response({"detail": "Only JPEG, PNG and WebP photographs are accepted"}, status=415)
            content = photograph.read(MAX_FILE_BYTES + 1)
            if len(content) > MAX_FILE_BYTES:
                return Response({"detail": "Photograph must be 5 MB or smaller"}, status=413)
        complaint = Complaint.objects.create(id=str(uuid4()), complaint_number=f"NP-C-{uuid4().hex[:10].upper()}", citizen=request.user, category=category, description=description, latitude=latitude, longitude=longitude)
        if photograph:
            folder = Path(settings.UPLOAD_DIR) / "complaints"
            folder.mkdir(parents=True, exist_ok=True)
            stored = folder / f"{complaint.id}-{uuid4().hex}{ALLOWED_TYPES[photograph.content_type]}"
            stored.write_bytes(content)
            ComplaintAttachment.objects.create(id=str(uuid4()), complaint=complaint, original_name=photograph.name, stored_path=str(stored), content_type=photograph.content_type, size_bytes=len(content))
        return Response(ComplaintSerializer(complaint).data, status=201)


class ComplaintDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, complaint_id):
        item = Complaint.objects.filter(id=complaint_id).first()
        if item is None:
            return Response({"detail": "Complaint not found"}, status=404)
        if role_name(request.user) == "Citizen" and item.citizen_id != request.user.id:
            return Response({"detail": "Complaint not found"}, status=404)
        if role_name(request.user) != "Citizen" and role_name(request.user) not in ADMIN_ROLES:
            return Response({"detail": "Insufficient permissions"}, status=403)
        return Response(ComplaintSerializer(item).data)


class ComplaintStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, complaint_id):
        if role_name(request.user) not in ADMIN_ROLES:
            return Response({"detail": "Insufficient permissions"}, status=403)
        item = Complaint.objects.filter(id=complaint_id).first()
        if item is None:
            return Response({"detail": "Complaint not found"}, status=404)
        serializer = ComplaintStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.status = serializer.validated_data["status"]
        item.internal_remarks = serializer.validated_data.get("internal_remarks", item.internal_remarks)
        item.updated_at = datetime.now(timezone.utc)
        item.save(update_fields=["status", "internal_remarks", "updated_at"])
        return Response(ComplaintSerializer(item).data)
