"""
URL configuration for enquiries app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import EnquiryViewSet, EnquiryResponseViewSet, NewsletterSubscriberViewSet

router = DefaultRouter()
router.register(r'enquiries', EnquiryViewSet, basename='enquiry')
router.register(r'enquiry-responses', EnquiryResponseViewSet, basename='enquiry-response')
router.register(r'newsletter', NewsletterSubscriberViewSet, basename='newsletter-subscriber')

urlpatterns = [
    path('', include(router.urls)),
]