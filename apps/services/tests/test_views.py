"""
Tests for services app views.
"""
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestServiceCategoryViewSet:
    """Tests for ServiceCategoryViewSet."""

    def test_list_categories(self, api_client, service_category):
        """Test listing service categories."""
        url = reverse('servicecategory-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Development'

    def test_list_only_active_categories(self, api_client):
        """Test only active categories are listed."""
        from apps.services.models import ServiceCategory
        ServiceCategory.objects.create(name='Active', slug='active', description='d', icon='i', color='#fff', order=1, is_active=True)
        ServiceCategory.objects.create(name='Inactive', slug='inactive', description='d', icon='i', color='#fff', order=2, is_active=False)
        url = reverse('servicecategory-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Active'


@pytest.mark.django_db
class TestServiceViewSet:
    """Tests for ServiceViewSet."""

    def test_list_services(self, api_client, service):
        """Test listing services."""
        url = reverse('service-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Custom Software Development'

    def test_list_only_active_services(self, api_client, service_category):
        """Test only active services are listed."""
        from apps.services.models import Service
        Service.objects.create(name='Active', slug='active', short_description='d', description='d', category=service_category, is_active=True, order=1)
        Service.objects.create(name='Inactive', slug='inactive', short_description='d', description='d', category=service_category, is_active=False, order=2)
        url = reverse('service-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + active
        names = [s['name'] for s in response.data]
        assert 'Active' in names
        assert 'Inactive' not in names

    def test_list_only_featured_services(self, api_client, service_category):
        """Test filtering featured services."""
        from apps.services.models import Service
        Service.objects.create(name='Featured', slug='featured', short_description='d', description='d', category=service_category, is_featured=True, is_active=True, order=1)
        Service.objects.create(name='Not Featured', slug='not-featured', short_description='d', description='d', category=service_category, is_featured=False, is_active=True, order=2)
        url = reverse('service-list')
        response = api_client.get(url, {'featured': 'true'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + featured
        featured_services = [s for s in response.data if s['is_featured']]
        assert len(featured_services) == 2

    def test_filter_by_category(self, api_client, service_category):
        """Test filtering services by category."""
        from apps.services.models import ServiceCategory, Service
        other_category = ServiceCategory.objects.create(name='Design', slug='design', description='d', icon='i', color='#fff', order=2, is_active=True)
        Service.objects.create(name='Design Service', slug='design-service', short_description='d', description='d', category=other_category, is_active=True, order=1)
        url = reverse('service-list')
        response = api_client.get(url, {'category': 'development'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['category']['slug'] == 'development'

    def test_retrieve_service(self, api_client, service):
        """Test retrieving service detail."""
        url = reverse('service-detail', kwargs={'pk': service.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Custom Software Development'
        assert 'features_list' in response.data
        assert 'capabilities_list' in response.data

    def test_search_services(self, api_client, service):
        """Test searching services."""
        url = reverse('service-list')
        response = api_client.get(url, {'search': 'Custom'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert 'Custom' in response.data[0]['name']

    def test_ordering_services(self, api_client, service_category):
        """Test ordering services."""
        from apps.services.models import Service
        Service.objects.create(name='A Service', slug='a-service', short_description='d', description='d', category=service_category, is_active=True, order=2)
        Service.objects.create(name='B Service', slug='b-service', short_description='d', description='d', category=service_category, is_active=True, order=1)
        url = reverse('service-list')
        response = api_client.get(url, {'ordering': 'order'})
        assert response.status_code == status.HTTP_200_OK
        assert response.data[0]['name'] == 'B Service'
        assert response.data[1]['name'] == 'Custom Software Development'
        assert response.data[2]['name'] == 'A Service'