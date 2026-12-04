"""
Tests for products app models.
"""
import pytest
from django.db import IntegrityError

from apps.products.models import ProductCategory, Product, ProductImage


@pytest.mark.django_db
class TestProductCategoryModel:
    """Tests for the ProductCategory model."""

    def test_create_product_category(self):
        """Test creating a product category."""
        category = ProductCategory.objects.create(
            name='SaaS Products',
            slug='saas-products',
            description='Software as a Service products',
            icon='cloud',
            order=1,
            is_active=True,
        )
        assert category.name == 'SaaS Products'
        assert category.slug == 'saas-products'
        assert str(category) == 'SaaS Products'

    def test_category_slug_auto_generation(self):
        """Test slug is auto-generated from name."""
        category = ProductCategory.objects.create(
            name='Mobile Apps',
            description='Mobile applications',
        )
        assert category.slug == 'mobile-apps'

    def test_category_ordering(self):
        """Test categories ordered by order field."""
        ProductCategory.objects.create(name='A', order=2)
        ProductCategory.objects.create(name='B', order=1)
        categories = list(ProductCategory.objects.all())
        assert categories[0].name == 'B'
        assert categories[1].name == 'A'


@pytest.mark.django_db
class TestProductModel:
    """Tests for the Product model."""

    def test_create_product(self, product_category):
        """Test creating a product."""
        product = Product.objects.create(
            name='ProjectFlow',
            slug='projectflow',
            category=product_category,
            short_description='Project management for modern teams.',
            description='A comprehensive project management tool.',
            features='Task management\nTeam collaboration\nTime tracking\nReporting',
            pricing='Starting at £10/user/month',
            status='active',
            is_featured=True,
            is_active=True,
            order=1,
            website_url='https://projectflow.example.com',
            documentation_url='https://docs.projectflow.example.com',
            meta_title='ProjectFlow | CarksonTech Products',
            meta_description='Project management software for teams.',
        )
        assert product.name == 'ProjectFlow'
        assert product.status == 'active'
        assert product.is_featured is True
        assert str(product) == 'ProjectFlow'

    def test_product_slug_auto_generation(self, product_category):
        """Test slug is auto-generated from name."""
        product = Product.objects.create(
            name='New Product',
            short_description='Short desc',
            description='Description',
            category=product_category,
        )
        assert product.slug == 'new-product'

    def test_get_features_list(self, product):
        """Test get_features_list method."""
        features = product.get_features_list()
        assert features == ['Task management', 'Team collaboration', 'Time tracking', 'Reporting']

    def test_product_ordering(self, product_category):
        """Test products ordered by order field."""
        Product.objects.create(name='A', slug='a', short_description='d', description='d', category=product_category, order=2)
        Product.objects.create(name='B', slug='b', short_description='d', description='d', category=product_category, order=1)
        products = list(Product.objects.all())
        assert products[0].name == 'B'
        assert products[1].name == 'A'


@pytest.mark.django_db
class TestProductImageModel:
    """Tests for the ProductImage model."""

    def test_create_product_image(self, product):
        """Test creating a product image."""
        image = ProductImage.objects.create(
            product=product,
            caption='Dashboard',
            alt_text='Dashboard screenshot',
            order=1,
        )
        assert image.product == product
        assert image.caption == 'Dashboard'
        assert str(image) == 'ProjectFlow - Image 1'

    def test_image_ordering(self, product):
        """Test images ordered by order field."""
        ProductImage.objects.create(product=product, caption='A', order=2)
        ProductImage.objects.create(product=product, caption='B', order=1)
        images = list(ProductImage.objects.all())
        assert images[0].caption == 'B'
        assert images[1].caption == 'A'