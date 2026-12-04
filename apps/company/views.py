"""
Views for company app.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import CompanyInfo, TeamMember, Value, Testimonial
from .serializers import CompanyInfoSerializer, TeamMemberSerializer, ValueSerializer, TestimonialSerializer


class CompanyInfoViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for CompanyInfo - read-only public access."""

    queryset = CompanyInfo.objects.all()
    serializer_class = CompanyInfoSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        # Return only the singleton instance
        return CompanyInfo.objects.all()[:1]

    def list(self, request, *args, **kwargs):
        """Return the singleton company info instance."""
        instance = CompanyInfo.get_instance()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def singleton(self, request):
        """Get the singleton company info instance."""
        instance = CompanyInfo.get_instance()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class TeamMemberViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for TeamMember - read-only public access."""

    queryset = TeamMember.objects.filter(is_active=True)
    serializer_class = TeamMemberSerializer
    permission_classes = [permissions.AllowAny]
    ordering = ['order', 'name']


class ValueViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Value - read-only public access."""

    queryset = Value.objects.filter(is_active=True)
    serializer_class = ValueSerializer
    permission_classes = [permissions.AllowAny]
    ordering = ['order', 'title']


class TestimonialViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Testimonial - read-only public access."""

    queryset = Testimonial.objects.filter(is_active=True)
    serializer_class = TestimonialSerializer
    permission_classes = [permissions.AllowAny]
    ordering = ['-is_featured', 'order', '-created_at']

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured testimonials."""
        featured = self.get_queryset().filter(is_featured=True)
        page = self.paginate_queryset(featured)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(featured, many=True)
        return Response(serializer.data)