"""
Tests for enquiries app models.
"""
import pytest
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.enquiries.models import Enquiry, EnquiryResponse, NewsletterSubscriber


@pytest.mark.django_db
class TestEnquiryModel:
    """Tests for the Enquiry model."""

    def test_create_enquiry(self):
        """Test creating an enquiry."""
        enquiry = Enquiry.objects.create(
            name='Jane Smith',
            email='jane@example.com',
            phone='+44 7700 900000',
            company='Acme Corp',
            enquiry_type='project',
            subject='Website Development Enquiry',
            message='We need a new website for our business.',
            status='new',
            priority='normal',
            ip_address='127.0.0.1',
            user_agent='Test Agent',
            referrer='https://example.com',
        )
        assert enquiry.name == 'Jane Smith'
        assert enquiry.email == 'jane@example.com'
        assert enquiry.enquiry_type == 'project'
        assert enquiry.status == 'new'
        assert enquiry.priority == 'normal'
        assert str(enquiry) == 'Jane Smith - Website Development Enquiry (project)'

    def test_enquiry_type_choices(self):
        """Test enquiry type choices."""
        from apps.enquiries.models import Enquiry
        valid_types = [choice[0] for choice in Enquiry.ENQUIRY_TYPES]
        assert 'project' in valid_types
        assert 'support' in valid_types
        assert 'partnership' in valid_types
        assert 'career' in valid_types
        assert 'other' in valid_types

    def test_status_choices(self):
        """Test status choices."""
        from apps.enquiries.models import Enquiry
        valid_statuses = [choice[0] for choice in Enquiry.STATUS_CHOICES]
        assert 'new' in valid_statuses
        assert 'in_progress' in valid_statuses
        assert 'resolved' in valid_statuses
        assert 'closed' in valid_statuses

    def test_priority_choices(self):
        """Test priority choices."""
        from apps.enquiries.models import Enquiry
        valid_priorities = [choice[0] for choice in Enquiry.PRIORITY_CHOICES]
        assert 'low' in valid_priorities
        assert 'normal' in valid_priorities
        assert 'high' in valid_priorities
        assert 'urgent' in valid_priorities

    def test_whatsapp_url_property(self):
        """Test WhatsApp URL property."""
        enquiry = Enquiry.objects.create(
            name='Jane',
            email='jane@example.com',
            phone='+44 7700 900000',
            enquiry_type='project',
            subject='Test',
            message='Test message',
            ip_address='127.0.0.1',
        )
        assert enquiry.whatsapp_url == 'https://wa.me/447700900000'

    def test_whatsapp_url_property_no_phone(self):
        """Test WhatsApp URL property when no phone."""
        enquiry = Enquiry.objects.create(
            name='Jane',
            email='jane@example.com',
            enquiry_type='project',
            subject='Test',
            message='Test message',
            ip_address='127.0.0.1',
        )
        assert enquiry.whatsapp_url == ''


@pytest.mark.django_db
class TestEnquiryResponseModel:
    """Tests for the EnquiryResponse model."""

    def test_create_response(self, enquiry, admin_user):
        """Test creating an enquiry response."""
        response = EnquiryResponse.objects.create(
            enquiry=enquiry,
            responder=admin_user,
            message='Thank you for your enquiry. We will get back to you soon.',
            is_internal=False,
        )
        assert response.enquiry == enquiry
        assert response.responder == admin_user
        assert response.is_internal is False
        assert str(response) == 'Response to Jane Smith - Website Development Enquiry'

    def test_internal_response(self, enquiry, admin_user):
        """Test creating an internal response."""
        response = EnquiryResponse.objects.create(
            enquiry=enquiry,
            responder=admin_user,
            message='Internal note: follow up tomorrow.',
            is_internal=True,
        )
        assert response.is_internal is True


@pytest.mark.django_db
class TestNewsletterSubscriberModel:
    """Tests for the NewsletterSubscriber model."""

    def test_create_subscriber(self):
        """Test creating a newsletter subscriber."""
        subscriber = NewsletterSubscriber.objects.create(
            email='subscriber@example.com',
            name='Subscriber',
            is_active=True,
            confirmed_at=timezone.now(),
            ip_address='127.0.0.1',
        )
        assert subscriber.email == 'subscriber@example.com'
        assert subscriber.name == 'Subscriber'
        assert subscriber.is_active is True
        assert subscriber.confirmed_at is not None
        assert str(subscriber) == 'subscriber@example.com'

    def test_unique_email_constraint(self):
        """Test email uniqueness constraint."""
        NewsletterSubscriber.objects.create(
            email='subscriber@example.com',
            name='Subscriber',
            ip_address='127.0.0.1',
        )
        with pytest.raises(IntegrityError):
            NewsletterSubscriber.objects.create(
                email='subscriber@example.com',
                name='Another',
                ip_address='127.0.0.1',
            )

    def test_subscriber_ordering(self):
        """Test subscribers ordered by created_at desc."""
        NewsletterSubscriber.objects.create(email='a@example.com', name='A', ip_address='127.0.0.1')
        NewsletterSubscriber.objects.create(email='b@example.com', name='B', ip_address='127.0.0.1')
        subscribers = list(NewsletterSubscriber.objects.all())
        assert subscribers[0].email == 'b@example.com'
        assert subscribers[1].email == 'a@example.com'