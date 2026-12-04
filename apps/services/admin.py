"""
Admin configuration for services app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Service, ServiceCapability, ServiceFeature, ProcessStep


class ServiceCapabilityInline(admin.TabularInline):
    """Inline admin for ServiceCapability."""

    model = ServiceCapability
    extra = 1
    fields = ('name', 'description', 'order', 'is_active')
    ordering = ('order', 'name')


class ServiceFeatureInline(admin.TabularInline):
    """Inline admin for ServiceFeature."""

    model = ServiceFeature
    extra = 1
    fields = ('name', 'description', 'order', 'is_active')
    ordering = ('order', 'name')


class ProcessStepInline(admin.TabularInline):
    """Inline admin for ProcessStep."""

    model = ProcessStep
    extra = 1
    fields = ('step_number', 'title', 'description', 'icon', 'order', 'is_active')
    ordering = ('order', 'step_number')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """Admin interface for Service."""

    list_display = ('name', 'slug', 'order', 'is_featured', 'is_active', 'created_at')
    list_filter = ('is_featured', 'is_active', 'created_at')
    search_fields = ('name', 'slug', 'short_description', 'full_description')
    list_editable = ('order', 'is_featured', 'is_active')
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ServiceCapabilityInline, ServiceFeatureInline, ProcessStepInline]

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'short_description', 'full_description')
        }),
        (_('Appearance'), {
            'fields': ('icon', 'color')
        }),
        (_('Display'), {
            'fields': ('order', 'is_featured', 'is_active')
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


@admin.register(ServiceCapability)
class ServiceCapabilityAdmin(admin.ModelAdmin):
    """Admin interface for ServiceCapability."""

    list_display = ('name', 'service', 'order', 'is_active', 'created_at')
    list_filter = ('service', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('service', 'order', 'name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ServiceFeature)
class ServiceFeatureAdmin(admin.ModelAdmin):
    """Admin interface for ServiceFeature."""

    list_display = ('name', 'service', 'order', 'is_active', 'created_at')
    list_filter = ('service', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('service', 'order', 'name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    """Admin interface for ProcessStep."""

    list_display = ('step_number', 'title', 'service', 'order', 'is_active', 'created_at')
    list_filter = ('service', 'is_active', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('service', 'order', 'step_number')
    readonly_fields = ('created_at', 'updated_at')