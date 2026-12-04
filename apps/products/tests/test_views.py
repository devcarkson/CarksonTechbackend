"""
Tests for products app views.
"""
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestProductCategoryViewSet:
    """Tests for ProductCategoryViewSet."""

    def test_list_categories(self, api_client, product_category):
        """Test listing product categories."""
        url = reverse('productcategory-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'SaaS Products'

    def test_list_only_active_categories(self, api_client):
        """Test only active categories are listed."""
        from apps.products.models import ProductCategory
        ProductCategory.objects.create(name='Active', slug='active', description='d', icon='i', order=1, is_active=True)
        ProductCategory.objects.create(name='Inactive', slug='inactive', description='d', icon='i', order=2, is_active=False)
        url = reverse('productcategory-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Active'


@pytest.mark.django_db
class TestProductViewSet:
    """Tests for ProductViewSet."""

    def test_list_products(self, api_client, product):
        """Test listing products."""
        url = reverse('product-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'ProjectFlow'

    def test_list_only_active_products(self, api_client, product_category):
        """Test only active products are listed."""
        from apps.products.models import Product
        Product.objects.create(name='Active', slug='active', short_description='d', description='d', category=product_category, is_active=True, order=1)
        Product.objects.create(name='Inactive', slug='inactive', short_description='d', description='d', category=product_category, is_active=False, order=2)
        url = reverse('product-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + active
        names = [p['name'] for p in response.data]
        assert 'Active' in names
        assert 'Inactive' not in names

    def test_list_only_featured_products(self, api_client, product_category):
        """Test filtering featured products."""
        from apps.products.models import Product
        Product.objects.create(name='Featured', slug='featured', short_description='d', description='d', category=product_category, is_featured=True, is_active=True, order=1)
        Product.objects.create(name='Not Featured', slug='not-featured', short_description='d', description='d', category=product_category, is_featured=False, is_active=True, order=2)
        url = reverse('product-list')
        response = api_client.get(url, {'featured': 'true'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + featured
        featured_products = [p for p in response.data if p['is_featured']]
        assert len(featured_products) == 2

    def test_filter_by_category(self, api_client, product_category):
        """Test filtering products by category."""
        from apps.products.models import ProductCategory, Product
        other_category = ProductCategory.objects.create(name='Mobile', slug='mobile', description='d', icon='i', order=2, is_active=True)
        Product.objects.create(name='Mobile App', slug='mobile-app', short_description='d', description='d', category=other_category, is_active=True, order=1)
        url = reverse('product-list')
        response = api_client.get(url, {'category': 'saas-products'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['category']['slug'] == 'saas-products'

    def test_filter_by_status(self, api_client, product_category):
        """Test filtering products by status."""
        from apps.products.models import Product
        Product.objects.create(name='Beta Product', slug='beta', short_description='d', description='d', category=product_category, status='beta', is_active=True, order=1)
        Product.objects.create(name='Deprecated Product', slug='deprecated', short_description='d', description='d', category=product_category, status='deprecated', is_active=True, order=2)
        url = reverse('product-list')
        response = api_client.get(url, {'status': 'beta'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'beta'

    def test_retrieve_product(self, api_client, product):
        """Test retrieving product detail."""
        url = reverse('product-detail', kwargs={'pk': product.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'ProjectFlow'
        assert 'images' in response.data
        assert 'features_list' in response.data

    def test_search_products(self, api_client, product):
        """Test searching products."""
        url = reverse('product-list')
        response = api_client.get(url, {'search': 'ProjectFlow'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert 'ProjectFlow' in response.data[0]['name']