from django.urls import path
from .views import (
    MovieListCreateView,
    MovieDetailView,
    CommentListCreateView,
    LikeCreateView,
    DislikeCreateView)

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,)

urlpatterns = [
    path('movies/', MovieListCreateView.as_view(), name='movie-list'),
    path('movies/<int:pk>/', MovieDetailView.as_view(), name='movie-detail'),
    path('movies/<int:movie_pk>/comments/', CommentListCreateView.as_view(), name='movie-comments-list'),
    path('movies/<int:movie_pk>/likes/', LikeCreateView.as_view(), name='movie-likes'),
    path('movies/<int:movie_pk>/dislikes/', DislikeCreateView.as_view(), name='movie-dislikes'),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]








