"""
Tests for portfolio app views.
"""
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestProjectCategoryViewSet:
    """Tests for ProjectCategoryViewSet."""

    def test_list_categories(self, api_client, project_category):
        """Test listing project categories."""
        url = reverse('projectcategory-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Web Applications'

    def test_list_only_active_categories(self, api_client):
        """Test only active categories are listed."""
        from apps.portfolio.models import ProjectCategory
        ProjectCategory.objects.create(name='Active', slug='active', description='d', icon='i', color='#fff', order=1, is_active=True)
        ProjectCategory.objects.create(name='Inactive', slug='inactive', description='d', icon='i', color='#fff', order=2, is_active=False)
        url = reverse('projectcategory-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Active'


@pytest.mark.django_db
class TestProjectViewSet:
    """Tests for ProjectViewSet."""

    def test_list_projects(self, api_client, project):
        """Test listing projects."""
        url = reverse('project-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['title'] == 'E-commerce Platform'

    def test_list_only_active_projects(self, api_client, project_category):
        """Test only active projects are listed."""
        from apps.portfolio.models import Project
        Project.objects.create(title='Active', slug='active', short_description='d', description='d', category=project_category, is_active=True, order=1)
        Project.objects.create(title='Inactive', slug='inactive', short_description='d', description='d', category=project_category, is_active=False, order=2)
        url = reverse('project-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + active
        titles = [p['title'] for p in response.data]
        assert 'Active' in titles
        assert 'Inactive' not in titles

    def test_list_only_featured_projects(self, api_client, project_category):
        """Test filtering featured projects."""
        from apps.portfolio.models import Project
        Project.objects.create(title='Featured', slug='featured', short_description='d', description='d', category=project_category, is_featured=True, is_active=True, order=1)
        Project.objects.create(title='Not Featured', slug='not-featured', short_description='d', description='d', category=project_category, is_featured=False, is_active=True, order=2)
        url = reverse('project-list')
        response = api_client.get(url, {'featured': 'true'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + featured
        featured_projects = [p for p in response.data if p['is_featured']]
        assert len(featured_projects) == 2

    def test_filter_by_category(self, api_client, project_category):
        """Test filtering projects by category."""
        from apps.portfolio.models import ProjectCategory, Project
        other_category = ProjectCategory.objects.create(name='Mobile', slug='mobile', description='d', icon='i', color='#fff', order=2, is_active=True)
        Project.objects.create(title='Mobile App', slug='mobile-app', short_description='d', description='d', category=other_category, is_active=True, order=1)
        url = reverse('project-list')
        response = api_client.get(url, {'category': 'web-applications'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['category']['slug'] == 'web-applications'

    def test_retrieve_project(self, api_client, project):
        """Test retrieving project detail."""
        url = reverse('project-detail', kwargs={'pk': project.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == 'E-commerce Platform'
        assert 'images' in response.data

    def test_search_projects(self, api_client, project):
        """Test searching projects."""
        url = reverse('project-list')
        response = api_client.get(url, {'search': 'E-commerce'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert 'E-commerce' in response.data[0]['title']


@pytest.mark.django_db
class TestIndustryViewSet:
    """Tests for IndustryViewSet."""

    def test_list_industries(self, api_client):
        """Test listing industries."""
        from apps.portfolio.models import Industry
        Industry.objects.create(name='Healthcare', slug='healthcare', description='d', icon='i', color='#fff', order=1, is_active=True)
        Industry.objects.create(name='FinTech', slug='fintech', description='d', icon='i', color='#fff', order=2, is_active=True)
        url = reverse('industry-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_list_only_active_industries(self, api_client):
        """Test only active industries are listed."""
        from apps.portfolio.models import Industry
        Industry.objects.create(name='Active', slug='active', description='d', icon='i', color='#fff', order=1, is_active=True)
        Industry.objects.create(name='Inactive', slug='inactive', description='d', icon='i', color='#fff', order=2, is_active=False)
        url = reverse('industry-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Active'

    def test_retrieve_industry(self, api_client):
        """Test retrieving industry detail."""
        from apps.portfolio.models import Industry
        industry = Industry.objects.create(name='Healthcare', slug='healthcare', description='d', icon='i', color='#fff', order=1, is_active=True)
        url = reverse('industry-detail', kwargs={'pk': industry.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Healthcare'
        assert 'case_studies' in response.data