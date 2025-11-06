from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from movie.models import Movie, Like, Dislike

class TestLikeDislikeAPI(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="user", password="123")
        self.movie = Movie.objects.create(title="Film", rating=7)

    def auth(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_like_once(self):
        self.auth()
        url = reverse('movie-likes', kwargs={'movie_pk': self.movie.pk})
        r1 = self.client.post(url)
        r2 = self.client.post(url)
        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r2.status_code, 400)

    def test_dislike_removes_like(self):
        self.auth()
        Like.objects.create(movie=self.movie, user=self.user)
        url = reverse('movie-dislikes', kwargs={'movie_pk': self.movie.pk})
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 201)
        self.assertFalse(Like.objects.filter(movie=self.movie, user=self.user).exists())
        self.assertTrue(Dislike.objects.filter(movie=self.movie, user=self.user).exists())