from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.jwt import generate_tokens
from accounts.models import User
from monitoring.models import CheckResult, Incident
from monitoring.tasks import check_monitor_task, schedule_monitor_checks
from monitors.models import Monitor


class IncidentTaskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="ada@example.com",
            username="ada",
            password="pass-word-123",
        )
        self.monitor = Monitor.objects.create(
            user=self.user,
            name="API",
            url="https://example.com/health",
            interval=5,
        )

    def record(self, success):
        CheckResult.objects.create(
            monitor=self.monitor,
            status_code=200 if success else 500,
            response_time=0.1,
            is_success=success,
        )
        return {
            "success": success,
            "status_code": 200 if success else 500,
            "response_time": 0.1,
        }

    @patch("monitoring.tasks.check_monitor")
    @patch("monitoring.tasks.send_incident_started_email_task.delay")
    def test_third_failure_opens_one_incident(self, started_email, check_monitor):
        check_monitor.side_effect = lambda monitor: self.record(False)

        for _ in range(2):
            check_monitor_task(self.monitor.id)

        self.assertEqual(Incident.objects.count(), 0)

        check_monitor_task(self.monitor.id)

        incident = Incident.objects.get()
        self.assertFalse(incident.is_resolved)
        self.assertEqual(incident.failure_count, 3)
        started_email.assert_called_once_with(incident.id)

    @patch("monitoring.tasks.check_monitor")
    @patch("monitoring.tasks.send_incident_started_email_task.delay")
    def test_later_failure_updates_the_open_incident(self, started_email, check_monitor):
        check_monitor.side_effect = lambda monitor: self.record(False)

        for _ in range(4):
            check_monitor_task(self.monitor.id)

        incident = Incident.objects.get()
        self.assertEqual(incident.failure_count, 4)
        started_email.assert_called_once()

    @patch("monitoring.tasks.check_monitor")
    @patch("monitoring.tasks.send_incident_resolved_email_task.delay")
    @patch("monitoring.tasks.send_incident_started_email_task.delay")
    def test_success_resolves_the_open_incident(
        self,
        started_email,
        resolved_email,
        check_monitor,
    ):
        check_monitor.side_effect = lambda monitor: self.record(False)
        for _ in range(3):
            check_monitor_task(self.monitor.id)

        check_monitor.side_effect = lambda monitor: self.record(True)
        check_monitor_task(self.monitor.id)

        incident = Incident.objects.get()
        self.assertTrue(incident.is_resolved)
        self.assertIsNotNone(incident.resolved_at)
        resolved_email.assert_called_once_with(incident.id)
        started_email.assert_called_once()

    def test_scheduler_skips_monitors_checked_inside_their_interval(self):
        self.monitor.last_checked_at = timezone.now() - timedelta(minutes=1)
        self.monitor.save(update_fields=["last_checked_at"])

        with patch("monitoring.tasks.check_monitor_task.delay") as delay:
            result = schedule_monitor_checks()

        self.assertEqual(result["scheduled"], 0)
        delay.assert_not_called()

    def test_scheduler_queues_a_monitor_when_its_interval_has_elapsed(self):
        self.monitor.last_checked_at = timezone.now() - timedelta(minutes=5)
        self.monitor.save(update_fields=["last_checked_at"])

        with patch("monitoring.tasks.check_monitor_task.delay") as delay:
            result = schedule_monitor_checks()

        self.assertEqual(result["scheduled"], 1)
        delay.assert_called_once_with(self.monitor.id)


class AnalyticsApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="ada@example.com",
            username="ada",
            password="pass-word-123",
        )
        self.monitor = Monitor.objects.create(
            user=self.user,
            name="API",
            url="https://example.com/health",
        )
        token = generate_tokens(self.user)["access"]
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_invalid_range_is_rejected(self):
        response = self.client.get(
            f"/api/monitoring/monitors/{self.monitor.id}/analytics/?range=1y"
        )

        self.assertEqual(response.status_code, 400)

    def test_analytics_uses_one_name_per_metric(self):
        CheckResult.objects.create(
            monitor=self.monitor,
            status_code=200,
            response_time=0.25,
            is_success=True,
        )

        response = self.client.get(
            f"/api/monitoring/monitors/{self.monitor.id}/analytics/?range=24h"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["uptime_percentage"], 100.0)
        self.assertEqual(response.data["average_response_time_ms"], 250.0)
        self.assertNotIn("uptime", response.data)
        self.assertNotIn("avg", response.data)
        self.assertNotIn("p95", response.data)
