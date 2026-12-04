"""
Tests for portfolio app models.
"""
import pytest
from django.db import IntegrityError

from apps.portfolio.models import ProjectCategory, Project, ProjectImage, Industry, IndustryCaseStudy


@pytest.mark.django_db
class TestProjectCategoryModel:
    """Tests for the ProjectCategory model."""

    def test_create_project_category(self):
        """Test creating a project category."""
        category = ProjectCategory.objects.create(
            name='Web Applications',
            slug='web-applications',
            description='Custom web application development',
            icon='globe',
            color='#00C9A7',
            order=1,
            is_active=True,
        )
        assert category.name == 'Web Applications'
        assert category.slug == 'web-applications'
        assert str(category) == 'Web Applications'

    def test_category_slug_auto_generation(self):
        """Test slug is auto-generated from name."""
        category = ProjectCategory.objects.create(
            name='Mobile Apps',
            description='Mobile application development',
        )
        assert category.slug == 'mobile-apps'

    def test_category_ordering(self):
        """Test categories ordered by order field."""
        ProjectCategory.objects.create(name='A', order=2)
        ProjectCategory.objects.create(name='B', order=1)
        categories = list(ProjectCategory.objects.all())
        assert categories[0].name == 'B'
        assert categories[1].name == 'A'


@pytest.mark.django_db
class TestProjectModel:
    """Tests for the Project model."""

    def test_create_project(self, project_category):
        """Test creating a project."""
        project = Project.objects.create(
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
        assert project.title == 'E-commerce Platform'
        assert project.client == 'RetailCorp'
        assert project.technologies == ['Django', 'React', 'PostgreSQL', 'Redis']
        assert project.is_featured is True
        assert str(project) == 'E-commerce Platform'

    def test_project_slug_auto_generation(self, project_category):
        """Test slug is auto-generated from title."""
        project = Project.objects.create(
            title='New Project',
            short_description='Short desc',
            description='Description',
            category=project_category,
        )
        assert project.slug == 'new-project'

    def test_get_technologies_list(self, project):
        """Test get_technologies_list method."""
        techs = project.get_technologies_list()
        assert techs == ['Django', 'React', 'PostgreSQL', 'Redis']

    def test_project_ordering(self, project_category):
        """Test projects ordered by order field."""
        Project.objects.create(title='A', slug='a', short_description='d', description='d', category=project_category, order=2)
        Project.objects.create(title='B', slug='b', short_description='d', description='d', category=project_category, order=1)
        projects = list(Project.objects.all())
        assert projects[0].title == 'B'
        assert projects[1].title == 'A'


@pytest.mark.django_db
class TestProjectImageModel:
    """Tests for the ProjectImage model."""

    def test_create_project_image(self, project):
        """Test creating a project image."""
        image = ProjectImage.objects.create(
            project=project,
            caption='Homepage',
            alt_text='Homepage screenshot',
            order=1,
        )
        assert image.project == project
        assert image.caption == 'Homepage'
        assert str(image) == 'E-commerce Platform - Image 1'

    def test_image_ordering(self, project):
        """Test images ordered by order field."""
        ProjectImage.objects.create(project=project, caption='A', order=2)
        ProjectImage.objects.create(project=project, caption='B', order=1)
        images = list(ProjectImage.objects.all())
        assert images[0].caption == 'B'
        assert images[1].caption == 'A'


@pytest.mark.django_db
class TestIndustryModel:
    """Tests for the Industry model."""

    def test_create_industry(self):
        """Test creating an industry."""
        industry = Industry.objects.create(
            name='Healthcare',
            slug='healthcare',
            description='Healthcare technology solutions',
            icon='heart',
            color='#FF6B35',
            order=1,
            is_active=True,
        )
        assert industry.name == 'Healthcare'
        assert industry.icon == 'heart'
        assert str(industry) == 'Healthcare'

    def test_industry_slug_auto_generation(self):
        """Test slug is auto-generated from name."""
        industry = Industry.objects.create(
            name='FinTech',
            description='Financial technology',
        )
        assert industry.slug == 'fintech'


@pytest.mark.django_db
class TestIndustryCaseStudyModel:
    """Tests for the IndustryCaseStudy model."""

    def test_create_case_study(self, industry, project):
        """Test creating an industry case study."""
        case_study = IndustryCaseStudy.objects.create(
            industry=industry,
            project=project,
            title='Healthcare Platform',
            description='A platform for healthcare providers.',
            key_metrics='50% faster processing',
            order=1,
        )
        assert case_study.title == 'Healthcare Platform'
        assert case_study.industry == industry
        assert case_study.project == project
        assert str(case_study) == 'Healthcare Platform - Healthcare'

    def test_case_study_ordering(self, industry, project):
        """Test case studies ordered by order field."""
        IndustryCaseStudy.objects.create(industry=industry, project=project, title='A', description='d', order=2)
        IndustryCaseStudy.objects.create(industry=industry, project=project, title='B', description='d', order=1)
        studies = list(IndustryCaseStudy.objects.all())
        assert studies[0].title == 'B'
        assert studies[1].title == 'A'