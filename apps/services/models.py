"""
Services models for CarksonTech.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.company.models import TimeStampedModel


class ServiceCategory(TimeStampedModel):
    """Service category model."""

    name = models.CharField(_('name'), max_length=100)
    slug = models.SlugField(_('slug'), max_length=100, unique=True)
    description = models.TextField(_('description'), blank=True)
    icon = models.CharField(_('icon name'), max_length=100, help_text=_('Lucide icon name'), blank=True)
    color = models.CharField(_('accent color'), max_length=50, blank=True, help_text=_('Tailwind color class'))
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('service category')
        verbose_name_plural = _('service categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Service(TimeStampedModel):
    """Service model."""

    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True)
    category = models.ForeignKey(
        ServiceCategory, on_delete=models.SET_NULL, related_name='services',
        blank=True, null=True
    )
    short_description = models.TextField(_('short description'), max_length=500)
    full_description = models.TextField(_('full description'), blank=True)
    icon = models.CharField(_('icon name'), max_length=100, help_text=_('Lucide icon name'), blank=True)
    color = models.CharField(_('accent color'), max_length=50, blank=True, help_text=_('Tailwind color class'))
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    meta_title = models.CharField(_('meta title'), max_length=60, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=160, blank=True)
    og_image = models.ImageField(_('Open Graph image'), upload_to='services/', blank=True, null=True)

    class Meta:
        verbose_name = _('service')
        verbose_name_plural = _('services')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class ServiceCapability(TimeStampedModel):
    """Service capability/feature model."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='capabilities')
    name = models.CharField(_('name'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('service capability')
        verbose_name_plural = _('service capabilities')
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.service.name} - {self.name}'


class ServiceFeature(TimeStampedModel):
    """Service feature/benefit model."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='features')
    name = models.CharField(_('name'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('service feature')
        verbose_name_plural = _('service features')
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.service.name} - {self.name}'


class ProcessStep(TimeStampedModel):
    """Process step model for service delivery process."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='process_steps', blank=True, null=True)
    step_number = models.CharField(_('step number'), max_length=10)
    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'))
    icon = models.CharField(_('icon name'), max_length=100, help_text=_('Lucide icon name'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('process step')
        verbose_name_plural = _('process steps')
        ordering = ['order', 'step_number']

    def __str__(self):
        return f'{self.step_number}. {self.title}'