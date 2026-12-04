"""
Views for services app.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Service, ServiceCategory
from .serializers import ServiceListSerializer, ServiceDetailSerializer, ServiceCategorySerializer


class ServiceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for ServiceCategory - read-only public access."""

    queryset = ServiceCategory.objects.filter(is_active=True)
    serializer_class = ServiceCategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    ordering = ['order', 'name']


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Service - read-only public access."""

    lookup_field = 'slug'
    queryset = Service.objects.filter(is_active=True).select_related('category')
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'is_featured']
    search_fields = ['name', 'short_description', 'full_description']
    ordering_fields = ['order', 'name', 'created_at']
    ordering = ['order', 'name']

    def get_serializer_class(self):
        if self.action == 'list':
            return ServiceListSerializer
        return ServiceDetailSerializer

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
        return queryset

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured services."""
        services = self.get_queryset().filter(is_featured=True)
        page = self.paginate_queryset(services)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(services, many=True)
        return Response(serializer.data)