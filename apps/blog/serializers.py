"""
Serializers for blog app.
"""

from rest_framework import serializers

from .models import Category, Tag, Article, ArticleImage, Comment


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category."""

    articles_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'color', 'is_active', 'order', 'articles_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class TagSerializer(serializers.ModelSerializer):
    """Serializer for Tag."""

    articles_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'color', 'articles_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ArticleImageSerializer(serializers.ModelSerializer):
    """Serializer for ArticleImage."""

    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ArticleImage
        fields = ['id', 'image', 'image_url', 'caption', 'alt_text', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class ArticleListSerializer(serializers.ModelSerializer):
    """Serializer for Article list view."""

    author_name = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    featured_image_url = serializers.SerializerMethodField()
    reading_time = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'excerpt', 'author_name', 'category',
            'tags', 'featured_image', 'featured_image_url', 'is_featured',
            'reading_time', 'views_count', 'published_at', 'created_at', 'updated_at'
        ]
        read_only_fields = fields

    def get_author_name(self, obj):
        if obj.author:
            return obj.author.get_full_name() or obj.author.email
        return None

    def get_featured_image_url(self, obj):
        if obj.featured_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.featured_image.url) if request else obj.featured_image.url
        return None

    def get_reading_time(self, obj):
        return obj.reading_time


class ArticleDetailSerializer(serializers.ModelSerializer):
    """Serializer for Article detail view."""

    author_name = serializers.SerializerMethodField()
    author_email = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    images = ArticleImageSerializer(many=True, read_only=True)
    featured_image_url = serializers.SerializerMethodField()
    og_image_url = serializers.SerializerMethodField()
    reading_time = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'excerpt', 'content', 'author_name', 'author_email',
            'category', 'tags', 'featured_image', 'featured_image_url', 'images',
            'status', 'is_featured', 'allow_comments', 'views_count',
            'reading_time', 'published_at', 'created_at', 'updated_at',
            'meta_title', 'meta_description', 'og_title', 'og_description', 'og_image', 'og_image_url',
            'comments_count'
        ]
        read_only_fields = fields

    def get_author_name(self, obj):
        if obj.author:
            return obj.author.get_full_name() or obj.author.email
        return None

    def get_author_email(self, obj):
        if obj.author:
            return obj.author.email
        return None

    def get_featured_image_url(self, obj):
        if obj.featured_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.featured_image.url) if request else obj.featured_image.url
        return None

    def get_og_image_url(self, obj):
        if obj.og_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.og_image.url) if request else obj.og_image.url
        return None

    def get_reading_time(self, obj):
        return obj.reading_time

    def get_comments_count(self, obj):
        return obj.comments.filter(status='approved').count()


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment."""

    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'article', 'parent', 'name', 'email', 'website', 'content',
            'status', 'replies', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'article', 'parent', 'status', 'created_at', 'updated_at']

    def get_replies(self, obj):
        replies = obj.replies.filter(status='approved')
        return CommentSerializer(replies, many=True, context=self.context).data


class CommentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating comments (public)."""

    # Honeypot field
    website = serializers.URLField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = Comment
        fields = ['article', 'parent', 'name', 'email', 'website', 'content']
        extra_kwargs = {
            'article': {'required': True},
            'name': {'required': True},
            'email': {'required': True},
            'content': {'required': True},
        }

    def validate_website(self, value):
        """Honeypot validation."""
        if value:
            raise serializers.ValidationError("Spam detected.")
        return value

    def validate(self, attrs):
        """Validate parent comment belongs to same article."""
        parent = attrs.get('parent')
        article = attrs.get('article')
        if parent and parent.article != article:
            raise serializers.ValidationError("Parent comment must belong to the same article.")
        return attrs

    def create(self, validated_data):
        validated_data.pop('website', None)
        request = self.context.get('request')
        if request:
            validated_data['ip_address'] = self.get_client_ip(request)
            validated_data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
        return super().create(validated_data)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')