"""
Serializers for portfolio app.
"""

from rest_framework import serializers

from .models import ProjectCategory, Project, ProjectImage, Industry, IndustryCaseStudy


class ProjectCategorySerializer(serializers.ModelSerializer):
    """Serializer for ProjectCategory."""

    class Meta:
        model = ProjectCategory
        fields = ['id', 'name', 'slug', 'description', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProjectImageSerializer(serializers.ModelSerializer):
    """Serializer for ProjectImage."""

    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProjectImage
        fields = ['id', 'image', 'image_url', 'caption', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class ProjectListSerializer(serializers.ModelSerializer):
    """Serializer for Project list view."""

    category = ProjectCategorySerializer(read_only=True)
    image_url = serializers.SerializerMethodField()
    technologies_list = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id', 'name', 'slug', 'category', 'short_description', 'image',
            'image_url', 'technologies', 'technologies_list', 'is_featured',
            'is_active', 'completion_date', 'order', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None

    def get_technologies_list(self, obj):
        return obj.get_technologies_list()


class ProjectDetailSerializer(serializers.ModelSerializer):
    """Serializer for Project detail view."""

    category = ProjectCategorySerializer(read_only=True)
    images = ProjectImageSerializer(many=True, read_only=True)
    image_url = serializers.SerializerMethodField()
    og_image_url = serializers.SerializerMethodField()
    technologies_list = serializers.SerializerMethodField()
    client = serializers.SerializerMethodField()
    project_url = serializers.SerializerMethodField()
    github_url = serializers.SerializerMethodField()
    challenge = serializers.SerializerMethodField()
    solution = serializers.SerializerMethodField()
    results = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    end_date = serializers.SerializerMethodField()
    title = serializers.SerializerMethodField()
    featured_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id', 'name', 'slug', 'category', 'short_description', 'description',
            'image', 'image_url', 'images', 'technologies', 'technologies_list',
            'contribution', 'live_url', 'github_url', 'is_featured', 'is_active',
            'completion_date', 'order', 'meta_title', 'meta_description',
            'og_image', 'og_image_url', 'created_at', 'updated_at',
            'client', 'project_url', 'github_url', 'challenge', 'solution',
            'results', 'start_date', 'end_date', 'title', 'featured_image_url',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None

    def get_og_image_url(self, obj):
        if obj.og_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.og_image.url) if request else obj.og_image.url
        return None

    def get_technologies_list(self, obj):
        return obj.get_technologies_list()

    def get_client(self, obj):
        return getattr(obj, 'client', '') or ''

    def get_project_url(self, obj):
        return getattr(obj, 'live_url', '') or ''

    def get_github_url(self, obj):
        return getattr(obj, 'github_url', '') or ''

    def get_challenge(self, obj):
        return getattr(obj, 'contribution', '') or ''

    def get_solution(self, obj):
        return ''

    def get_results(self, obj):
        return ''

    def get_start_date(self, obj):
        return None

    def get_end_date(self, obj):
        if obj.completion_date:
            return obj.completion_date.isoformat()
        return None

    def get_title(self, obj):
        return obj.name

    def get_featured_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class IndustryCaseStudySerializer(serializers.ModelSerializer):
    """Serializer for IndustryCaseStudy."""

    technologies_list = serializers.SerializerMethodField()

    class Meta:
        model = IndustryCaseStudy
        fields = [
            'id', 'name', 'description', 'technologies', 'technologies_list',
            'live_url', 'order', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_technologies_list(self, obj):
        return obj.get_technologies_list()


class IndustryListSerializer(serializers.ModelSerializer):
    """Serializer for Industry list view."""

    class Meta:
        model = Industry
        fields = [
            'id', 'name', 'slug', 'short_description', 'icon', 'color',
            'order', 'is_featured', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class IndustryDetailSerializer(serializers.ModelSerializer):
    """Serializer for Industry detail view."""

    case_studies = IndustryCaseStudySerializer(many=True, read_only=True)
    og_image_url = serializers.SerializerMethodField()
    challenges_list = serializers.SerializerMethodField()
    solutions_list = serializers.SerializerMethodField()

    class Meta:
        model = Industry
        fields = [
            'id', 'name', 'slug', 'short_description', 'full_description',
            'icon', 'color', 'challenges', 'challenges_list', 'solutions',
            'solutions_list', 'case_studies', 'order', 'is_featured', 'is_active',
            'meta_title', 'meta_description', 'og_image', 'og_image_url',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_og_image_url(self, obj):
        if obj.og_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.og_image.url) if request else obj.og_image.url
        return None

    def get_challenges_list(self, obj):
        return obj.get_challenges_list()

    def get_solutions_list(self, obj):
        return obj.get_solutions_list()