"""
Admin configuration for blog app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

from .models import Category, Tag, Article, ArticleImage, Comment


class ArticleImageInline(admin.TabularInline):
    """Inline for article images."""

    model = ArticleImage
    extra = 0
    fields = ['image', 'caption', 'alt_text', 'order']
    ordering = ['order']


class CommentInline(admin.TabularInline):
    """Inline for article comments."""

    model = Comment
    extra = 0
    readonly_fields = ['name', 'email', 'website', 'content', 'status', 'ip_address', 'created_at']
    fields = ['name', 'email', 'website', 'content', 'status']
    ordering = ['-created_at']
    can_delete = False


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for Category model."""

    list_display = ['name', 'slug', 'color', 'is_active', 'order', 'articles_count', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['order', 'is_active']
    ordering = ['order', 'name']

    def articles_count(self, obj):
        return obj.articles.count()
    articles_count.short_description = _('Articles')


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Admin for Tag model."""

    list_display = ['name', 'slug', 'color', 'articles_count', 'created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']

    def articles_count(self, obj):
        return obj.articles.count()
    articles_count.short_description = _('Articles')


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """Admin for Article model."""

    list_display = ['title', 'slug', 'author', 'category', 'status', 'is_featured', 'views_count', 'published_at', 'created_at']
    list_filter = ['status', 'is_featured', 'category', 'tags', 'author', 'published_at', 'created_at']
    search_fields = ['title', 'slug', 'excerpt', 'content']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['status', 'is_featured']
    ordering = ['-published_at', '-created_at']
    date_hierarchy = 'published_at'
    filter_horizontal = ['tags']
    inlines = [ArticleImageInline, CommentInline]

    fieldsets = (
        (_('Content'), {
            'fields': ('title', 'slug', 'excerpt', 'content', 'featured_image')
        }),
        (_('Publishing'), {
            'fields': ('status', 'is_featured', 'allow_comments', 'published_at', 'author', 'category', 'tags')
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description', 'og_title', 'og_description', 'og_image'),
            'classes': ('collapse',)
        }),
        (_('Statistics'), {
            'fields': ('views_count',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['views_count', 'created_at', 'updated_at']

    actions = ['publish_articles', 'unpublish_articles', 'feature_articles', 'unfeature_articles']

    def publish_articles(self, request, queryset):
        queryset.update(status='published', published_at=timezone.now())
    publish_articles.short_description = _('Publish selected articles')

    def unpublish_articles(self, request, queryset):
        queryset.update(status='draft', published_at=None)
    unpublish_articles.short_description = _('Unpublish selected articles')

    def feature_articles(self, request, queryset):
        queryset.update(is_featured=True)
    feature_articles.short_description = _('Feature selected articles')

    def unfeature_articles(self, request, queryset):
        queryset.update(is_featured=False)
    unfeature_articles.short_description = _('Unfeature selected articles')


@admin.register(ArticleImage)
class ArticleImageAdmin(admin.ModelAdmin):
    """Admin for ArticleImage model."""

    list_display = ['article', 'image', 'caption', 'order', 'created_at']
    list_filter = ['created_at']
    search_fields = ['article__title', 'caption']
    ordering = ['article', 'order']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin for Comment model."""

    list_display = ['article', 'name', 'email', 'status', 'is_reply', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'email', 'content', 'article__title']
    readonly_fields = ['article', 'parent', 'name', 'email', 'website', 'content', 'ip_address', 'user_agent', 'created_at', 'updated_at']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'

    actions = ['approve_comments', 'mark_spam', 'reject_comments']

    def approve_comments(self, request, queryset):
        queryset.update(status='approved')
    approve_comments.short_description = _('Approve selected comments')

    def mark_spam(self, request, queryset):
        queryset.update(status='spam')
    mark_spam.short_description = _('Mark selected comments as spam')

    def reject_comments(self, request, queryset):
        queryset.update(status='rejected')
    reject_comments.short_description = _('Reject selected comments')