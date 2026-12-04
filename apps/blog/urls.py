"""
URL configuration for blog app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet, TagViewSet, ArticleViewSet, CommentViewSet,
    AdminCategoryViewSet, AdminTagViewSet, AdminArticleViewSet, AdminCommentViewSet
)

# Public API router
router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'comments', CommentViewSet, basename='comment')

# Admin API router
admin_router = DefaultRouter()
admin_router.register(r'categories', AdminCategoryViewSet, basename='admin-category')
admin_router.register(r'tags', AdminTagViewSet, basename='admin-tag')
admin_router.register(r'articles', AdminArticleViewSet, basename='admin-article')
admin_router.register(r'comments', AdminCommentViewSet, basename='admin-comment')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/', include(admin_router.urls)),
]