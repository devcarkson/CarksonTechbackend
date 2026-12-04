"""
Tests for enquiries app serializers.
"""
import pytest

from apps.enquiries.serializers import (
    EnquiryCreateSerializer,
    EnquiryListSerializer,
    EnquiryDetailSerializer,
    EnquiryResponseSerializer,
    NewsletterSubscriberCreateSerializer,
    NewsletterSubscriberSerializer,
)


@pytest.mark.django_db
class TestEnquiryCreateSerializer:
    """Tests for EnquiryCreateSerializer."""

    def test_valid_enquiry_data(self):
        """Test valid enquiry data."""
        data = {
            'name': 'Jane Smith',
            'email': 'jane@example.com',
            'phone': '+44 7700 900000',
            'company': 'Acme Corp',
            'enquiry_type': 'project',
            'subject': 'Website Development',
            'message': 'We need a new website.',
        }
        serializer = EnquiryCreateSerializer(data=data)
        assert serializer.is_valid()
        enquiry = serializer.save(ip_address='127.0.0.1', user_agent='Test', referrer='https://example.com')
        assert enquiry.name == 'Jane Smith'
        assert enquiry.email == 'jane@example.com'

    def test_honeypot_field_rejects_spam(self):
        """Test honeypot field rejects spam."""
        data = {
            'name': 'Jane Smith',
            'email': 'jane@example.com',
            'enquiry_type': 'project',
            'subject': 'Website Development',
            'message': 'We need a new website.',
            'website': 'http://spam.com',  # Honeypot filled
        }
        serializer = EnquiryCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'website' in serializer.errors

    def test_required_fields(self):
        """Test required fields."""
        data = {}
        serializer = EnquiryCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors
        assert 'email' in serializer.errors
        assert 'enquiry_type' in serializer.errors
        assert 'subject' in serializer.errors
        assert 'message' in serializer.errors


@pytest.mark.django_db
class TestEnquiryListSerializer:
    """Tests for EnquiryListSerializer."""

    def test_serialize_enquiry_list(self, enquiry):
        """Test serializing enquiry list view."""
        serializer = EnquiryListSerializer(enquiry)
        data = serializer.data
        assert data['name'] == 'Jane Smith'
        assert data['email'] == 'jane@example.com'
        assert data['subject'] == 'Website Development Enquiry'
        assert data['enquiry_type'] == 'project'
        assert data['status'] == 'new'
        assert data['priority'] == 'normal'
        assert data['created_at'] is not None


@pytest.mark.django_db
class TestEnquiryDetailSerializer:
    """Tests for EnquiryDetailSerializer."""

    def test_serialize_enquiry_detail(self, enquiry):
        """Test serializing enquiry detail view."""
        serializer = EnquiryDetailSerializer(enquiry)
        data = serializer.data
        assert data['name'] == 'Jane Smith'
        assert data['message'] == 'We need a new website for our business.'
        assert data['whatsapp_url'] == 'https://wa.me/447700900000'
        assert 'responses' in data


@pytest.mark.django_db
class TestEnquiryResponseSerializer:
    """Tests for EnquiryResponseSerializer."""

    def test_serialize_response(self, enquiry, admin_user):
        """Test serializing enquiry response."""
        from apps.enquiries.models import EnquiryResponse
        response = EnquiryResponse.objects.create(
            enquiry=enquiry,
            responder=admin_user,
            message='Thank you for your enquiry.',
            is_internal=False,
        )
        serializer = EnquiryResponseSerializer(response)
        assert serializer.data['message'] == 'Thank you for your enquiry.'
        assert serializer.data['is_internal'] is False
        assert serializer.data['responder_name'] == 'Admin User'


@pytest.mark.django_db
class TestNewsletterSubscriberCreateSerializer:
    """Tests for NewsletterSubscriberCreateSerializer."""

    def test_valid_subscriber_data(self):
        """Test valid subscriber data."""
        data = {
            'email': 'subscriber@example.com',
            'name': 'Subscriber',
        }
        serializer = NewsletterSubscriberCreateSerializer(data=data)
        assert serializer.is_valid()
        subscriber = serializer.save(ip_address='127.0.0.1')
        assert subscriber.email == 'subscriber@example.com'
        assert subscriber.name == 'Subscriber'

    def test_honeypot_field_rejects_spam(self):
        """Test honeypot field rejects spam."""
        data = {
            'email': 'subscriber@example.com',
            'name': 'Subscriber',
            'website': 'http://spam.com',  # Honeypot filled
        }
        serializer = NewsletterSubscriberCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'website' in serializer.errors

    def test_duplicate_email_rejected(self):
        """Test duplicate email is rejected."""
        from apps.enquiries.models import NewsletterSubscriber
        NewsletterSubscriber.objects.create(email='subscriber@example.com', name='A', ip_address='127.0.0.1')
        data = {'email': 'subscriber@example.com', 'name': 'B'}
        serializer = NewsletterSubscriberCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'email' in serializer.errors


@pytest.mark.django_db
class TestNewsletterSubscriberSerializer:
    """Tests for NewsletterSubscriberSerializer."""

    def test_serialize_subscriber(self):
        """Test serializing subscriber."""
        from apps.enquiries.models import NewsletterSubscriber
        from django.utils import timezone
        subscriber = NewsletterSubscriber.objects.create(
            email='subscriber@example.com',
            name='Subscriber',
            is_active=True,
            confirmed_at=timezone.now(),
            ip_address='127.0.0.1',
        )
        serializer = NewsletterSubscriberSerializer(subscriber)
        assert serializer.data['email'] == 'subscriber@example.com'
        assert serializer.data['name'] == 'Subscriber'
        assert serializer.data['is_active'] is True