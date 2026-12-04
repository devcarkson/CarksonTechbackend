"""
Tests for services app serializers.
"""
import pytest

from apps.services.serializers import (
    ServiceCategorySerializer,
    ServiceListSerializer,
    ServiceDetailSerializer,
    ServiceCapabilitySerializer,
    ServiceFeatureSerializer,
    ProcessStepSerializer,
)


@pytest.mark.django_db
class TestServiceCategorySerializer:
    """Tests for ServiceCategorySerializer."""

    def test_serialize_category(self, service_category):
        """Test serializing service category."""
        serializer = ServiceCategorySerializer(service_category)
        data = serializer.data
        assert data['name'] == 'Development'
        assert data['slug'] == 'development'
        assert data['icon'] == 'code'
        assert data['color'] == '#FF6B35'
        assert data['services_count'] == 0


@pytest.mark.django_db
class TestServiceListSerializer:
    """Tests for ServiceListSerializer."""

    def test_serialize_service_list(self, service):
        """Test serializing service list view."""
        serializer = ServiceListSerializer(service)
        data = serializer.data
        assert data['name'] == 'Custom Software Development'
        assert data['slug'] == 'custom-software-development'
        assert data['short_description'] == 'Tailored software solutions for your business needs.'
        assert data['icon'] == 'code'
        assert data['color'] == '#FF6B35'
        assert data['is_featured'] is True
        assert data['starting_price'] == '£5,000'
        assert 'category' in data
        assert data['category']['name'] == 'Development'


@pytest.mark.django_db
class TestServiceDetailSerializer:
    """Tests for ServiceDetailSerializer."""

    def test_serialize_service_detail(self, service):
        """Test serializing service detail view."""
        serializer = ServiceDetailSerializer(service)
        data = serializer.data
        assert data['name'] == 'Custom Software Development'
        assert data['full_description'] == '<p>Full description here</p>'
        assert data['features_list'] == ['Feature 1', 'Feature 2', 'Feature 3']
        assert data['capabilities_list'] == ['Capability 1', 'Capability 2']
        assert data['process_steps_list'] == ['Step 1', 'Step 2', 'Step 3']
        assert data['faqs_list'] == [{"question": "Q1?", "answer": "A1"}]
        assert 'category' in data
        assert 'capabilities' in data
        assert 'features' in data
        assert 'process_steps' in data


@pytest.mark.django_db
class TestServiceCapabilitySerializer:
    """Tests for ServiceCapabilitySerializer."""

    def test_serialize_capability(self, service):
        """Test serializing service capability."""
        from apps.services.models import ServiceCapability
        capability = ServiceCapability.objects.create(
            service=service,
            title='Scalable Architecture',
            description='We build scalable systems.',
            icon='server',
            order=1,
        )
        serializer = ServiceCapabilitySerializer(capability)
        assert serializer.data['title'] == 'Scalable Architecture'
        assert serializer.data['icon'] == 'server'


@pytest.mark.django_db
class TestServiceFeatureSerializer:
    """Tests for ServiceFeatureSerializer."""

    def test_serialize_feature(self, service):
        """Test serializing service feature."""
        from apps.services.models import ServiceFeature
        feature = ServiceFeature.objects.create(
            service=service,
            title='Real-time Analytics',
            description='Track metrics in real-time.',
            icon='chart',
            order=1,
        )
        serializer = ServiceFeatureSerializer(feature)
        assert serializer.data['title'] == 'Real-time Analytics'
        assert serializer.data['icon'] == 'chart'


@pytest.mark.django_db
class TestProcessStepSerializer:
    """Tests for ProcessStepSerializer."""

    def test_serialize_process_step(self, service):
        """Test serializing process step."""
        from apps.services.models import ProcessStep
        step = ProcessStep.objects.create(
            service=service,
            step_number=1,
            title='Discovery',
            description='Understanding requirements.',
            icon='search',
        )
        serializer = ProcessStepSerializer(step)
        assert serializer.data['step_number'] == 1
        assert serializer.data['title'] == 'Discovery'
        assert serializer.data['icon'] == 'search'