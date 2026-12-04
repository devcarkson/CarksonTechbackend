"""
Blog models for CarksonTech.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.urls import reverse
from django.utils.text import slugify

from apps.company.models import TimeStampedModel


class Category(TimeStampedModel):
    """Blog category model."""

    name = models.CharField(_('name'), max_length=100, unique=True)
    slug = models.SlugField(_('slug'), max_length=120, unique=True)
    description = models.TextField(_('description'), blank=True)
    color = models.CharField(_('color'), max_length=7, default='#FF6B35', help_text=_('Hex color code'))
    is_active = models.BooleanField(_('active'), default=True)
    order = models.PositiveIntegerField(_('order'), default=0)

    class Meta:
        verbose_name = _('category')
        verbose_name_plural = _('categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('blog:category-detail', kwargs={'slug': self.slug})


class Tag(TimeStampedModel):
    """Blog tag model."""

    name = models.CharField(_('name'), max_length=50, unique=True)
    slug = models.SlugField(_('slug'), max_length=60, unique=True)
    color = models.CharField(_('color'), max_length=7, default='#00C9A7', help_text=_('Hex color code'))

    class Meta:
        verbose_name = _('tag')
        verbose_name_plural = _('tags')
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Article(TimeStampedModel):
    """Blog article model."""

    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('published', _('Published')),
        ('archived', _('Archived')),
    ]

    title = models.CharField(_('title'), max_length=300)
    slug = models.SlugField(_('slug'), max_length=320, unique=True)
    excerpt = models.TextField(_('excerpt'), max_length=500, help_text=_('Short summary for listings'))
    content = models.TextField(_('content'))
    featured_image = models.ImageField(_('featured image'), upload_to='blog/featured/', blank=True, null=True)
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='draft')
    is_featured = models.BooleanField(_('featured'), default=False)
    allow_comments = models.BooleanField(_('allow comments'), default=True)
    views_count = models.PositiveIntegerField(_('views count'), default=0)
    published_at = models.DateTimeField(_('published at'), blank=True, null=True)

    # Relationships
    author = models.ForeignKey('core.User', on_delete=models.SET_NULL, related_name='articles', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, related_name='articles', blank=True, null=True)
    tags = models.ManyToManyField(Tag, related_name='articles', blank=True)

    # SEO
    meta_title = models.CharField(_('meta title'), max_length=60, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=160, blank=True)
    og_title = models.CharField(_('Open Graph title'), max_length=60, blank=True)
    og_description = models.CharField(_('Open Graph description'), max_length=160, blank=True)
    og_image = models.ImageField(_('Open Graph image'), upload_to='blog/og/', blank=True, null=True)

    class Meta:
        verbose_name = _('article')
        verbose_name_plural = _('articles')
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['status', 'published_at']),
            models.Index(fields=['slug']),
            models.Index(fields=['is_featured']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.status == 'published' and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('blog:article-detail', kwargs={'slug': self.slug})

    @property
    def is_published(self):
        return self.status == 'published' and self.published_at is not None

    @property
    def reading_time(self):
        """Estimate reading time in minutes."""
        word_count = len(self.content.split())
        return max(1, round(word_count / 200))

    def get_features_list(self):
        """Return features as a list."""
        return [f.strip() for f in self.content.split('\n') if f.strip()]


class ArticleImage(TimeStampedModel):
    """Additional images for articles."""

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(_('image'), upload_to='blog/images/')
    caption = models.CharField(_('caption'), max_length=300, blank=True)
    alt_text = models.CharField(_('alt text'), max_length=200, blank=True)
    order = models.PositiveIntegerField(_('order'), default=0)

    class Meta:
        verbose_name = _('article image')
        verbose_name_plural = _('article images')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f'{self.article.title} - Image {self.order}'


class Comment(TimeStampedModel):
    """Article comment model."""

    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('approved', _('Approved')),
        ('spam', _('Spam')),
        ('rejected', _('Rejected')),
    ]

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='replies', blank=True, null=True)
    name = models.CharField(_('name'), max_length=100)
    email = models.EmailField(_('email'))
    website = models.URLField(_('website'), blank=True)
    content = models.TextField(_('content'))
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='pending')
    ip_address = models.GenericIPAddressField(_('IP address'), blank=True, null=True)
    user_agent = models.TextField(_('user agent'), blank=True)

    class Meta:
        verbose_name = _('comment')
        verbose_name_plural = _('comments')
        ordering = ['created_at']

    def __str__(self):
        return f'Comment by {self.name} on {self.article.title}'

    @property
    def is_reply(self):
        return self.parent is not None