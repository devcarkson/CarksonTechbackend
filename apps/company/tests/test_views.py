"""
Tests for company app views.
"""
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestCompanyInfoViewSet:
    """Tests for CompanyInfoViewSet."""

    def test_list_company_info(self, api_client, company_info):
        """Test listing company info."""
        url = reverse('companyinfo-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'CarksonTech'

    def test_retrieve_company_info(self, api_client, company_info):
        """Test retrieving company info."""
        url = reverse('companyinfo-detail', kwargs={'pk': company_info.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'CarksonTech'

    def test_create_not_allowed(self, api_client, company_info):
        """Test creating company info is not allowed (singleton)."""
        url = reverse('companyinfo-list')
        data = {'name': 'New Company', 'tagline': 'Tagline', 'description': 'Desc', 'mission': 'Mission', 'vision': 'Vision', 'founded_year': 2021}
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_update_not_allowed(self, api_client, company_info):
        """Test updating company info is not allowed via public API."""
        url = reverse('companyinfo-detail', kwargs={'pk': company_info.pk})
        response = api_client.patch(url, {'name': 'Updated'}, format='json')
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


@pytest.mark.django_db
class TestTeamMemberViewSet:
    """Tests for TeamMemberViewSet."""

    def test_list_team_members(self, api_client, team_member):
        """Test listing team members."""
        url = reverse('teammember-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'John Doe'

    def test_list_only_active_members(self, api_client, company_info):
        """Test only active members are listed."""
        TeamMember.objects.create(company=company_info, name='Active', role='Role', order=1, is_active=True)
        TeamMember.objects.create(company=company_info, name='Inactive', role='Role', order=2, is_active=False)
        url = reverse('teammember-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + active
        names = [m['name'] for m in response.data]
        assert 'Active' in names
        assert 'Inactive' not in names

    def test_retrieve_team_member(self, api_client, team_member):
        """Test retrieving team member."""
        url = reverse('teammember-detail', kwargs={'pk': team_member.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'John Doe'


@pytest.mark.django_db
class TestValueViewSet:
    """Tests for ValueViewSet."""

    def test_list_values(self, api_client, company_info):
        """Test listing values."""
        from apps.company.models import Value
        Value.objects.create(company=company_info, title='Innovation', description='Desc', icon='icon', order=1)
        Value.objects.create(company=company_info, title='Quality', description='Desc', icon='icon', order=2)
        url = reverse('value-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2


@pytest.mark.django_db
class TestTestimonialViewSet:
    """Tests for TestimonialViewSet."""

    def test_list_testimonials(self, api_client, company_info):
        """Test listing testimonials."""
        from apps.company.models import Testimonial
        Testimonial.objects.create(company=company_info, client_name='Client 1', client_role='Role', client_company='Co', content='Good', rating=5, order=1)
        Testimonial.objects.create(company=company_info, client_name='Client 2', client_role='Role', client_company='Co', content='Good', rating=4, order=2)
        url = reverse('testimonial-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_list_only_featured(self, api_client, company_info):
        """Test filtering featured testimonials."""
        from apps.company.models import Testimonial
        Testimonial.objects.create(company=company_info, client_name='Featured', client_role='Role', client_company='Co', content='Good', rating=5, is_featured=True, order=1)
        Testimonial.objects.create(company=company_info, client_name='Not Featured', client_role='Role', client_company='Co', content='Good', rating=4, is_featured=False, order=2)
        url = reverse('testimonial-list')
        response = api_client.get(url, {'featured': 'true'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['is_featured'] is True