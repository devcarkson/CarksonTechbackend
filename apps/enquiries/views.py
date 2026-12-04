"""
Views for enquiries app.
"""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Enquiry, EnquiryResponse, NewsletterSubscriber
from .serializers import (
    EnquiryCreateSerializer, EnquiryListSerializer, EnquiryDetailSerializer,
    EnquiryResponseSerializer, EnquiryResponseCreateSerializer,
    NewsletterSubscriberSerializer
)


class EnquiryRateThrottle(AnonRateThrottle):
    """Rate limiting for public enquiry creation."""
    scope = 'enquiry'
    rate = '5/hour'  # 5 requests per hour per IP


class NewsletterRateThrottle(AnonRateThrottle):
    """Rate limiting for newsletter subscription."""
    scope = 'newsletter'
    rate = '10/hour'  # 10 requests per hour per IP


class EnquiryViewSet(viewsets.ModelViewSet):
    """ViewSet for Enquiry model."""

    queryset = Enquiry.objects.all().select_related('assigned_to')
    permission_classes = [permissions.AllowAny]  # Public can create, admin manages
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'enquiry_type', 'assigned_to']
    search_fields = ['name', 'email', 'company', 'subject', 'message']
    ordering_fields = ['created_at', 'updated_at', 'priority']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return EnquiryCreateSerializer
        elif self.action == 'list':
            return EnquiryListSerializer
        return EnquiryDetailSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

    def get_throttles(self):
        if self.action == 'create':
            return [EnquiryRateThrottle()]
        return super().get_throttles()

    def create(self, request, *args, **kwargs):
        """Create a new enquiry with rate limiting."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(
            {'detail': 'Enquiry submitted successfully. We will get back to you soon.'},
            status=status.HTTP_201_CREATED,
            headers=headers
        )


class EnquiryResponseViewSet(viewsets.ModelViewSet):
    """ViewSet for EnquiryResponse model (admin only)."""

    queryset = EnquiryResponse.objects.all().select_related('enquiry', 'responder')
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['enquiry', 'is_internal', 'responder']
    search_fields = ['message', 'enquiry__subject']
    ordering_fields = ['created_at']
    ordering = ['created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return EnquiryResponseCreateSerializer
        return EnquiryResponseSerializer


class NewsletterSubscriberViewSet(viewsets.ModelViewSet):
    """ViewSet for NewsletterSubscriber model."""

    queryset = NewsletterSubscriber.objects.all()
    serializer_class = NewsletterSubscriberSerializer
    permission_classes = [permissions.AllowAny]  # Public can subscribe
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['email', 'name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_throttles(self):
        if self.action == 'create':
            return [NewsletterRateThrottle()]
        return super().get_throttles()

    def get_permissions(self):
        if self.action in ['create']:
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def unsubscribe(self, request, pk=None):
        """Manually unsubscribe a subscriber."""
        subscriber = self.get_object()
        subscriber.is_active = False
        subscriber.unsubscribed_at = timezone.now()
        subscriber.save()
        return Response({'detail': 'Subscriber unsubscribed.'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def resubscribe(self, request, pk=None):
        """Resubscribe an unsubscribed user."""
        subscriber = self.get_object()
        subscriber.is_active = True
        subscriber.unsubscribed_at = None
        subscriber.confirmed_at = timezone.now()
        subscriber.save()
        return Response({'detail': 'Subscriber resubscribed.'})


# Import timezone for the actions
from django.utils import timezone