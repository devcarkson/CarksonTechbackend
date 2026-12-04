"""
Tests for company app models.
"""
import pytest
from django.db import IntegrityError
from django.core.exceptions import ValidationError

from apps.company.models import CompanyInfo, TeamMember, Value, Testimonial


@pytest.mark.django_db
class TestCompanyInfoModel:
    """Tests for the CompanyInfo singleton model."""

    def test_create_company_info(self):
        """Test creating company info."""
        company = CompanyInfo.objects.create(
            name='CarksonTech',
            tagline='Technology Solutions',
            description='We build software.',
            mission='To empower businesses.',
            vision='To be the best partner.',
            founded_year=2020,
            employees_count='10-50',
            projects_completed='100+',
            client_satisfaction='98%',
            email='hello@carksontech.com',
            phone='+44 20 1234 5678',
            address='123 Tech Street, London, UK',
        )
        assert company.name == 'CarksonTech'
        assert company.founded_year == 2020
        assert str(company) == 'CarksonTech'

    def test_singleton_constraint(self):
        """Test only one CompanyInfo instance can exist."""
        CompanyInfo.objects.create(
            name='CarksonTech',
            tagline='Tech Solutions',
            description='Desc',
            mission='Mission',
            vision='Vision',
            founded_year=2020,
        )
        with pytest.raises(IntegrityError):
            CompanyInfo.objects.create(
                name='Another Company',
                tagline='Another Tagline',
                description='Desc',
                mission='Mission',
                vision='Vision',
                founded_year=2021,
            )

    def test_get_instance_classmethod(self):
        """Test get_instance class method creates if not exists."""
        company = CompanyInfo.get_instance()
        assert company.name == 'CarksonTech'
        assert CompanyInfo.objects.count() == 1

    def test_whatsapp_url_property(self):
        """Test WhatsApp URL property."""
        company = CompanyInfo.objects.create(
            name='Test',
            tagline='Tagline',
            description='Desc',
            mission='Mission',
            vision='Vision',
            founded_year=2020,
            whatsapp_number='447000000000',
        )
        assert company.whatsapp_url == 'https://wa.me/447000000000'

    def test_whatsapp_url_property_empty(self):
        """Test WhatsApp URL property when empty."""
        company = CompanyInfo.objects.create(
            name='Test',
            tagline='Tagline',
            description='Desc',
            mission='Mission',
            vision='Vision',
            founded_year=2020,
        )
        assert company.whatsapp_url == ''


@pytest.mark.django_db
class TestTeamMemberModel:
    """Tests for the TeamMember model."""

    def test_create_team_member(self, company_info):
        """Test creating a team member."""
        member = TeamMember.objects.create(
            company=company_info,
            name='John Doe',
            role='CEO',
            bio='Leader',
            order=1,
            is_active=True,
            skills=['Python', 'Django'],
        )
        assert member.name == 'John Doe'
        assert member.role == 'CEO'
        assert member.skills == ['Python', 'Django']
        assert str(member) == 'John Doe - CEO'

    def test_team_member_ordering(self, company_info):
        """Test team members ordered by order field."""
        TeamMember.objects.create(company=company_info, name='A', role='Role', order=2)
        TeamMember.objects.create(company=company_info, name='B', role='Role', order=1)
        members = list(TeamMember.objects.all())
        assert members[0].name == 'B'
        assert members[1].name == 'A'


@pytest.mark.django_db
class TestValueModel:
    """Tests for the Value model."""

    def test_create_value(self, company_info):
        """Test creating a value."""
        value = Value.objects.create(
            company=company_info,
            title='Innovation',
            description='We innovate.',
            icon='lightbulb',
            order=1,
        )
        assert value.title == 'Innovation'
        assert value.icon == 'lightbulb'
        assert str(value) == 'Innovation'

    def test_value_ordering(self, company_info):
        """Test values ordered by order field."""
        Value.objects.create(company=company_info, title='A', order=2)
        Value.objects.create(company=company_info, title='B', order=1)
        values = list(Value.objects.all())
        assert values[0].title == 'B'
        assert values[1].title == 'A'


@pytest.mark.django_db
class TestTestimonialModel:
    """Tests for the Testimonial model."""

    def test_create_testimonial(self, company_info):
        """Test creating a testimonial."""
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
        assert testimonial.client_name == 'Jane Smith'
        assert testimonial.rating == 5
        assert testimonial.is_featured is True
        assert str(testimonial) == 'Jane Smith - Acme Corp'

    def test_testimonial_rating_validation(self, company_info):
        """Test testimonial rating validation."""
        with pytest.raises(ValidationError):
            testimonial = Testimonial(
                company=company_info,
                client_name='Jane',
                client_role='CTO',
                client_company='Acme',
                content='Great',
                rating=6,  # Invalid: max 5
            )
            testimonial.full_clean()

    def test_testimonial_ordering(self, company_info):
        """Test testimonials ordered by order field."""
        Testimonial.objects.create(company=company_info, client_name='A', client_role='R', client_company='C', content='T', order=2)
        Testimonial.objects.create(company=company_info, client_name='B', client_role='R', client_company='C', content='T', order=1)
        testimonials = list(Testimonial.objects.all())
        assert testimonials[0].client_name == 'B'
        assert testimonials[1].client_name == 'A'