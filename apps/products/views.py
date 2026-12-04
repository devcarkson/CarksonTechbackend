"""
Views for products app.
"""

from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import ProductCategory, Product
from .serializers import ProductCategorySerializer, ProductListSerializer, ProductDetailSerializer


class ProductCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for ProductCategory - read-only public access."""

    queryset = ProductCategory.objects.filter(is_active=True)
    serializer_class = ProductCategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    ordering = ['order', 'name']


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Product - read-only public access."""

    lookup_field = 'slug'
    queryset = Product.objects.filter(is_active=True).select_related('category').prefetch_related('images')
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'status', 'is_featured']
    search_fields = ['name', 'short_description', 'description', 'features']
    ordering_fields = ['order', 'name', 'created_at']
    ordering = ['-is_featured', 'order', 'name']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        return ProductDetailSerializer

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
        # Filter by status
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset