"""
Admin configuration for portfolio app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import ProjectCategory, Project, ProjectImage, Industry, IndustryCaseStudy


class ProjectImageInline(admin.TabularInline):
    """Inline admin for ProjectImage."""

    model = ProjectImage
    extra = 1
    fields = ('image', 'caption', 'order')
    ordering = ('order', 'created_at')


@admin.register(ProjectCategory)
class ProjectCategoryAdmin(admin.ModelAdmin):
    """Admin interface for ProjectCategory."""

    list_display = ('name', 'slug', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Admin interface for Project."""

    list_display = ('name', 'slug', 'category', 'is_featured', 'is_active', 'completion_date', 'order', 'created_at')
    list_filter = ('category', 'is_featured', 'is_active', 'completion_date', 'created_at')
    search_fields = ('name', 'slug', 'short_description', 'description', 'technologies')
    list_editable = ('is_featured', 'is_active', 'order')
    ordering = ('-is_featured', 'order', '-completion_date', 'name')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProjectImageInline]

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'category', 'short_description', 'description')
        }),
        (_('Media'), {
            'fields': ('image', 'gallery_images')
        }),
        (_('Details'), {
            'fields': ('technologies', 'contribution', 'live_url', 'github_url', 'completion_date')
        }),
        (_('Display'), {
            'fields': ('is_featured', 'is_active', 'order')
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description', 'og_image'),
            'classes': ('collapse',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    """Admin interface for ProjectImage."""

    list_display = ('project', 'caption', 'order', 'created_at')
    list_filter = ('project', 'created_at')
    search_fields = ('project__name', 'caption')
    list_editable = ('order',)
    ordering = ('project', 'order', 'created_at')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    """Admin interface for Industry."""

    list_display = ('name', 'slug', 'icon', 'color', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'short_description', 'full_description')
    list_editable = ('order', 'is_active')
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'short_description', 'full_description')
        }),
        (_('Appearance'), {
            'fields': ('icon', 'color')
        }),
        (_('Content'), {
            'fields': ('challenges', 'solutions')
        }),
        (_('Display'), {
            'fields': ('order', 'is_active')
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description', 'og_image'),
            'classes': ('collapse',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


class IndustryCaseStudyInline(admin.TabularInline):
    """Inline admin for IndustryCaseStudy."""

    model = IndustryCaseStudy
    extra = 1
    fields = ('name', 'description', 'technologies', 'live_url', 'order', 'is_active')
    ordering = ('order', 'name')


@admin.register(IndustryCaseStudy)
class IndustryCaseStudyAdmin(admin.ModelAdmin):
    """Admin interface for IndustryCaseStudy."""

    list_display = ('name', 'industry', 'order', 'is_active', 'created_at')
    list_filter = ('industry', 'is_active', 'created_at')
    search_fields = ('name', 'description', 'technologies')
    list_editable = ('order', 'is_active')
    ordering = ('industry', 'order', 'name')
    readonly_fields = ('created_at', 'updated_at')