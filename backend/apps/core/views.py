import logging

from django.conf import settings
from django.db import connection
from django.utils.timezone import now
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)


class HealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({"status": "ok", "service": "api", "demo_mode": settings.DEMO_MODE, "environment": settings.ENVIRONMENT, "timestamp": now().isoformat()})


class DatabaseHealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT version()")
                database_version = cursor.fetchone()[0]
                postgis_version = None
                if settings.USE_GEODJANGO:
                    cursor.execute("SELECT PostGIS_Full_Version()")
                    postgis_version = cursor.fetchone()[0]
            return Response({"status": "ok", "service": "postgresql", "database_version": database_version, "postgis_version": postgis_version})
        except Exception as error:
            logger.warning("Database health check failed: %s", error)
            return Response({"status": "unavailable", "service": "postgresql"}, status=503)
