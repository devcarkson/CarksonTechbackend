"""
Tests for company app serializers.
"""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.company.serializers import (
    CompanyInfoSerializer,
    TeamMemberSerializer,
    ValueSerializer,
    TestimonialSerializer,
)


@pytest.mark.django_db
class TestCompanyInfoSerializer:
    """Tests for CompanyInfoSerializer."""

    def test_serialize_company_info(self, company_info):
        """Test serializing company info."""
        serializer = CompanyInfoSerializer(company_info)
        data = serializer.data
        assert data['name'] == 'CarksonTech'
        assert data['tagline'] == 'Technology Solutions for a Digital World'
        assert data['whatsapp_url'] == 'https://wa.me/447000000000'

    def test_serialize_company_info_without_whatsapp(self):
        """Test serializing company info without whatsapp number."""
        from apps.company.models import CompanyInfo
        company = CompanyInfo.objects.create(
            name='Test',
            tagline='Tagline',
            description='Desc',
            mission='Mission',
            vision='Vision',
            founded_year=2020,
        )
        serializer = CompanyInfoSerializer(company)
        assert serializer.data['whatsapp_url'] == ''


@pytest.mark.django_db
class TestTeamMemberSerializer:
    """Tests for TeamMemberSerializer."""

    def test_serialize_team_member(self, team_member):
        """Test serializing team member."""
        serializer = TeamMemberSerializer(team_member)
        data = serializer.data
        assert data['name'] == 'John Doe'
        assert data['role'] == 'Founder & CEO'
        assert data['skills'] == ['Python', 'Django', 'React', 'Leadership']
        assert data['is_featured'] is True


@pytest.mark.django_db
class TestValueSerializer:
    """Tests for ValueSerializer."""

    def test_serialize_value(self, company_info):
        """Test serializing value."""
        from apps.company.models import Value
        value = Value.objects.create(
            company=company_info,
            title='Innovation',
            description='We innovate.',
            icon='lightbulb',
            order=1,
        )
        serializer = ValueSerializer(value)
        assert serializer.data['title'] == 'Innovation'
        assert serializer.data['icon'] == 'lightbulb'


@pytest.mark.django_db
class TestTestimonialSerializer:
    """Tests for TestimonialSerializer."""

    def test_serialize_testimonial(self, company_info):
        """Test serializing testimonial."""
        from apps.company.models import Testimonial
        testimonial = Testimonial.objects.create(
            company=company_info,
            client_name='Jane Smith',
            client_role='CTO',
            client_company='Acme Corp',
            content='Great work!',
            rating=5,
            is_featured=True,
            order=1,
        )
        serializer = TestimonialSerializer(testimonial)
        assert serializer.data['client_name'] == 'Jane Smith'
        assert serializer.data['rating'] == 5
        assert serializer.data['is_featured'] is True