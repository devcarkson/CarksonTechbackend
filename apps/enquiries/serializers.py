"""
Serializers for enquiries app.
"""

from rest_framework import serializers
from django.conf import settings

from .models import Enquiry, EnquiryResponse, NewsletterSubscriber


class EnquiryCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating enquiries (public API)."""

    # Honeypot field for spam protection
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)
    # reCAPTCHA token
    recaptcha_token = serializers.CharField(required=False, write_only=True)

    class Meta:
        model = Enquiry
        fields = [
            'name', 'email', 'phone', 'company', 'enquiry_type',
            'subject', 'message', 'website', 'recaptcha_token'
        ]
        extra_kwargs = {
            'name': {'required': True},
            'email': {'required': True},
            'subject': {'required': True},
            'message': {'required': True},
        }

    def validate_website(self, value):
        """Honeypot validation - if filled, it's likely spam."""
        if value:
            raise serializers.ValidationError("Spam detected.")
        return value

    def validate_recaptcha_token(self, value):
        """Validate reCAPTCHA token if provided."""
        if value:
            # In production, verify with Google reCAPTCHA API
            # For now, we'll just accept it
            pass
        return value

    def validate_email(self, value):
        """Validate email format and check for disposable emails."""
        # Add additional email validation if needed
        return value.lower()

    def create(self, validated_data):
        # Remove honeypot and recaptcha fields
        validated_data.pop('website', None)
        validated_data.pop('recaptcha_token', None)

        # Add request metadata
        request = self.context.get('request')
        if request:
            validated_data['ip_address'] = self.get_client_ip(request)
            validated_data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
            validated_data['referrer'] = request.META.get('HTTP_REFERER', '')

        return super().create(validated_data)

    def get_client_ip(self, request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class EnquiryListSerializer(serializers.ModelSerializer):
    """Serializer for listing enquiries (admin)."""

    whatsapp_url = serializers.SerializerMethodField()
    responses_count = serializers.SerializerMethodField()

    class Meta:
        model = Enquiry
        fields = [
            'id', 'name', 'email', 'phone', 'company', 'enquiry_type',
            'subject', 'status', 'priority', 'assigned_to',
            'whatsapp_url', 'responses_count', 'created_at', 'updated_at'
        ]
        read_only_fields = fields

    def get_whatsapp_url(self, obj):
        return obj.whatsapp_url

    def get_responses_count(self, obj):
        return obj.responses.count()


class EnquiryDetailSerializer(serializers.ModelSerializer):
    """Serializer for enquiry detail (admin)."""

    responses = serializers.SerializerMethodField()
    whatsapp_url = serializers.SerializerMethodField()

    class Meta:
        model = Enquiry
        fields = [
            'id', 'name', 'email', 'phone', 'company', 'enquiry_type',
            'subject', 'message', 'status', 'priority', 'assigned_to',
            'notes', 'ip_address', 'user_agent', 'referrer',
            'whatsapp_url', 'responses', 'created_at', 'updated_at'
        ]
        read_only_fields = fields

    def get_responses(self, obj):
        responses = obj.responses.all()
        return EnquiryResponseSerializer(responses, many=True, context=self.context).data

    def get_whatsapp_url(self, obj):
        return obj.whatsapp_url


class EnquiryResponseSerializer(serializers.ModelSerializer):
    """Serializer for enquiry responses."""

    responder_name = serializers.SerializerMethodField()

    class Meta:
        model = EnquiryResponse
        fields = [
            'id', 'enquiry', 'responder', 'responder_name', 'message',
            'is_internal', 'sent_via_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'responder', 'created_at', 'updated_at']

    def get_responder_name(self, obj):
        return obj.responder.get_full_name() or obj.responder.email


class EnquiryResponseCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating enquiry responses (admin)."""

    class Meta:
        model = EnquiryResponse
        fields = ['enquiry', 'message', 'is_internal', 'sent_via_email']

    def create(self, validated_data):
        validated_data['responder'] = self.context['request'].user
        return super().create(validated_data)


class NewsletterSubscriberSerializer(serializers.ModelSerializer):
    """Serializer for newsletter subscriptions."""

    class Meta:
        model = NewsletterSubscriber
        fields = ['email', 'name']
        extra_kwargs = {
            'email': {'required': True},
        }

    def validate_email(self, value):
        """Check if email already exists."""
        email = value.lower()
        if NewsletterSubscriber.objects.filter(email=email).exists():
            subscriber = NewsletterSubscriber.objects.get(email=email)
            if subscriber.is_active:
                raise serializers.ValidationError("This email is already subscribed.")
            else:
                # Reactivate
                subscriber.is_active = True
                subscriber.unsubscribed_at = None
                subscriber.save()
        return email

    def create(self, validated_data):
        validated_data['ip_address'] = self.get_client_ip(self.context.get('request'))
        return super().create(validated_data)

    def get_client_ip(self, request):
        if request:
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                return x_forwarded_for.split(',')[0].strip()
            return request.META.get('REMOTE_ADDR')
        return None