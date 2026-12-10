from django.test import TestCase
from rest_framework.test import APIClient

from accounts.jwt import generate_tokens
from accounts.models import User


class AuthApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="ada@example.com",
            username="ada",
            password="pass-word-123",
        )

    def test_register_creates_user(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "grace@example.com",
                "username": "grace",
                "password": "pass-word-123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(email="grace@example.com").exists())

    def test_login_returns_access_and_refresh_tokens(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": "ada@example.com",
                "password": "pass-word-123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data["tokens"])
        self.assertIn("refresh", response.data["tokens"])

    def test_refresh_token_cannot_be_used_as_access_token(self):
        tokens = generate_tokens(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['refresh']}"
        )

        response = self.client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 401)
        self.assertIn("Invalid token type", str(response.data))

    def test_access_token_returns_current_user(self):
        tokens = generate_tokens(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )

        response = self.client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "ada@example.com")
