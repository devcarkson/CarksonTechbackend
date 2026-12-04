"""
URL configuration for company app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import CompanyInfoViewSet, TeamMemberViewSet, ValueViewSet, TestimonialViewSet

router = DefaultRouter()
router.register(r'info', CompanyInfoViewSet, basename='company-info')
router.register(r'team', TeamMemberViewSet, basename='team-member')
router.register(r'values', ValueViewSet, basename='value')
router.register(r'testimonials', TestimonialViewSet, basename='testimonial')

urlpatterns = [
    path('', include(router.urls)),
]