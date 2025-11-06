from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

class TestJWTAuth(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="user1", password="123")

    def test_obtain_jwt_token(self):
        url = reverse('token_obtain_pair')
        resp = self.client.post(url, {"username": "user1", "password": "123"})
        self.assertEqual(resp.status_code, 200)

    def test_refresh_jwt_token(self):
        refresh = RefreshToken.for_user(self.user)
        url = reverse('token_refresh')
        resp = self.client.post(url, {"refresh": str(refresh)})
        self.assertEqual(resp.status_code, 200)
