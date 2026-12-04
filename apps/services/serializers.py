"""
Serializers for services app.
"""

from rest_framework import serializers

from .models import Service, ServiceCategory, ServiceCapability, ServiceFeature, ProcessStep


class ServiceCategorySerializer(serializers.ModelSerializer):
    """Serializer for ServiceCategory."""

    class Meta:
        model = ServiceCategory
        fields = ['id', 'name', 'slug', 'description', 'icon', 'color', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ServiceCapabilitySerializer(serializers.ModelSerializer):
    """Serializer for ServiceCapability."""

    class Meta:
        model = ServiceCapability
        fields = ['id', 'name', 'description', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ServiceFeatureSerializer(serializers.ModelSerializer):
    """Serializer for ServiceFeature."""

    class Meta:
        model = ServiceFeature
        fields = ['id', 'name', 'description', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProcessStepSerializer(serializers.ModelSerializer):
    """Serializer for ProcessStep."""

    class Meta:
        model = ProcessStep
        fields = ['id', 'step_number', 'title', 'description', 'icon', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ServiceListSerializer(serializers.ModelSerializer):
    """Serializer for Service list view."""

    category = ServiceCategorySerializer(read_only=True)

    class Meta:
        model = Service
        fields = [
            'id', 'name', 'slug', 'category', 'short_description', 'icon', 'color',
            'order', 'is_featured', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ServiceDetailSerializer(serializers.ModelSerializer):
    """Serializer for Service detail view."""

    category = ServiceCategorySerializer(read_only=True)
    capabilities = ServiceCapabilitySerializer(many=True, read_only=True)
    features = ServiceFeatureSerializer(many=True, read_only=True)
    process_steps = ProcessStepSerializer(many=True, read_only=True)
    og_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Service
        fields = [
            'id', 'name', 'slug', 'category', 'short_description', 'full_description',
            'icon', 'color', 'capabilities', 'features', 'process_steps',
            'order', 'is_featured', 'is_active', 'meta_title', 'meta_description',
            'og_image', 'og_image_url', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_og_image_url(self, obj):
        if obj.og_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.og_image.url) if request else obj.og_image.url
        return None