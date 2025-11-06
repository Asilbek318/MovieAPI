from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.core import mail
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from movie.models import Movie


class TestMovieAPI(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='user', password='123')
        self.movie = Movie.objects.create(
            title="Test Film",
            description="Bu test filmi",
            rating=7)

    def authenticate(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_list_movies(self):
        url = reverse('movie-list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data["results"]), 1)

    def test_create_movie_and_email(self):
        self.authenticate()
        url = reverse('movie-list')
        data = {'title': 'Yangi Film', 'description': 'Yaxshi', 'rating': 9}

        resp = self.client.post(url, data, format='json')
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Movie.objects.count(), 2)
        self.assertEqual(len(mail.outbox), 1)

    def test_create_movie_without_auth(self):
        url = reverse('movie-list')
        resp = self.client.post(url, {"title": "Xato", "rating": 5})
        self.assertEqual(resp.status_code, 401)

    def test_retrieve_movie(self):
        url = reverse('movie-detail', kwargs={'pk': self.movie.pk})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

    def test_update_movie(self):
        self.authenticate()
        url = reverse('movie-detail', kwargs={'pk': self.movie.pk})
        data = {'title': "New", "description": "test", "rating": 8}
        resp = self.client.put(url, data, format='json')
        self.assertEqual(resp.status_code, 200)

    def test_delete_movie(self):
        self.authenticate()
        url = reverse('movie-detail', kwargs={'pk': self.movie.pk})
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 204)

    def test_pagination(self):
        for i in range(7):
            Movie.objects.create(title=f"Film {i}", rating=5)

        url = reverse('movie-list')
        resp = self.client.get(url)
        self.assertEqual(len(resp.data["results"]), 5)