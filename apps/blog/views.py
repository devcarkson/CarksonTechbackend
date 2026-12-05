"""
Views for blog app.
"""

from django.db import models
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Category, Tag, Article, ArticleImage, Comment
from .serializers import (
    CategorySerializer, TagSerializer,
    ArticleListSerializer, ArticleDetailSerializer,
    CommentSerializer, CommentCreateSerializer
)


class CommentRateThrottle(AnonRateThrottle):
    """Rate limiting for comment creation."""
    scope = 'comment'
    rate = '10/hour'  # 10 comments per hour per IP


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Category - read-only public access."""

    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    ordering = ['order', 'name']
    lookup_field = 'slug'


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Tag - read-only public access."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    ordering = ['name']
    lookup_field = 'slug'


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Article - read-only public access."""

    queryset = Article.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags', 'images')
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'tags', 'is_featured', 'author']
    search_fields = ['title', 'excerpt', 'content']
    ordering_fields = ['published_at', 'views_count', 'created_at']
    ordering = ['-published_at']
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleListSerializer
        return ArticleDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        # Filter by featured if requested
        featured = self.request.query_params.get('featured')
        if featured is not None:
            queryset = queryset.filter(is_featured=featured.lower() == 'true')
        # Filter by category slug
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        # Filter by tag slug
        tag_slug = self.request.query_params.get('tag')
        if tag_slug:
            queryset = queryset.filter(tags__slug=tag_slug)
        # Filter by author
        author = self.request.query_params.get('author')
        if author:
            queryset = queryset.filter(author__id=author)
        return queryset

    def retrieve(self, request, *args, **kwargs):
        """Increment view count on retrieve."""
        instance = self.get_object()
        # Increment view count
        Article.objects.filter(pk=instance.pk).update(views_count=models.F('views_count') + 1)
        instance.refresh_from_db()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured articles."""
        articles = self.get_queryset().filter(is_featured=True)[:5]
        page = self.paginate_queryset(articles)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get latest articles."""
        articles = self.get_queryset()[:10]
        page = self.paginate_queryset(articles)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def related(self, request, slug=None):
        """Get related articles based on category and tags."""
        article = self.get_object()
        
        # Get articles with same category or tags, excluding current article
        related = self.get_queryset().exclude(pk=article.pk)
        
        # Filter by category if exists
        if article.category:
            related = related.filter(category=article.category)
        
        # Also filter by tags if category filter doesn't return enough
        if article.tags.exists():
            tag_ids = article.tags.values_list('id', flat=True)
            related = related.filter(tags__in=tag_ids).distinct()
        
        # Limit to 6 articles
        related = related[:6]
        
        page = self.paginate_queryset(related)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(related, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet for Comment model."""

    queryset = Comment.objects.filter(status='approved').select_related('article', 'parent')
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['article', 'parent']
    search_fields = ['name', 'email', 'content']
    ordering_fields = ['created_at']
    ordering = ['created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return CommentCreateSerializer
        return CommentSerializer

    def get_throttles(self):
        if self.action == 'create':
            return [CommentRateThrottle()]
        return super().get_throttles()

    def get_queryset(self):
        queryset = super().get_queryset()
        # Only show top-level comments for list view
        if self.action == 'list':
            queryset = queryset.filter(parent__isnull=True)
        return queryset

    def create(self, request, *args, **kwargs):
        """Create a new comment with rate limiting."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(
            {'detail': 'Comment submitted for moderation.'},
            status=status.HTTP_201_CREATED,
            headers=headers
        )


# Admin-only ViewSets for full CRUD
class AdminCategoryViewSet(viewsets.ModelViewSet):
    """Admin ViewSet for Category."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'slug']
    ordering = ['order', 'name']
    lookup_field = 'slug'


class AdminTagViewSet(viewsets.ModelViewSet):
    """Admin ViewSet for Tag."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'slug']
    ordering = ['name']
    lookup_field = 'slug'


class AdminArticleViewSet(viewsets.ModelViewSet):
    """Admin ViewSet for Article with full CRUD."""

    queryset = Article.objects.all().select_related('author', 'category').prefetch_related('tags', 'images')
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'is_featured', 'category', 'tags', 'author']
    search_fields = ['title', 'slug', 'excerpt', 'content']
    ordering_fields = ['published_at', 'views_count', 'created_at']
    ordering = ['-published_at', '-created_at']
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleListSerializer
        return ArticleDetailSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.status != 'published' and serializer.validated_data.get('status') == 'published':
            serializer.save(published_at=timezone.now())
        else:
            serializer.save()


class AdminCommentViewSet(viewsets.ModelViewSet):
    """Admin ViewSet for Comment."""

    queryset = Comment.objects.all().select_related('article', 'parent')
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'article', 'parent']
    search_fields = ['name', 'email', 'content', 'article__title']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        comment = self.get_object()
        comment.status = 'approved'
        comment.save()
        return Response({'detail': 'Comment approved.'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        comment = self.get_object()
        comment.status = 'rejected'
        comment.save()
        return Response({'detail': 'Comment rejected.'})

    @action(detail=True, methods=['post'])
    def mark_spam(self, request, pk=None):
        comment = self.get_object()
        comment.status = 'spam'
        comment.save()
        return Response({'detail': 'Comment marked as spam.'})


# Import models for F expression
from django.db import models