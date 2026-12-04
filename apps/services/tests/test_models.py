"""
Tests for services app models.
"""
import pytest
from django.db import IntegrityError
from django.core.exceptions import ValidationError

from apps.services.models import ServiceCategory, Service, ServiceCapability, ServiceFeature, ProcessStep


@pytest.mark.django_db
class TestServiceCategoryModel:
    """Tests for the ServiceCategory model."""

    def test_create_service_category(self):
        """Test creating a service category."""
        category = ServiceCategory.objects.create(
            name='Development',
            slug='development',
            description='Software development services',
            icon='code',
            color='#FF6B35',
            order=1,
            is_active=True,
        )
        assert category.name == 'Development'
        assert category.slug == 'development'
        assert category.color == '#FF6B35'
        assert str(category) == 'Development'

    def test_category_slug_auto_generation(self):
        """Test slug is auto-generated from name."""
        category = ServiceCategory.objects.create(
            name='Web Design',
            description='Design services',
        )
        assert category.slug == 'web-design'

    def test_category_ordering(self):
        """Test categories ordered by order field."""
        ServiceCategory.objects.create(name='A', order=2)
        ServiceCategory.objects.create(name='B', order=1)
        categories = list(ServiceCategory.objects.all())
        assert categories[0].name == 'B'
        assert categories[1].name == 'A'


@pytest.mark.django_db
class TestServiceModel:
    """Tests for the Service model."""

    def test_create_service(self, service_category):
        """Test creating a service."""
        service = Service.objects.create(
            name='Custom Software Development',
            slug='custom-software-development',
            short_description='Tailored software solutions.',
            description='We build custom software.',
            full_description='<p>Full description</p>',
            icon='code',
            color='#FF6B35',
            category=service_category,
            is_featured=True,
            is_active=True,
            order=1,
            starting_price='£5,000',
            features='Feature 1\nFeature 2\nFeature 3',
            capabilities='Capability 1\nCapability 2',
            process_steps='Step 1\nStep 2\nStep 3',
            faqs='[{"question": "Q1?", "answer": "A1"}]',
            meta_title='Custom Software | CarksonTech',
            meta_description='Professional custom software development.',
        )
        assert service.name == 'Custom Software Development'
        assert service.starting_price == '£5,000'
        assert service.is_featured is True
        assert str(service) == 'Custom Software Development'

    def test_service_slug_auto_generation(self, service_category):
        """Test slug is auto-generated from name."""
        service = Service.objects.create(
            name='Web Development',
            short_description='Short desc',
            description='Description',
            category=service_category,
        )
        assert service.slug == 'web-development'

    def test_get_features_list(self, service):
        """Test get_features_list method."""
        features = service.get_features_list()
        assert features == ['Feature 1', 'Feature 2', 'Feature 3']

    def test_get_capabilities_list(self, service):
        """Test get_capabilities_list method."""
        capabilities = service.get_capabilities_list()
        assert capabilities == ['Capability 1', 'Capability 2']

    def test_get_process_steps_list(self, service):
        """Test get_process_steps_list method."""
        steps = service.get_process_steps_list()
        assert steps == ['Step 1', 'Step 2', 'Step 3']

    def test_get_faqs_list(self, service):
        """Test get_faqs_list method."""
        faqs = service.get_faqs_list()
        assert faqs == [{"question": "Q1?", "answer": "A1"}]

    def test_service_ordering(self, service_category):
        """Test services ordered by order field."""
        Service.objects.create(name='A', short_description='d', description='d', category=service_category, order=2)
        Service.objects.create(name='B', short_description='d', description='d', category=service_category, order=1)
        services = list(Service.objects.all())
        assert services[0].name == 'B'
        assert services[1].name == 'A'


@pytest.mark.django_db
class TestServiceCapabilityModel:
    """Tests for the ServiceCapability model."""

    def test_create_capability(self, service):
        """Test creating a service capability."""
        capability = ServiceCapability.objects.create(
            service=service,
            title='Scalable Architecture',
            description='We build scalable systems.',
            icon='server',
            order=1,
        )
        assert capability.title == 'Scalable Architecture'
        assert capability.service == service
        assert str(capability) == 'Scalable Architecture - Custom Software Development'

    def test_capability_ordering(self, service):
        """Test capabilities ordered by order field."""
        ServiceCapability.objects.create(service=service, title='A', order=2)
        ServiceCapability.objects.create(service=service, title='B', order=1)
        capabilities = list(ServiceCapability.objects.all())
        assert capabilities[0].title == 'B'
        assert capabilities[1].title == 'A'


@pytest.mark.django_db
class TestServiceFeatureModel:
    """Tests for the ServiceFeature model."""

    def test_create_feature(self, service):
        """Test creating a service feature."""
        feature = ServiceFeature.objects.create(
            service=service,
            title='Real-time Analytics',
            description='Track metrics in real-time.',
            icon='chart',
            order=1,
        )
        assert feature.title == 'Real-time Analytics'
        assert feature.service == service
        assert str(feature) == 'Real-time Analytics - Custom Software Development'


@pytest.mark.django_db
class TestProcessStepModel:
    """Tests for the ProcessStep model."""

    def test_create_process_step(self, service):
        """Test creating a process step."""
        step = ProcessStep.objects.create(
            service=service,
            step_number=1,
            title='Discovery',
            description='Understanding requirements.',
            icon='search',
        )
        assert step.step_number == 1
        assert step.title == 'Discovery'
        assert step.service == service
        assert str(step) == 'Step 1: Discovery - Custom Software Development'

    def test_process_step_ordering(self, service):
        """Test process steps ordered by step_number."""
        ProcessStep.objects.create(service=service, step_number=2, title='Design', description='d')
        ProcessStep.objects.create(service=service, step_number=1, title='Discovery', description='d')
        steps = list(ProcessStep.objects.all())
        assert steps[0].step_number == 1
        assert steps[1].step_number == 2