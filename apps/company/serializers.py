"""
Serializers for company app.
"""

from rest_framework import serializers

from .models import CompanyInfo, TeamMember, Value, Testimonial


class CompanyInfoSerializer(serializers.ModelSerializer):
    """Serializer for CompanyInfo."""

    logo_url = serializers.SerializerMethodField()
    favicon_url = serializers.SerializerMethodField()
    og_image_url = serializers.SerializerMethodField()

    class Meta:
        model = CompanyInfo
        fields = [
            'id', 'name', 'tagline', 'description', 'mission', 'vision',
            'founded_year', 'email', 'phone', 'address', 'city', 'country',
            'postal_code', 'logo', 'logo_url', 'favicon', 'favicon_url',
            'whatsapp_number', 'linkedin_url', 'twitter_url', 'github_url',
            'meta_title', 'meta_description', 'og_image', 'og_image_url',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_logo_url(self, obj):
        if obj.logo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.logo.url) if request else obj.logo.url
        return None

    def get_favicon_url(self, obj):
        if obj.favicon:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.favicon.url) if request else obj.favicon.url
        return None

    def get_og_image_url(self, obj):
        if obj.og_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.og_image.url) if request else obj.og_image.url
        return None


class TeamMemberSerializer(serializers.ModelSerializer):
    """Serializer for TeamMember."""

    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = TeamMember
        fields = [
            'id', 'name', 'role', 'title', 'bio', 'photo', 'photo_url',
            'email', 'linkedin_url', 'twitter_url', 'github_url',
            'order', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_photo_url(self, obj):
        if obj.photo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.photo.url) if request else obj.photo.url
        return None


class ValueSerializer(serializers.ModelSerializer):
    """Serializer for Value."""

    class Meta:
        model = Value
        fields = ['id', 'title', 'description', 'icon', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class TestimonialSerializer(serializers.ModelSerializer):
    """Serializer for Testimonial."""

    photo_url = serializers.SerializerMethodField()
    company_logo_url = serializers.SerializerMethodField()

    class Meta:
        model = Testimonial
        fields = [
            'id', 'client_name', 'client_title', 'client_company', 'content',
            'rating', 'photo', 'photo_url', 'company_logo', 'company_logo_url',
            'is_featured', 'order', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_photo_url(self, obj):
        if obj.photo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.photo.url) if request else obj.photo.url
        return None

    def get_company_logo_url(self, obj):
        if obj.company_logo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.company_logo.url) if request else obj.company_logo.url
        return None