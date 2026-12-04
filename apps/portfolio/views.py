"""
Views for portfolio app.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import ProjectCategory, Project, Industry
from .serializers import (
    ProjectCategorySerializer,
    ProjectListSerializer,
    ProjectDetailSerializer,
    IndustryListSerializer,
    IndustryDetailSerializer,
)


class ProjectCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for ProjectCategory - read-only public access."""

    queryset = ProjectCategory.objects.filter(is_active=True)
    serializer_class = ProjectCategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    ordering = ['order', 'name']


class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Project - read-only public access."""

    lookup_field = 'slug'
    queryset = Project.objects.filter(is_active=True).select_related('category').prefetch_related('images')
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'is_featured']
    search_fields = ['name', 'short_description', 'description', 'technologies']
    ordering_fields = ['order', 'name', 'completion_date', 'created_at']
    ordering = ['-is_featured', 'order', '-completion_date', 'name']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProjectListSerializer
        return ProjectDetailSerializer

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
        """Get featured projects."""
        projects = self.get_queryset().filter(is_featured=True)
        page = self.paginate_queryset(projects)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(projects, many=True)
        return Response(serializer.data)


class IndustryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Industry - read-only public access."""

    lookup_field = 'slug'
    queryset = Industry.objects.filter(is_active=True).prefetch_related('case_studies')
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'short_description', 'full_description']
    ordering_fields = ['order', 'name', 'created_at']
    ordering = ['-is_featured', 'order', 'name']

    def get_serializer_class(self):
        if self.action == 'list':
            return IndustryListSerializer
        return IndustryDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        # Filter by featured if requested
        featured = self.request.query_params.get('featured')
        if featured is not None:
            queryset = queryset.filter(is_featured=featured.lower() == 'true')
        return queryset

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured industries."""
        industries = self.get_queryset().filter(is_featured=True)
        page = self.paginate_queryset(industries)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(industries, many=True)
        return Response(serializer.data)