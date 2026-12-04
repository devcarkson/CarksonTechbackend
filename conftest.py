"""
Pytest configuration and shared fixtures for CarksonTech tests.
"""

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


@pytest.fixture(scope='session')
def django_db_setup():
    """Configure database for tests."""
    settings.DATABASES['default'] = {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }


@pytest.fixture
def api_client():
    """Unauthenticated API client."""
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, user):
    """Authenticated API client with JWT token."""
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    """Authenticated admin API client with JWT token."""
    refresh = RefreshToken.for_user(admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def user(db):
    """Create a regular user."""
    return User.objects.create_user(
        email='test@example.com',
        password='testpass123',
        first_name='Test',
        last_name='User',
    )


@pytest.fixture
def admin_user(db):
    """Create an admin user."""
    return User.objects.create_superuser(
        email='admin@example.com',
        password='adminpass123',
        first_name='Admin',
        last_name='User',
    )


@pytest.fixture
def company_info(db):
    """Create company info singleton."""
    from apps.company.models import CompanyInfo
    return CompanyInfo.objects.create(
        name='CarksonTech',
        tagline='Technology Solutions for a Digital World',
        description='We build custom software, web applications, and digital products.',
        mission='To empower businesses with technology that solves real problems.',
        vision='To be the technology partner of choice for innovative businesses.',
        founded_year=2020,
        employees_count='10-50',
        projects_completed='100+',
        client_satisfaction='98%',
        email='hello@carksontech.com',
        phone='+44 20 1234 5678',
        address='123 Tech Street, London, UK',
        whatsapp_number='447000000000',
        linkedin_url='https://linkedin.com/company/carksontech',
        twitter_url='https://twitter.com/carksontech',
        github_url='https://github.com/carksontech',
    )


@pytest.fixture
def team_member(db, company_info):
    """Create a team member."""
    from apps.company.models import TeamMember
    return TeamMember.objects.create(
        name='John Doe',
        role='Founder & CEO',
        bio='Experienced technology leader with a passion for building great products.',
        linkedin_url='https://linkedin.com/in/johndoe',
        twitter_url='https://twitter.com/johndoe',
        github_url='https://github.com/johndoe',
        email='john@carksontech.com',
        order=1,
        is_active=True,
        is_featured=True,
        skills=['Python', 'Django', 'React', 'Leadership'],
    )


@pytest.fixture
def service_category(db):
    """Create a service category."""
    from apps.services.models import ServiceCategory
    return ServiceCategory.objects.create(
        name='Development',
        slug='development',
        description='Software development services',
        icon='code',
        color='#FF6B35',
        order=1,
        is_active=True,
    )


@pytest.fixture
def service(db, service_category):
    """Create a service."""
    from apps.services.models import Service
    return Service.objects.create(
        name='Custom Software Development',
        slug='custom-software-development',
        short_description='Tailored software solutions for your business needs.',
        description='We build custom software that fits your exact requirements.',
        full_description='<p>Full description here</p>',
        icon='code',
        color='#FF6B35',
        category=service_category,
        is_featured=True,
        is_active=True,
        order=1,
        starting_price='£5,000',
        features='Feature 1\nFeature 2\nFeature 3',
        capabilities='Capability 1\nCapability 2',
        process_steps='Step 1\nStep 2\nStep 3',
        faqs='[{"question": "Q1?", "answer": "A1"}]',
        meta_title='Custom Software Development | CarksonTech',
        meta_description='Professional custom software development services.',
    )


@pytest.fixture
def project_category(db):
    """Create a project category."""
    from apps.portfolio.models import ProjectCategory
    return ProjectCategory.objects.create(
        name='Web Applications',
        slug='web-applications',
        description='Custom web application development',
        icon='globe',
        color='#00C9A7',
        order=1,
        is_active=True,
    )


@pytest.fixture
def project(db, project_category):
    """Create a project."""
    from apps.portfolio.models import Project
    return Project.objects.create(
        title='E-commerce Platform',
        slug='ecommerce-platform',
        category=project_category,
        short_description='A modern e-commerce platform for retail.',
        description='Full description of the project.',
        challenge='Client needed a scalable e-commerce solution.',
        solution='Built a custom platform with Django and React.',
        results='Increased sales by 150% in first quarter.',
        client='RetailCorp',
        project_url='https://example.com',
        github_url='https://github.com/example',
        is_featured=True,
        is_active=True,
        order=1,
        technologies=['Django', 'React', 'PostgreSQL', 'Redis'],
        meta_title='E-commerce Platform | CarksonTech Portfolio',
        meta_description='Custom e-commerce platform development.',
    )


@pytest.fixture
def product_category(db):
    """Create a product category."""
    from apps.products.models import ProductCategory
    return ProductCategory.objects.create(
        name='SaaS Products',
        slug='saas-products',
        description='Software as a Service products',
        icon='cloud',
        order=1,
        is_active=True,
    )


@pytest.fixture
def product(db, product_category):
    """Create a product."""
    from apps.products.models import Product
    return Product.objects.create(
        name='ProjectFlow',
        slug='projectflow',
        category=product_category,
        short_description='Project management for modern teams.',
        description='A comprehensive project management tool.',
        features='Task management\nTeam collaboration\nTime tracking\nReporting',
        pricing='Starting at £10/user/month',
        status='active',
        is_featured=True,
        is_active=True,
        order=1,
        website_url='https://projectflow.example.com',
        documentation_url='https://docs.projectflow.example.com',
        meta_title='ProjectFlow | CarksonTech Products',
        meta_description='Project management software for teams.',
    )


@pytest.fixture
def blog_category(db):
    """Create a blog category."""
    from apps.blog.models import Category
    return Category.objects.create(
        name='Technology',
        slug='technology',
        description='Technology articles and insights',
        color='#FF6B35',
        is_active=True,
        order=1,
    )


@pytest.fixture
def blog_tag(db):
    """Create a blog tag."""
    from apps.blog.models import Tag
    return Tag.objects.create(
        name='Django',
        slug='django',
        color='#00C9A7',
    )


@pytest.fixture
def article(db, admin_user, blog_category, blog_tag):
    """Create a blog article."""
    from apps.blog.models import Article
    from django.utils import timezone
    article = Article.objects.create(
        title='Building Modern Web Applications with Django and React',
        slug='building-modern-web-applications-django-react',
        excerpt='Learn how to build scalable web applications using Django REST Framework and React.',
        content='Full article content here...',
        author=admin_user,
        category=blog_category,
        status='published',
        is_featured=True,
        allow_comments=True,
        published_at=timezone.now(),
        meta_title='Building Modern Web Apps with Django and React',
        meta_description='Guide to building modern web applications with Django and React.',
    )
    article.tags.add(blog_tag)
    return article


@pytest.fixture
def enquiry(db):
    """Create an enquiry."""
    from apps.enquiries.models import Enquiry
    return Enquiry.objects.create(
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


@pytest.fixture
def newsletter_subscriber(db):
    """Create a newsletter subscriber."""
    from apps.enquiries.models import NewsletterSubscriber
    from django.utils import timezone
    return NewsletterSubscriber.objects.create(
        email='subscriber@example.com',
        name='Subscriber',
        is_active=True,
        confirmed_at=timezone.now(),
        ip_address='127.0.0.1',
    )