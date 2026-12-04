"""
Portfolio models for CarksonTech.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.company.models import TimeStampedModel


class ProjectCategory(TimeStampedModel):
    """Project category model."""

    name = models.CharField(_('name'), max_length=100)
    slug = models.SlugField(_('slug'), max_length=100, unique=True)
    description = models.TextField(_('description'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('project category')
        verbose_name_plural = _('project categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Project(TimeStampedModel):
    """Project/Portfolio item model."""

    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True)
    category = models.ForeignKey(
        ProjectCategory, on_delete=models.SET_NULL, related_name='projects',
        blank=True, null=True
    )
    short_description = models.TextField(_('short description'), max_length=500)
    description = models.TextField(_('description'), blank=True)
    image = models.ImageField(_('main image'), upload_to='projects/', blank=True, null=True)
    gallery_images = models.ManyToManyField(
        'ProjectImage', related_name='projects', blank=True
    )
    technologies = models.TextField(
        _('technologies'),
        help_text=_('Comma-separated list of technologies'),
        blank=True
    )
    contribution = models.TextField(_('contribution'), blank=True)
    live_url = models.URLField(_('live URL'), blank=True)
    github_url = models.URLField(_('GitHub URL'), blank=True)
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    completion_date = models.DateField(_('completion date'), blank=True, null=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    meta_title = models.CharField(_('meta title'), max_length=60, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=160, blank=True)
    og_image = models.ImageField(_('Open Graph image'), upload_to='projects/', blank=True, null=True)

    class Meta:
        verbose_name = _('project')
        verbose_name_plural = _('projects')
        ordering = ['-is_featured', 'order', '-completion_date', 'name']

    def __str__(self):
        return self.name

    def get_technologies_list(self):
        """Return technologies as a list."""
        if self.technologies:
            return [t.strip() for t in self.technologies.split(',') if t.strip()]
        return []


class ProjectImage(TimeStampedModel):
    """Additional project gallery images."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(_('image'), upload_to='projects/gallery/')
    caption = models.CharField(_('caption'), max_length=200, blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)

    class Meta:
        verbose_name = _('project image')
        verbose_name_plural = _('project images')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f'{self.project.name} - Image {self.order}'


class Industry(TimeStampedModel):
    """Industry sector model."""

    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True)
    short_description = models.TextField(_('short description'), max_length=500)
    full_description = models.TextField(_('full description'), blank=True)
    icon = models.CharField(_('icon name'), max_length=100, help_text=_('Lucide icon name'))
    color = models.CharField(_('accent color'), max_length=50, help_text=_('Tailwind color class'))
    challenges = models.TextField(
        _('challenges'),
        help_text=_('Comma-separated list of challenges'),
        blank=True
    )
    solutions = models.TextField(
        _('solutions'),
        help_text=_('Comma-separated list of solutions'),
        blank=True
    )
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    meta_title = models.CharField(_('meta title'), max_length=60, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=160, blank=True)
    og_image = models.ImageField(_('Open Graph image'), upload_to='industries/', blank=True, null=True)

    class Meta:
        verbose_name = _('industry')
        verbose_name_plural = _('industries')
        ordering = ['-is_featured', 'order', 'name']

    def __str__(self):
        return self.name

    def get_challenges_list(self):
        """Return challenges as a list."""
        if self.challenges:
            return [c.strip() for c in self.challenges.split(',') if c.strip()]
        return []

    def get_solutions_list(self):
        """Return solutions as a list."""
        if self.solutions:
            return [s.strip() for s in self.solutions.split(',') if s.strip()]
        return []


class IndustryCaseStudy(TimeStampedModel):
    """Case study for an industry."""

    industry = models.ForeignKey(Industry, on_delete=models.CASCADE, related_name='case_studies')
    name = models.CharField(_('name'), max_length=200)
    description = models.TextField(_('description'))
    technologies = models.TextField(
        _('technologies'),
        help_text=_('Comma-separated list of technologies'),
        blank=True
    )
    live_url = models.URLField(_('live URL'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('industry case study')
        verbose_name_plural = _('industry case studies')
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.industry.name} - {self.name}'

    def get_technologies_list(self):
        """Return technologies as a list."""
        if self.technologies:
            return [t.strip() for t in self.technologies.split(',') if t.strip()]
        return []