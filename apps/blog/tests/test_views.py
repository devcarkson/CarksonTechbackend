"""
Tests for blog app views.
"""
import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestCategoryViewSet:
    """Tests for CategoryViewSet (public)."""

    def test_list_categories(self, api_client, blog_category):
        """Test listing categories."""
        url = reverse('category-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Technology'

    def test_list_only_active_categories(self, api_client):
        """Test only active categories are listed."""
        from apps.blog.models import Category
        Category.objects.create(name='Active', slug='active', description='d', color='#fff', is_active=True, order=1)
        Category.objects.create(name='Inactive', slug='inactive', description='d', color='#fff', order=2, is_active=False)
        url = reverse('category-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Active'


@pytest.mark.django_db
class TestTagViewSet:
    """Tests for TagViewSet (public)."""

    def test_list_tags(self, api_client, blog_tag):
        """Test listing tags."""
        url = reverse('tag-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Django'


@pytest.mark.django_db
class TestArticleViewSet:
    """Tests for ArticleViewSet (public)."""

    def test_list_articles(self, api_client, article):
        """Test listing published articles."""
        url = reverse('article-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['title'] == 'Building Modern Web Applications with Django and React'

    def test_list_only_published_articles(self, api_client, admin_user, blog_category):
        """Test only published articles are listed."""
        from apps.blog.models import Article
        from django.utils import timezone
        Article.objects.create(title='Published', slug='published', excerpt='e', content='c', author=admin_user, category=blog_category, status='published', published_at=timezone.now())
        Article.objects.create(title='Draft', slug='draft', excerpt='e', content='c', author=admin_user, category=blog_category, status='draft')
        url = reverse('article-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + published
        titles = [a['title'] for a in response.data]
        assert 'Published' in titles
        assert 'Draft' not in titles

    def test_filter_by_featured(self, api_client, admin_user, blog_category):
        """Test filtering featured articles."""
        from apps.blog.models import Article
        from django.utils import timezone
        Article.objects.create(title='Featured', slug='featured', excerpt='e', content='c', author=admin_user, category=blog_category, status='published', is_featured=True, published_at=timezone.now())
        Article.objects.create(title='Not Featured', slug='not-featured', excerpt='e', content='c', author=admin_user, category=blog_category, status='published', is_featured=False, published_at=timezone.now())
        url = reverse('article-list')
        response = api_client.get(url, {'featured': 'true'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2  # fixture + featured
        featured_articles = [a for a in response.data if a['is_featured']]
        assert len(featured_articles) == 2

    def test_filter_by_category_slug(self, api_client, admin_user, blog_category):
        """Test filtering articles by category slug."""
        from apps.blog.models import Category, Article
        from django.utils import timezone
        other_category = Category.objects.create(name='Design', slug='design', description='d', color='#fff', order=2, is_active=True)
        Article.objects.create(title='Design Article', slug='design-article', excerpt='e', content='c', author=admin_user, category=other_category, status='published', published_at=timezone.now())
        url = reverse('article-list')
        response = api_client.get(url, {'category': 'technology'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['category']['slug'] == 'technology'

    def test_filter_by_tag_slug(self, api_client, admin_user, blog_category, blog_tag):
        """Test filtering articles by tag slug."""
        from apps.blog.models import Tag, Article
        from django.utils import timezone
        other_tag = Tag.objects.create(name='React', slug='react', color='#fff')
        article2 = Article.objects.create(title='React Article', slug='react-article', excerpt='e', content='c', author=admin_user, category=blog_category, status='published', published_at=timezone.now())
        article2.tags.add(other_tag)
        url = reverse('article-list')
        response = api_client.get(url, {'tag': 'django'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert 'Django' in [t['name'] for t in response.data[0]['tags']]

    def test_retrieve_article_increments_views(self, api_client, article):
        """Test retrieving article increments view count."""
        url = reverse('article-detail', kwargs={'pk': article.pk})
        initial_views = article.views_count

        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK

        article.refresh_from_db()
        assert article.views_count == initial_views + 1

    def test_featured_action(self, api_client, article):
        """Test featured articles action."""
        url = reverse('article-featured')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['is_featured'] is True

    def test_latest_action(self, api_client, article):
        """Test latest articles action."""
        url = reverse('article-latest')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_search_articles(self, api_client, article):
        """Test searching articles."""
        url = reverse('article-list')
        response = api_client.get(url, {'search': 'Django'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert 'Django' in response.data[0]['title']


@pytest.mark.django_db
class TestCommentViewSet:
    """Tests for CommentViewSet (public)."""

    def test_list_approved_comments(self, api_client, article):
        """Test listing approved comments."""
        from apps.blog.models import Comment
        Comment.objects.create(article=article, name='Approved', email='a@e.com', content='Good', status='approved', ip_address='1.1.1.1')
        Comment.objects.create(article=article, name='Pending', email='p@e.com', content='Wait', status='pending', ip_address='2.2.2.2')
        url = reverse('comment-list')
        response = api_client.get(url, {'article': article.pk})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'approved'

    def test_list_only_top_level_comments(self, api_client, article):
        """Test only top-level comments in list."""
        from apps.blog.models import Comment
        parent = Comment.objects.create(article=article, name='Parent', email='p@e.com', content='Parent', status='approved', ip_address='1.1.1.1')
        Comment.objects.create(article=article, parent=parent, name='Reply', email='r@e.com', content='Reply', status='approved', ip_address='2.2.2.2')
        url = reverse('comment-list')
        response = api_client.get(url, {'article': article.pk})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['parent'] is None

    def test_create_comment(self, api_client, article):
        """Test creating a comment."""
        url = reverse('comment-list')
        data = {
            'article': article.pk,
            'name': 'John Reader',
            'email': 'john@example.com',
            'content': 'Great article!',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['detail'] == 'Comment submitted for moderation.'

    def test_create_comment_honeypot_rejected(self, api_client, article):
        """Test honeypot rejects spam comments."""
        url = reverse('comment-list')
        data = {
            'article': article.pk,
            'name': 'John Reader',
            'email': 'john@example.com',
            'content': 'Great article!',
            'website': 'http://spam.com',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'website' in response.data

    def test_create_reply(self, api_client, article):
        """Test creating a reply to a comment."""
        from apps.blog.models import Comment
        parent = Comment.objects.create(article=article, name='Parent', email='p@e.com', content='Parent', status='approved', ip_address='1.1.1.1')
        url = reverse('comment-list')
        data = {
            'article': article.pk,
            'parent': parent.pk,
            'name': 'Jane Reader',
            'email': 'jane@example.com',
            'content': 'Thanks for the article!',
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.django_db
class TestAdminCategoryViewSet:
    """Tests for AdminCategoryViewSet."""

    def test_list_categories_admin(self, admin_client, blog_category):
        """Test admin listing categories."""
        url = reverse('admin-category-list')
        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_create_category_admin(self, admin_client):
        """Test admin creating category."""
        url = reverse('admin-category-list')
        data = {'name': 'New Category', 'description': 'Description', 'color': '#FF6B35', 'is_active': True, 'order': 1}
        response = admin_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == 'New Category'

    def test_list_categories_non_admin(self, api_client, blog_category):
        """Test non-admin cannot access admin categories."""
        url = reverse('admin-category-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminArticleViewSet:
    """Tests for AdminArticleViewSet."""

    def test_list_articles_admin(self, admin_client, article):
        """Test admin listing all articles."""
        url = reverse('admin-article-list')
        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_create_article_admin(self, admin_client, blog_category):
        """Test admin creating article."""
        url = reverse('admin-article-list')
        data = {
            'title': 'Admin Article',
            'excerpt': 'Excerpt',
            'content': 'Content',
            'category': blog_category.pk,
            'status': 'published',
        }
        response = admin_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'Admin Article'
        assert response.data['author'] == admin_client.credentials()  # author set to request.user

    def test_publish_article_sets_published_at(self, admin_client, admin_user, blog_category):
        """Test publishing article sets published_at."""
        from apps.blog.models import Article
        article = Article.objects.create(
            title='Draft Article',
            slug='draft-article',
            excerpt='Excerpt',
            content='Content',
            author=admin_user,
            category=blog_category,
            status='draft',
        )
        url = reverse('admin-article-detail', kwargs={'pk': article.pk})
        response = admin_client.patch(url, {'status': 'published'}, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'published'
        assert response.data['published_at'] is not None


@pytest.mark.django_db
class TestAdminCommentViewSet:
    """Tests for AdminCommentViewSet."""

    def test_list_comments_admin(self, admin_client, article):
        """Test admin listing all comments."""
        from apps.blog.models import Comment
        Comment.objects.create(article=article, name='Commenter', email='c@e.com', content='Comment', status='pending', ip_address='1.1.1.1')
        url = reverse('admin-comment-list')
        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_approve_comment_action(self, admin_client, article):
        """Test approve comment action."""
        from apps.blog.models import Comment
        comment = Comment.objects.create(article=article, name='Commenter', email='c@e.com', content='Comment', status='pending', ip_address='1.1.1.1')
        url = reverse('admin-comment-approve', kwargs={'pk': comment.pk})
        response = admin_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['detail'] == 'Comment approved.'
        comment.refresh_from_db()
        assert comment.status == 'approved'

    def test_reject_comment_action(self, admin_client, article):
        """Test reject comment action."""
        from apps.blog.models import Comment
        comment = Comment.objects.create(article=article, name='Commenter', email='c@e.com', content='Comment', status='pending', ip_address='1.1.1.1')
        url = reverse('admin-comment-reject', kwargs={'pk': comment.pk})
        response = admin_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['detail'] == 'Comment rejected.'
        comment.refresh_from_db()
        assert comment.status == 'rejected'

    def test_mark_spam_action(self, admin_client, article):
        """Test mark spam action."""
        from apps.blog.models import Comment
        comment = Comment.objects.create(article=article, name='Spammer', email='s@e.com', content='Spam', status='pending', ip_address='1.1.1.1')
        url = reverse('admin-comment-mark-spam', kwargs={'pk': comment.pk})
        response = admin_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['detail'] == 'Comment marked as spam.'
        comment.refresh_from_db()
        assert comment.status == 'spam'