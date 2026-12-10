from django.shortcuts import render

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from monitors.models import Monitor

from .analytics import get_monitor_analytics
from .serializers import CheckResultSerializer, IncidentSerializer


class UserMonitorView(APIView):
    permission_classes = [IsAuthenticated]

    def get_user_monitor(self, request, monitor_id):
        try:
            return Monitor.objects.get(id=monitor_id, user=request.user)
        except Monitor.DoesNotExist:
            return None

    def monitor_not_found(self):
        return Response({"detail": "Monitor not found."}, status=404)


class CheckResultListView(UserMonitorView):
    def get(self, request, monitor_id):
        monitor = self.get_user_monitor(request, monitor_id)
        if monitor is None:
            return self.monitor_not_found()

        check_results = monitor.check_results.order_by("-checked_at")
        serializer = CheckResultSerializer(check_results, many=True)

        return Response(serializer.data)


class IncidentListView(UserMonitorView):
    def get(self, request, monitor_id):
        monitor = self.get_user_monitor(request, monitor_id)
        if monitor is None:
            return self.monitor_not_found()

        incidents = monitor.incidents.order_by("-started_at")
        serializer = IncidentSerializer(incidents, many=True)

        return Response(serializer.data)


class MonitorAnalyticsView(UserMonitorView):
    def get(self, request, monitor_id):
        monitor = self.get_user_monitor(request, monitor_id)
        if monitor is None:
            return self.monitor_not_found()

        time_range = request.query_params.get("range", "24h")

        try:
            analytics = get_monitor_analytics(monitor, time_range)
        except ValueError as error:
            return Response({"detail": str(error)}, status=400)

        return Response(analytics)


def dashboard(request):
    return render(request, "dashboard.html")


def landing(request):
    return render(request, "landing.html")


def login_page(request):
    return render(request, "login.html")


def register_page(request):
    return render(request, "register.html")


def monitor_detail(request, monitor_id):
    return render(
        request,
        "monitor-detail.html",
        {"monitor_id": monitor_id},
    )


def settings_page(request):
    return render(request, "settings.html")