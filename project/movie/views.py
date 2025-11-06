from rest_framework import generics, status, serializers, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from django.core.mail import send_mail
from django.conf import settings
from .models import Movie, Comment, Like, Dislike
from .serializers import MovieSerializer, CommentSerializer



class MovieRateThrottle(UserRateThrottle):
    rate = '10/minute'


class MovieAnonRateThrottle(AnonRateThrottle):
    rate = '5/minute'



class StandardPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100



class EmptySerializer(serializers.Serializer):
    pass



class MovieListCreateView(generics.ListCreateAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['rating']
    search_fields = ['title', 'description']
    ordering_fields = ['rating', 'views', 'created_at']
    ordering = ['-created_at']
    throttle_classes = [MovieAnonRateThrottle, MovieRateThrottle]

    def get_permissions(self):
        return [AllowAny()] if self.request.method == 'GET' else [IsAuthenticated()]

    def perform_create(self, serializer):
        movie = serializer.save()
        recipient_email = self.request.data.get('email', 'admin@example.com')

        send_mail(
            subject=f"Yangi film: {movie.title}",
            message=f"Rating: {movie.rating}/10\n\nFilm qo'shildi!",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[recipient_email],
            fail_silently=True
        )



class MovieDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer

    def get_permissions(self):
        return [AllowAny()] if self.request.method == 'GET' else [IsAuthenticated()]


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        movie_pk = self.kwargs['movie_pk']
        return Comment.objects.filter(movie_id=movie_pk)

    def perform_create(self, serializer):
        movie_pk = self.kwargs['movie_pk']
        try:
            movie = Movie.objects.get(pk=movie_pk)
        except Movie.DoesNotExist:
            raise serializers.ValidationError("Film topilmadi")
        serializer.save(user=self.request.user, movie=movie)



class LikeCreateView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EmptySerializer

    def post(self, request, movie_pk):
        try:
            movie = Movie.objects.get(pk=movie_pk)
        except Movie.DoesNotExist:
            return Response({"detail": "Film topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        user = request.user

        if Like.objects.filter(movie=movie, user=user).exists():
            return Response({"detail": "Allaqachon like qo'ygansiz"}, status=status.HTTP_400_BAD_REQUEST)

        Dislike.objects.filter(movie=movie, user=user).delete()
        Like.objects.create(movie=movie, user=user)
        return Response({"detail": "Like qo'yildi!"}, status=status.HTTP_201_CREATED)



class DislikeCreateView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EmptySerializer

    def post(self, request, movie_pk):
        try:
            movie = Movie.objects.get(pk=movie_pk)
        except Movie.DoesNotExist:
            return Response({"detail": "Film topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        user = request.user

        if Dislike.objects.filter(movie=movie, user=user).exists():
            return Response({"detail": "Allaqachon dislike qo'ygansiz"}, status=status.HTTP_400_BAD_REQUEST)

        Like.objects.filter(movie=movie, user=user).delete()
        Dislike.objects.create(movie=movie, user=user)
        return Response({"detail": "Dislike qo'yildi!"}, status=status.HTTP_201_CREATED)