from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.core import mail
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Movie, Comment, Like, Dislike


class MovieAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(username='user1', password='123')
        self.user2 = User.objects.create_user(username='user2', password='123')
        self.movie = Movie.objects.create(
            title="Test Film",
            description="Bu test filmi",
            rating=7
        )

    def authenticate_user(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    def test_list_movies(self):
        url = reverse('movie-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Test Film')

    def test_create_movie_and_email(self):
        self.authenticate_user(self.user1)
        url = reverse('movie-list')
        data = {'title': 'Yangi Film', 'description': 'Yaxshi', 'rating': 9}
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Movie.objects.count(), 2)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Yangi Film', mail.outbox[0].subject)

    def test_create_movie_without_auth(self):
        url = reverse('movie-list')
        data = {'title': 'Xato', 'rating': 5}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 401)

    def test_retrieve_movie(self):
        url = reverse('movie-detail', kwargs={'pk': self.movie.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'Test Film')

    def test_update_movie(self):
        self.authenticate_user(self.user1)
        url = reverse('movie-detail', kwargs={'pk': self.movie.pk})
        data = {'title': 'O\'zgartirildi', 'description': 'yangi', 'rating': 8}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.title, 'O\'zgartirildi')

    def test_delete_movie(self):
        self.authenticate_user(self.user1)
        movie2 = Movie.objects.create(title="O'chiriladigan", rating=5)
        url = reverse('movie-detail', kwargs={'pk': movie2.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Movie.objects.filter(pk=movie2.pk).exists())

    def test_create_comment(self):
        self.authenticate_user(self.user1)
        url = reverse('movie-comments-list', kwargs={'movie_pk': self.movie.pk})
        data = {'text': 'Juda yaxshi!'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Comment.objects.count(), 1)
        comment = Comment.objects.first()
        self.assertEqual(comment.user, self.user1)
        self.assertEqual(comment.text, 'Juda yaxshi!')

    def test_create_comment_without_auth(self):
        url = reverse('movie-comments-list', kwargs={'movie_pk': self.movie.pk})
        data = {'text': 'Xato'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 401)

    def test_like_movie_once(self):
        self.authenticate_user(self.user1)
        url = reverse('movie-likes', kwargs={'movie_pk': self.movie.pk})

        response1 = self.client.post(url, {}, format='json')
        self.assertEqual(response1.status_code, 201)
        self.assertTrue(Like.objects.filter(movie=self.movie, user=self.user1).exists())

        response2 = self.client.post(url, {}, format='json')
        self.assertEqual(response2.status_code, 400)

    def test_dislike_removes_like(self):
        self.authenticate_user(self.user1)
        Like.objects.create(movie=self.movie, user=self.user1)

        url = reverse('movie-dislikes', kwargs={'movie_pk': self.movie.pk})
        response = self.client.post(url, {}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertFalse(Like.objects.filter(movie=self.movie, user=self.user1).exists())
        self.assertTrue(Dislike.objects.filter(movie=self.movie, user=self.user1).exists())

    def test_pagination(self):
        for i in range(7):
            Movie.objects.create(title=f"Film {i}", rating=5)

        url = reverse('movie-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNotNone(response.data['next'])
        self.assertIn('count', response.data)

    def test_pagination_page_2(self):
        for i in range(10):
            Movie.objects.create(title=f"Film {i}", rating=5)

        url = reverse('movie-list') + '?page=2'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNotNone(response.data['previous'])

    def test_obtain_jwt_token(self):
        url = reverse('token_obtain_pair')
        data = {'username': 'user1', 'password': '123'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_refresh_jwt_token(self):
        refresh = RefreshToken.for_user(self.user1)
        url = reverse('token_refresh')
        data = {'refresh': str(refresh)}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)