"""
Tests for products app serializers.
"""
import pytest

from apps.products.serializers import (
    ProductCategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ProductImageSerializer,
)


@pytest.mark.django_db
class TestProductCategorySerializer:
    """Tests for ProductCategorySerializer."""

    def test_serialize_category(self, product_category):
        """Test serializing product category."""
        serializer = ProductCategorySerializer(product_category)
        data = serializer.data
        assert data['name'] == 'SaaS Products'
        assert data['slug'] == 'saas-products'
        assert data['icon'] == 'cloud'
        assert data['products_count'] == 0


@pytest.mark.django_db
class TestProductListSerializer:
    """Tests for ProductListSerializer."""

    def test_serialize_product_list(self, product):
        """Test serializing product list view."""
        serializer = ProductListSerializer(product)
        data = serializer.data
        assert data['name'] == 'ProjectFlow'
        assert data['slug'] == 'projectflow'
        assert data['short_description'] == 'Project management for modern teams.'
        assert data['status'] == 'active'
        assert data['is_featured'] is True
        assert data['pricing'] == 'Starting at £10/user/month'
        assert 'category' in data
        assert data['category']['name'] == 'SaaS Products'


@pytest.mark.django_db
class TestProductDetailSerializer:
    """Tests for ProductDetailSerializer."""

    def test_serialize_product_detail(self, product):
        """Test serializing product detail view."""
        serializer = ProductDetailSerializer(product)
        data = serializer.data
        assert data['name'] == 'ProjectFlow'
        assert data['description'] == 'A comprehensive project management tool.'
        assert data['features_list'] == ['Task management', 'Team collaboration', 'Time tracking', 'Reporting']
        assert data['pricing'] == 'Starting at £10/user/month'
        assert data['website_url'] == 'https://projectflow.example.com'
        assert data['documentation_url'] == 'https://docs.projectflow.example.com'
        assert 'category' in data
        assert 'images' in data


@pytest.mark.django_db
class TestProductImageSerializer:
    """Tests for ProductImageSerializer."""

    def test_serialize_product_image(self, product):
        """Test serializing product image."""
        from apps.products.models import ProductImage
        image = ProductImage.objects.create(
            product=product,
            caption='Dashboard',
            alt_text='Dashboard screenshot',
            order=1,
        )
        serializer = ProductImageSerializer(image)
        assert serializer.data['caption'] == 'Dashboard'
        assert serializer.data['alt_text'] == 'Dashboard screenshot'