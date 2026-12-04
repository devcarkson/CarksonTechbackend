"""
Admin configuration for company app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import CompanyInfo, TeamMember, Value, Testimonial


@admin.register(CompanyInfo)
class CompanyInfoAdmin(admin.ModelAdmin):
    """Admin interface for CompanyInfo singleton."""

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'tagline', 'description', 'mission', 'vision', 'founded_year')
        }),
        (_('Contact Details'), {
            'fields': ('email', 'phone', 'address', 'city', 'country', 'postal_code')
        }),
        (_('Branding'), {
            'fields': ('logo', 'favicon', 'og_image')
        }),
        (_('Social Links'), {
            'fields': ('whatsapp_number', 'linkedin_url', 'twitter_url', 'github_url')
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    readonly_fields = ('created_at', 'updated_at')

    def has_add_permission(self, request):
        # Only allow adding if no instance exists
        return not CompanyInfo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of singleton
        return False


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    """Admin interface for TeamMember."""

    list_display = ('name', 'title', 'role', 'order', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'created_at')
    search_fields = ('name', 'title', 'bio')
    list_editable = ('order', 'is_active')
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('name', 'role', 'title', 'bio', 'photo')
        }),
        (_('Contact & Social'), {
            'fields': ('email', 'linkedin_url', 'twitter_url', 'github_url'),
            'classes': ('collapse',),
        }),
        (_('Display'), {
            'fields': ('order', 'is_active')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(Value)
class ValueAdmin(admin.ModelAdmin):
    """Admin interface for Value."""

    list_display = ('title', 'icon', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('order', 'title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    """Admin interface for Testimonial."""

    list_display = ('client_name', 'client_title', 'client_company', 'rating', 'is_featured', 'order', 'is_active', 'created_at')
    list_filter = ('is_featured', 'is_active', 'rating', 'created_at')
    search_fields = ('client_name', 'client_title', 'client_company', 'content')
    list_editable = ('is_featured', 'order', 'is_active')
    ordering = ('-is_featured', 'order', '-created_at')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (None, {
            'fields': ('client_name', 'client_title', 'client_company', 'content', 'rating')
        }),
        (_('Media'), {
            'fields': ('photo', 'company_logo'),
            'classes': ('collapse',),
        }),
        (_('Display'), {
            'fields': ('is_featured', 'order', 'is_active')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )