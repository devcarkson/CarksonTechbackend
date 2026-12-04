"""
URL configuration for portfolio app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ProjectCategoryViewSet, ProjectViewSet, IndustryViewSet

router = DefaultRouter()
router.register(r'categories', ProjectCategoryViewSet, basename='project-category')
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'industries', IndustryViewSet, basename='industry')

urlpatterns = [
    path('', include(router.urls)),
]