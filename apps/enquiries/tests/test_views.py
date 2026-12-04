"""
Tests for enquiries app views.
"""
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestEnquiryViewSet:
    """Tests for EnquiryViewSet."""

    def test_create_enquiry(self, api_client):
        """Test creating an enquiry."""
        url = reverse('enquiry-list')
        data = {
            'name': 'Jane Smith',
            'email': 'jane@example.com',
            'phone': '+44 7700 900000',
            'company': 'Acme Corp',
            'enquiry_type': 'project',
            'subject': 'Website Development',
            'message': 'We need a new website.',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['detail'] == 'Enquiry submitted successfully.'

    def test_create_enquiry_honeypot_rejected(self, api_client):
        """Test honeypot rejects spam enquiries."""
        url = reverse('enquiry-list')
        data = {
            'name': 'Jane Smith',
            'email': 'jane@example.com',
            'enquiry_type': 'project',
            'subject': 'Website Development',
            'message': 'We need a new website.',
            'website': 'http://spam.com',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'website' in response.data

    def test_create_enquiry_missing_fields(self, api_client):
        """Test creating enquiry with missing required fields."""
        url = reverse('enquiry-list')
        data = {'name': 'Jane'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_enquiries_admin_only(self, api_client, admin_client, enquiry):
        """Test listing enquiries requires admin."""
        url = reverse('enquiry-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_retrieve_enquiry_admin_only(self, api_client, admin_client, enquiry):
        """Test retrieving enquiry requires admin."""
        url = reverse('enquiry-detail', kwargs={'pk': enquiry.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Jane Smith'

    def test_update_enquiry_status_admin_only(self, admin_client, enquiry):
        """Test updating enquiry status requires admin."""
        url = reverse('enquiry-detail', kwargs={'pk': enquiry.pk})
        response = admin_client.patch(url, {'status': 'in_progress'}, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'in_progress'


@pytest.mark.django_db
class TestEnquiryResponseViewSet:
    """Tests for EnquiryResponseViewSet."""

    def test_create_response_admin_only(self, api_client, admin_client, enquiry):
        """Test creating response requires admin."""
        url = reverse('enquiryresponse-list')
        data = {'enquiry': enquiry.pk, 'message': 'Thanks for your enquiry.'}

        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_403_FORBIDDEN

        response = admin_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED

    def test_list_responses_admin_only(self, api_client, admin_client, enquiry, admin_user):
        """Test listing responses requires admin."""
        from apps.enquiries.models import EnquiryResponse
        EnquiryResponse.objects.create(enquiry=enquiry, responder=admin_user, message='Response')

        url = reverse('enquiryresponse-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1


@pytest.mark.django_db
class TestNewsletterSubscriberViewSet:
    """Tests for NewsletterSubscriberViewSet."""

    def test_subscribe_to_newsletter(self, api_client):
        """Test subscribing to newsletter."""
        url = reverse('newslettersubscriber-list')
        data = {'email': 'subscriber@example.com', 'name': 'Subscriber'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['detail'] == 'Subscribed successfully.'

    def test_subscribe_honeypot_rejected(self, api_client):
        """Test honeypot rejects spam subscriptions."""
        url = reverse('newslettersubscriber-list')
        data = {'email': 'subscriber@example.com', 'name': 'Subscriber', 'website': 'http://spam.com'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_subscribe_duplicate_email(self, api_client, newsletter_subscriber):
        """Test duplicate email rejected."""
        url = reverse('newslettersubscriber-list')
        data = {'email': 'subscriber@example.com', 'name': 'Another'}
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_subscribers_admin_only(self, api_client, admin_client, newsletter_subscriber):
        """Test listing subscribers requires admin."""
        url = reverse('newslettersubscriber-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_unsubscribe(self, api_client, newsletter_subscriber):
        """Test unsubscribing."""
        url = reverse('newslettersubscriber-detail', kwargs={'pk': newsletter_subscriber.pk})
        response = api_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        newsletter_subscriber.refresh_from_db()
        assert newsletter_subscriber.is_active is False