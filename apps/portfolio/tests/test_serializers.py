"""
Tests for portfolio app serializers.
"""
import pytest

from apps.portfolio.serializers import (
    ProjectCategorySerializer,
    ProjectListSerializer,
    ProjectDetailSerializer,
    ProjectImageSerializer,
    IndustrySerializer,
    IndustryCaseStudySerializer,
    IndustryDetailSerializer,
)


@pytest.mark.django_db
class TestProjectCategorySerializer:
    """Tests for ProjectCategorySerializer."""

    def test_serialize_category(self, project_category):
        """Test serializing project category."""
        serializer = ProjectCategorySerializer(project_category)
        data = serializer.data
        assert data['name'] == 'Web Applications'
        assert data['slug'] == 'web-applications'
        assert data['icon'] == 'globe'
        assert data['color'] == '#00C9A7'
        assert data['projects_count'] == 0


@pytest.mark.django_db
class TestProjectListSerializer:
    """Tests for ProjectListSerializer."""

    def test_serialize_project_list(self, project):
        """Test serializing project list view."""
        serializer = ProjectListSerializer(project)
        data = serializer.data
        assert data['title'] == 'E-commerce Platform'
        assert data['slug'] == 'ecommerce-platform'
        assert data['short_description'] == 'A modern e-commerce platform for retail.'
        assert data['client'] == 'RetailCorp'
        assert data['is_featured'] is True
        assert data['technologies'] == ['Django', 'React', 'PostgreSQL', 'Redis']
        assert 'category' in data
        assert data['category']['name'] == 'Web Applications'


@pytest.mark.django_db
class TestProjectDetailSerializer:
    """Tests for ProjectDetailSerializer."""

    def test_serialize_project_detail(self, project):
        """Test serializing project detail view."""
        serializer = ProjectDetailSerializer(project)
        data = serializer.data
        assert data['title'] == 'E-commerce Platform'
        assert data['description'] == 'Full description of the project.'
        assert data['challenge'] == 'Client needed a scalable e-commerce solution.'
        assert data['solution'] == 'Built a custom platform with Django and React.'
        assert data['results'] == 'Increased sales by 150% in first quarter.'
        assert data['technologies_list'] == ['Django', 'React', 'PostgreSQL', 'Redis']
        assert 'category' in data
        assert 'images' in data


@pytest.mark.django_db
class TestProjectImageSerializer:
    """Tests for ProjectImageSerializer."""

    def test_serialize_project_image(self, project):
        """Test serializing project image."""
        from apps.portfolio.models import ProjectImage
        image = ProjectImage.objects.create(
            project=project,
            caption='Homepage',
            alt_text='Homepage screenshot',
            order=1,
        )
        serializer = ProjectImageSerializer(image)
        assert serializer.data['caption'] == 'Homepage'
        assert serializer.data['alt_text'] == 'Homepage screenshot'


@pytest.mark.django_db
class TestIndustrySerializer:
    """Tests for IndustrySerializer."""

    def test_serialize_industry(self):
        """Test serializing industry."""
        from apps.portfolio.models import Industry
        industry = Industry.objects.create(
            name='Healthcare',
            slug='healthcare',
            description='Healthcare technology solutions',
            icon='heart',
            color='#FF6B35',
            order=1,
            is_active=True,
        )
        serializer = IndustrySerializer(industry)
        data = serializer.data
        assert data['name'] == 'Healthcare'
        assert data['slug'] == 'healthcare'
        assert data['icon'] == 'heart'
        assert data['color'] == '#FF6B35'
        assert data['case_studies_count'] == 0


@pytest.mark.django_db
class TestIndustryCaseStudySerializer:
    """Tests for IndustryCaseStudySerializer."""

    def test_serialize_case_study(self, industry, project):
        """Test serializing industry case study."""
        from apps.portfolio.models import IndustryCaseStudy
        case_study = IndustryCaseStudy.objects.create(
            industry=industry,
            project=project,
            title='Healthcare Platform',
            description='A platform for healthcare providers.',
            key_metrics='50% faster processing',
            order=1,
        )
        serializer = IndustryCaseStudySerializer(case_study)
        assert serializer.data['title'] == 'Healthcare Platform'
        assert serializer.data['key_metrics'] == '50% faster processing'


@pytest.mark.django_db
class TestIndustryDetailSerializer:
    """Tests for IndustryDetailSerializer."""

    def test_serialize_industry_detail(self, industry, project):
        """Test serializing industry detail with case studies."""
        from apps.portfolio.models import IndustryCaseStudy
        IndustryCaseStudy.objects.create(
            industry=industry,
            project=project,
            title='Healthcare Platform',
            description='A platform for healthcare providers.',
            key_metrics='50% faster processing',
            order=1,
        )
        serializer = IndustryDetailSerializer(industry)
        data = serializer.data
        assert data['name'] == 'Healthcare'
        assert 'case_studies' in data
        assert len(data['case_studies']) == 1
        assert data['case_studies'][0]['title'] == 'Healthcare Platform'