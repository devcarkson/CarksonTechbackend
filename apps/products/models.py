"""
Products models for CarksonTech.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.company.models import TimeStampedModel


class ProductCategory(TimeStampedModel):
    """Product category model."""

    name = models.CharField(_('name'), max_length=100)
    slug = models.SlugField(_('slug'), max_length=100, unique=True)
    description = models.TextField(_('description'), blank=True)
    icon = models.CharField(_('icon name'), max_length=100, help_text=_('Lucide icon name'), blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('product category')
        verbose_name_plural = _('product categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    """Product model."""

    STATUS_CHOICES = [
        ('development', _('In Development')),
        ('beta', _('Beta')),
        ('available', _('Available')),
        ('deprecated', _('Deprecated')),
    ]

    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True)
    category = models.ForeignKey(
        ProductCategory, on_delete=models.SET_NULL, related_name='products',
        blank=True, null=True
    )
    short_description = models.TextField(_('short description'), max_length=500)
    description = models.TextField(_('description'), blank=True)
    image = models.ImageField(_('main image'), upload_to='products/', blank=True, null=True)
    gallery_images = models.ManyToManyField(
        'ProductImage', related_name='products', blank=True
    )
    features = models.TextField(
        _('features'),
        help_text=_('Comma-separated list of features'),
        blank=True
    )
    pricing = models.CharField(_('pricing'), max_length=100, blank=True, help_text=_('e.g., "Starting at $49/month"'))
    website_url = models.URLField(_('product website URL'), blank=True)
    documentation_url = models.URLField(_('documentation URL'), blank=True)
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='development')
    is_featured = models.BooleanField(_('featured'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    order = models.PositiveIntegerField(_('display order'), default=0)
    meta_title = models.CharField(_('meta title'), max_length=60, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=160, blank=True)
    og_image = models.ImageField(_('Open Graph image'), upload_to='products/', blank=True, null=True)

    class Meta:
        verbose_name = _('product')
        verbose_name_plural = _('products')
        ordering = ['-is_featured', 'order', 'name']

    def __str__(self):
        return self.name

    def get_features_list(self):
        """Return features as a list."""
        if self.features:
            return [f.strip() for f in self.features.split(',') if f.strip()]
        return []


class ProductImage(TimeStampedModel):
    """Additional product gallery images."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(_('image'), upload_to='products/gallery/')
    caption = models.CharField(_('caption'), max_length=200, blank=True)
    order = models.PositiveIntegerField(_('display order'), default=0)

    class Meta:
        verbose_name = _('product image')
        verbose_name_plural = _('product images')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f'{self.product.name} - Image {self.order}'