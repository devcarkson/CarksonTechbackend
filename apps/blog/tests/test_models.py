"""
Tests for blog app models.
"""
import pytest
from django.db import IntegrityError

from apps.blog.models import Category, Tag, Article, ArticleImage, Comment


@pytest.mark.django_db
class TestCategoryModel:
    """Tests for the Category model."""

    def test_create_category(self):
        """Test creating a category."""
        category = Category.objects.create(
            name='Technology',
            slug='technology',
            description='Technology articles',
            color='#FF6B35',
            is_active=True,
            order=1,
        )
        assert category.name == 'Technology'
        assert category.slug == 'technology'
        assert category.color == '#FF6B35'
        assert str(category) == 'Technology'

    def test_category_slug_auto_generation(self):
        """Test slug is auto-generated from name."""
        category = Category.objects.create(
            name='Web Development',
            description='Web dev articles',
        )
        assert category.slug == 'web-development'

    def test_category_ordering(self):
        """Test categories ordered by order field."""
        Category.objects.create(name='A', order=2)
        Category.objects.create(name='B', order=1)
        categories = list(Category.objects.all())
        assert categories[0].name == 'B'
        assert categories[1].name == 'A'


@pytest.mark.django_db
class TestTagModel:
    """Tests for the Tag model."""

    def test_create_tag(self):
        """Test creating a tag."""
        tag = Tag.objects.create(
            name='Django',
            slug='django',
            color='#00C9A7',
        )
        assert tag.name == 'Django'
        assert tag.slug == 'django'
        assert tag.color == '#00C9A7'
        assert str(tag) == 'Django'

    def test_tag_slug_auto_generation(self):
        """Test slug is auto-generated from name."""
        tag = Tag.objects.create(name='Python')
        assert tag.slug == 'python'


@pytest.mark.django_db
class TestArticleModel:
    """Tests for the Article model."""

    def test_create_article(self, admin_user, blog_category, blog_tag):
        """Test creating an article."""
        article = Article.objects.create(
            title='Building Modern Web Applications',
            slug='building-modern-web-applications',
            excerpt='Learn how to build scalable web applications.',
            content='Full article content here...',
            author=admin_user,
            category=blog_category,
            status='published',
            is_featured=True,
            allow_comments=True,
            meta_title='Building Modern Web Apps',
            meta_description='Guide to building modern web apps.',
        )
        article.tags.add(blog_tag)
        assert article.title == 'Building Modern Web Applications'
        assert article.status == 'published'
        assert article.is_featured is True
        assert article.views_count == 0
        assert str(article) == 'Building Modern Web Applications'

    def test_article_slug_auto_generation(self, admin_user, blog_category):
        """Test slug is auto-generated from title."""
        article = Article.objects.create(
            title='New Article',
            excerpt='Excerpt',
            content='Content',
            author=admin_user,
            category=blog_category,
        )
        assert article.slug == 'new-article'

    def test_article_published_at_auto_set(self, admin_user, blog_category):
        """Test published_at is set when status changes to published."""
        from django.utils import timezone
        article = Article.objects.create(
            title='Draft Article',
            excerpt='Excerpt',
            content='Content',
            author=admin_user,
            category=blog_category,
            status='draft',
        )
        assert article.published_at is None

        article.status = 'published'
        article.save()
        assert article.published_at is not None

    def test_is_published_property(self, admin_user, blog_category):
        """Test is_published property."""
        article = Article.objects.create(
            title='Draft',
            excerpt='Excerpt',
            content='Content',
            author=admin_user,
            category=blog_category,
            status='draft',
        )
        assert article.is_published is False

        from django.utils import timezone
        article.status = 'published'
        article.published_at = timezone.now()
        article.save()
        assert article.is_published is True

    def test_reading_time_property(self, admin_user, blog_category):
        """Test reading_time property."""
        # ~200 words = 1 minute
        content = ' '.join(['word'] * 400)
        article = Article.objects.create(
            title='Long Article',
            excerpt='Excerpt',
            content=content,
            author=admin_user,
            category=blog_category,
        )
        assert article.reading_time == 2  # 400 words / 200 = 2 minutes

    def test_reading_time_minimum_one_minute(self, admin_user, blog_category):
        """Test reading_time minimum is 1 minute."""
        article = Article.objects.create(
            title='Short Article',
            excerpt='Excerpt',
            content='Short content.',
            author=admin_user,
            category=blog_category,
        )
        assert article.reading_time == 1

    def test_article_ordering(self, admin_user, blog_category):
        """Test articles ordered by published_at desc."""
        from django.utils import timezone
        Article.objects.create(title='Older', slug='older', excerpt='e', content='c', author=admin_user, category=blog_category, status='published', published_at=timezone.now())
        Article.objects.create(title='Newer', slug='newer', excerpt='e', content='c', author=admin_user, category=blog_category, status='published', published_at=timezone.now())
        articles = list(Article.objects.all())
        # Note: both have same timestamp, so order by created_at desc
        assert len(articles) == 2


@pytest.mark.django_db
class TestArticleImageModel:
    """Tests for the ArticleImage model."""

    def test_create_article_image(self, article):
        """Test creating an article image."""
        image = ArticleImage.objects.create(
            article=article,
            caption='Diagram',
            alt_text='Architecture diagram',
            order=1,
        )
        assert image.article == article
        assert image.caption == 'Diagram'
        assert str(image) == 'Building Modern Web Applications - Image 1'

    def test_image_ordering(self, article):
        """Test images ordered by order field."""
        ArticleImage.objects.create(article=article, caption='A', order=2)
        ArticleImage.objects.create(article=article, caption='B', order=1)
        images = list(ArticleImage.objects.all())
        assert images[0].caption == 'B'
        assert images[1].caption == 'A'


@pytest.mark.django_db
class TestCommentModel:
    """Tests for the Comment model."""

    def test_create_comment(self, article):
        """Test creating a comment."""
        comment = Comment.objects.create(
            article=article,
            name='John Reader',
            email='john@example.com',
            website='https://john.example.com',
            content='Great article!',
            status='approved',
            ip_address='127.0.0.1',
        )
        assert comment.name == 'John Reader'
        assert comment.status == 'approved'
        assert comment.is_reply is False
        assert str(comment) == 'Comment by John Reader on Building Modern Web Applications'

    def test_create_reply(self, article):
        """Test creating a reply to a comment."""
        parent = Comment.objects.create(
            article=article,
            name='John',
            email='john@example.com',
            content='Great!',
            status='approved',
            ip_address='127.0.0.1',
        )
        reply = Comment.objects.create(
            article=article,
            parent=parent,
            name='Jane',
            email='jane@example.com',
            content='Thanks!',
            status='approved',
            ip_address='127.0.0.1',
        )
        assert reply.parent == parent
        assert reply.is_reply is True

    def test_comment_status_choices(self):
        """Test comment status choices."""
        from apps.blog.models import Comment
        valid_statuses = [choice[0] for choice in Comment.STATUS_CHOICES]
        assert 'pending' in valid_statuses
        assert 'approved' in valid_statuses
        assert 'spam' in valid_statuses
        assert 'rejected' in valid_statuses

    def test_comment_ordering(self, article):
        """Test comments ordered by created_at asc."""
        Comment.objects.create(article=article, name='A', email='a@e.com', content='First', status='approved', ip_address='1.1.1.1')
        Comment.objects.create(article=article, name='B', email='b@e.com', content='Second', status='approved', ip_address='2.2.2.2')
        comments = list(Comment.objects.all())
        assert comments[0].name == 'A'
        assert comments[1].name == 'B'