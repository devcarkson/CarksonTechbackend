"""
URL configuration for services app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ServiceViewSet, ServiceCategoryViewSet

router = DefaultRouter()
router.register(r'', ServiceViewSet, basename='service')
router.register(r'categories', ServiceCategoryViewSet, basename='service-category')

urlpatterns = [
    path('', include(router.urls)),
]