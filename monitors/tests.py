from django.test import TestCase
from rest_framework.test import APIClient

from accounts.jwt import generate_tokens
from accounts.models import User
from monitors.models import Monitor


class MonitorApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(
            email="owner@example.com",
            username="owner",
            password="pass-word-123",
        )
        self.other = User.objects.create_user(
            email="other@example.com",
            username="other",
            password="pass-word-123",
        )
        self.monitor = Monitor.objects.create(
            user=self.owner,
            name="Owner monitor",
            url="https://example.com/health",
        )
        owner_tokens = generate_tokens(self.owner)
        self.owner_client = APIClient()
        self.owner_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {owner_tokens['access']}"
        )
        other_tokens = generate_tokens(self.other)
        self.other_client = APIClient()
        self.other_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {other_tokens['access']}"
        )

    def test_create_monitor_accepts_valid_values(self):
        response = self.owner_client.post(
            "/api/monitors/",
            {
                "name": "API",
                "url": "https://example.com",
                "method": "get",
                "expected_status": 200,
                "timeout": 10,
                "interval": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["method"], "GET")

    def test_create_monitor_rejects_invalid_values(self):
        response = self.owner_client.post(
            "/api/monitors/",
            {
                "name": "API",
                "url": "https://example.com",
                "method": "TRACE",
                "expected_status": 99,
                "timeout": 0,
                "interval": 0,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("method", response.data)
        self.assertIn("expected_status", response.data)
        self.assertIn("timeout", response.data)
        self.assertIn("interval", response.data)

    def test_other_user_cannot_read_or_list_the_monitor(self):
        detail = self.other_client.get(f"/api/monitors/{self.monitor.id}/")
        checks = self.other_client.get(
            f"/api/monitoring/monitors/{self.monitor.id}/checks/"
        )
        listing = self.other_client.get("/api/monitors/")

        self.assertEqual(detail.status_code, 404)
        self.assertEqual(checks.status_code, 404)
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.data, [])
