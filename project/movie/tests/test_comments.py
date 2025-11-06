from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from movie.models import Movie, Comment


class TestCommentsAPI(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='user', password='12345')
        self.movie = Movie.objects.create(title="Film1", rating=7)

    def authenticate(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_create_comment(self):
        self.authenticate()
        url = reverse('movie-comments-list', kwargs={'movie_pk': self.movie.pk})
        response = self.client.post(url, {"text": "Yaxshi!"})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Comment.objects.count(), 1)

    def test_create_comment_without_auth(self):
        url = reverse('movie-comments-list', kwargs={'movie_pk': self.movie.pk})
        response = self.client.post(url, {"text": "Yo'q"})

        self.assertEqual(response.status_code, 401)