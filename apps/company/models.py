"""
Company models for CarksonTech.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    """Abstract model with created and updated timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class CompanyInfo(TimeStampedModel):
    """Singleton model for company information."""

    name = models.CharField(_('company name'), max_length=200, default='CarksonTech')
    tagline = models.CharField(_('tagline'), max_length=300, blank=True)
    description = models.TextField(_('description'), blank=True)
    mission = models.TextField(_('mission statement'), blank=True)
    vision = models.TextField(_('vision statement'), blank=True)
    founded_year = models.PositiveIntegerField(_('year founded'), null=True, blank=True)
    email = models.EmailField(_('contact email'), blank=True)
    phone = models.CharField(_('phone number'), max_length=50, blank=True)
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    country = models.CharField(_('country'), max_length=100, blank=True)
    postal_code = models.CharField(_('postal code'), max_length=20, blank=True)
    logo = models.ImageField(_('logo'), upload_to='company/', blank=True, null=True)
    favicon = models.ImageField(_('favicon'), upload_to='company/', blank=True, null=True)
    whatsapp_number = models.CharField(_('WhatsApp number'), max_length=20, blank=True, help_text=_('International format without + or spaces'))
    linkedin_url = models.URLField(_('LinkedIn URL'), blank=True)
    twitter_url = models.URLField(_('Twitter/X URL'), blank=True)
    github_url = models.URLField(_('GitHub URL'), blank=True)
    meta_title = models.CharField(_('meta title'), max_length=60, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=160, blank=True)
    og_image = models.ImageField(_('Open Graph image'), upload_to='company/', blank=True, null=True)

    class Meta:
        verbose_name = _('company info')
        verbose_name_plural = _('company info')

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Ensure singleton - only one instance allowed
        if not self.pk and CompanyInfo.objects.exists():
            raise ValueError(_('Only one CompanyInfo instance is allowed.'))
        super().save(*args, **kwargs)

    @classmethod
    def get_instance(cls):
        """Get or create the singleton instance."""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj


class TeamMember(TimeStampedModel):
    """Team member model."""

    ROLE_CHOICES = [
        ('leadership', _('Leadership')),
        ('engineering', _('Engineering')),
        ('design', _('Design')),
        ('product', _('Product')),
        ('operations', _('Operations')),
        ('sales', _('Sales & Marketing')),
    ]

    name = models.CharField(_('name'), max_length=200)
    role = models.CharField(_('role'), max_length=50, choices=ROLE_CHOICES)
    title = models.CharField(_('title'), max_length=200)
    bio = models.TextField(_('biography'), blank=True)
    photo = models.ImageField(_('photo'), upload_to='team/', blank=True, null=True)
    email = models.EmailField(_('email'), blank=True)
    linkedin_url = models.URLField(_('LinkedIn URL'), blank=True)
    twitter_url = models.URLField(_('Twitter/X URL'), blank=True)
    github_url = models.URLField(_('GitHub URL'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('team member')
        verbose_name_plural = _('team members')
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.name} - {self.title}'


class Value(TimeStampedModel):
    """Company value model."""

    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'))
    icon = models.CharField(_('icon name'), max_length=100, help_text=_('Lucide icon name'))
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('value')
        verbose_name_plural = _('values')
        ordering = ['order', 'title']

    def __str__(self):
        return self.title


class Testimonial(TimeStampedModel):
    """Client testimonial model."""

    client_name = models.CharField(_('client name'), max_length=200)
    client_title = models.CharField(_('client title'), max_length=200)
    client_company = models.CharField(_('client company'), max_length=200, blank=True)
    content = models.TextField(_('testimonial content'))
    rating = models.PositiveSmallIntegerField(_('rating'), default=5, help_text=_('1-5 stars'))
    photo = models.ImageField(_('client photo'), upload_to='testimonials/', blank=True, null=True)
    company_logo = models.ImageField(_('company logo'), upload_to='testimonials/', blank=True, null=True)
    is_featured = models.BooleanField(_('featured'), default=False)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('testimonial')
        verbose_name_plural = _('testimonials')
        ordering = ['-is_featured', 'order', '-created_at']

    def __str__(self):
        return f'{self.client_name} - {self.client_company}'