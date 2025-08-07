from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view
from django.db.models import F
from django.db import transaction

from .models import Post, SubPost, Like
from .serializers import PostSerializer, SubPostSerializer

@extend_schema_view(
    list=extend_schema(tags=['Posts'], summary="Список постов"),
    retrieve=extend_schema(tags=['Posts'], summary="Детали поста"),
    create=extend_schema(tags=['Posts'], summary="Создать пост"),
    update=extend_schema(tags=['Posts'], summary="Обновить пост"),
    partial_update=extend_schema(tags=['Posts'], summary="Частично обновить пост"),
    destroy=extend_schema(tags=['Posts'], summary="Удалить пост"),
    like=extend_schema(
        tags=['Posts'],
        summary="Поставить или убрать лайк",
        description="Тоггл лайка текущего пользователя по посту"
    ),
    view=extend_schema(
        tags=['Posts'],
        summary="Увеличить счетчик просмотров",
        description="Атомарно увеличить views_count"
    ),
)
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by('-created_at')
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticatedOrReadOnly])
    def like(self, request, pk=None):
        post = self.get_object()
        user = request.user
        if not user.is_authenticated:
            return Response({'detail': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        liked = Like.objects.filter(user=user, post=post).first()
        if liked:
            liked.delete()
            post.likes_count = F('likes_count') - 1
            post.save(update_fields=['likes_count'])
            return Response({'liked': False})
        else:
            Like.objects.create(user=user, post=post)
            post.likes_count = F('likes_count') + 1
            post.save(update_fields=['likes_count'])
            return Response({'liked': True})

    @action(detail=True, methods=['get'])
    def view(self, request, pk=None):
        post = self.get_object()
        with transaction.atomic():
            post.views_count = F('views_count') + 1
            post.save(update_fields=['views_count'])
        post.refresh_from_db()
        return Response({'views_count': post.views_count})


@extend_schema_view(
    list=extend_schema(tags=['SubPosts'], summary="Список под-постов"),
    retrieve=extend_schema(tags=['SubPosts'], summary="Детали под-поста"),
    create=extend_schema(tags=['SubPosts'], summary="Создать под-пост"),
    update=extend_schema(tags=['SubPosts'], summary="Обновить под-пост"),
    partial_update=extend_schema(tags=['SubPosts'], summary="Частично обновить под-пост"),
    destroy=extend_schema(tags=['SubPosts'], summary="Удалить под-пост"),
)
class SubPostViewSet(viewsets.ModelViewSet):
    queryset = SubPost.objects.all().order_by('-created_at')
    serializer_class = SubPostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
