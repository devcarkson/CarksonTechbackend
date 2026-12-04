"""
Tests for blog app serializers.
"""
import pytest

from apps.blog.serializers import (
    CategorySerializer,
    TagSerializer,
    ArticleListSerializer,
    ArticleDetailSerializer,
    ArticleImageSerializer,
    CommentSerializer,
    CommentCreateSerializer,
)


@pytest.mark.django_db
class TestCategorySerializer:
    """Tests for CategorySerializer."""

    def test_serialize_category(self, blog_category):
        """Test serializing category."""
        serializer = CategorySerializer(blog_category)
        data = serializer.data
        assert data['name'] == 'Technology'
        assert data['slug'] == 'technology'
        assert data['color'] == '#FF6B35'
        assert data['is_active'] is True
        assert data['articles_count'] == 0


@pytest.mark.django_db
class TestTagSerializer:
    """Tests for TagSerializer."""

    def test_serialize_tag(self, blog_tag):
        """Test serializing tag."""
        serializer = TagSerializer(blog_tag)
        data = serializer.data
        assert data['name'] == 'Django'
        assert data['slug'] == 'django'
        assert data['color'] == '#00C9A7'
        assert data['articles_count'] == 0


@pytest.mark.django_db
class TestArticleListSerializer:
    """Tests for ArticleListSerializer."""

    def test_serialize_article_list(self, article, request_factory):
        """Test serializing article list view."""
        request = request_factory.get('/')
        serializer = ArticleListSerializer(article, context={'request': request})
        data = serializer.data
        assert data['title'] == 'Building Modern Web Applications with Django and React'
        assert data['slug'] == 'building-modern-web-applications-django-react'
        assert data['excerpt'] == 'Learn how to build scalable web applications using Django REST Framework and React.'
        assert data['is_featured'] is True
        assert data['reading_time'] is not None
        assert 'author_name' in data
        assert 'category' in data
        assert 'tags' in data
        assert 'featured_image_url' in data


@pytest.mark.django_db
class TestArticleDetailSerializer:
    """Tests for ArticleDetailSerializer."""

    def test_serialize_article_detail(self, article, request_factory):
        """Test serializing article detail view."""
        request = request_factory.get('/')
        serializer = ArticleDetailSerializer(article, context={'request': request})
        data = serializer.data
        assert data['title'] == 'Building Modern Web Applications with Django and React'
        assert data['content'] == 'Full article content here...'
        assert data['status'] == 'published'
        assert data['allow_comments'] is True
        assert 'author_name' in data
        assert 'author_email' in data
        assert 'category' in data
        assert 'tags' in data
        assert 'images' in data
        assert 'featured_image_url' in data
        assert 'og_image_url' in data
        assert 'reading_time' in data
        assert 'comments_count' in data


@pytest.mark.django_db
class TestArticleImageSerializer:
    """Tests for ArticleImageSerializer."""

    def test_serialize_article_image(self, article, request_factory):
        """Test serializing article image."""
        from apps.blog.models import ArticleImage
        image = ArticleImage.objects.create(
            article=article,
            caption='Diagram',
            alt_text='Architecture diagram',
            order=1,
        )
        request = request_factory.get('/')
        serializer = ArticleImageSerializer(image, context={'request': request})
        assert serializer.data['caption'] == 'Diagram'
        assert serializer.data['alt_text'] == 'Architecture diagram'
        assert 'image_url' in serializer.data


@pytest.mark.django_db
class TestCommentSerializer:
    """Tests for CommentSerializer."""

    def test_serialize_comment(self, article):
        """Test serializing comment."""
        from apps.blog.models import Comment
        comment = Comment.objects.create(
            article=article,
            name='John Reader',
            email='john@example.com',
            content='Great article!',
            status='approved',
            ip_address='127.0.0.1',
        )
        serializer = CommentSerializer(comment)
        data = serializer.data
        assert data['name'] == 'John Reader'
        assert data['email'] == 'john@example.com'
        assert data['content'] == 'Great article!'
        assert data['status'] == 'approved'
        assert 'replies' in data


@pytest.mark.django_db
class TestCommentCreateSerializer:
    """Tests for CommentCreateSerializer."""

    def test_valid_comment_data(self, article):
        """Test valid comment data."""
        data = {
            'article': article.pk,
            'name': 'John Reader',
            'email': 'john@example.com',
            'content': 'Great article!',
        }
        serializer = CommentCreateSerializer(data=data)
        assert serializer.is_valid()
        comment = serializer.save(ip_address='127.0.0.1', user_agent='Test')
        assert comment.name == 'John Reader'
        assert comment.status == 'pending'

    def test_honeypot_field_rejects_spam(self, article):
        """Test honeypot field rejects spam."""
        data = {
            'article': article.pk,
            'name': 'John Reader',
            'email': 'john@example.com',
            'content': 'Great article!',
            'website': 'http://spam.com',
        }
        serializer = CommentCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'website' in serializer.errors

    def test_required_fields(self, article):
        """Test required fields."""
        data = {'article': article.pk}
        serializer = CommentCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors
        assert 'email' in serializer.errors
        assert 'content' in serializer.errors

    def test_parent_comment_same_article(self, article):
        """Test parent comment must belong to same article."""
        from apps.blog.models import Comment
        other_article = Article.objects.create(
            title='Other Article',
            slug='other-article',
            excerpt='Excerpt',
            content='Content',
            status='published',
        )
        parent = Comment.objects.create(
            article=other_article,
            name='Parent',
            email='parent@example.com',
            content='Parent comment',
            status='approved',
            ip_address='127.0.0.1',
        )
        data = {
            'article': article.pk,
            'parent': parent.pk,
            'name': 'John',
            'email': 'john@example.com',
            'content': 'Reply',
        }
        serializer = CommentCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'parent' in serializer.errors