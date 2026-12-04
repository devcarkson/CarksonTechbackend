"""
Admin configuration for enquiries app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Enquiry, EnquiryResponse, NewsletterSubscriber


class EnquiryResponseInline(admin.TabularInline):
    """Inline for enquiry responses."""

    model = EnquiryResponse
    extra = 0
    readonly_fields = ['responder', 'created_at', 'updated_at']
    fields = ['responder', 'message', 'is_internal', 'sent_via_email', 'created_at']
    ordering = ['created_at']


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    """Admin for Enquiry model."""

    list_display = ['subject', 'name', 'email', 'enquiry_type', 'status', 'priority', 'assigned_to', 'created_at']
    list_filter = ['status', 'priority', 'enquiry_type', 'assigned_to', 'created_at']
    search_fields = ['name', 'email', 'phone', 'company', 'subject', 'message']
    readonly_fields = ['created_at', 'updated_at', 'ip_address', 'user_agent', 'referrer', 'whatsapp_url']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    inlines = [EnquiryResponseInline]

    fieldsets = (
        (_('Contact Information'), {
            'fields': ('name', 'email', 'phone', 'company')
        }),
        (_('Enquiry Details'), {
            'fields': ('enquiry_type', 'subject', 'message')
        }),
        (_('Status & Assignment'), {
            'fields': ('status', 'priority', 'assigned_to', 'notes')
        }),
        (_('Meta Information'), {
            'fields': ('ip_address', 'user_agent', 'referrer', 'created_at', 'updated_at', 'whatsapp_url'),
            'classes': ('collapse',)
        }),
    )

    actions = ['mark_as_new', 'mark_in_progress', 'mark_resolved', 'mark_spam']

    def mark_as_new(self, request, queryset):
        queryset.update(status='new')
    mark_as_new.short_description = _('Mark selected enquiries as New')

    def mark_in_progress(self, request, queryset):
        queryset.update(status='in_progress')
    mark_in_progress.short_description = _('Mark selected enquiries as In Progress')

    def mark_resolved(self, request, queryset):
        queryset.update(status='resolved')
    mark_resolved.short_description = _('Mark selected enquiries as Resolved')

    def mark_spam(self, request, queryset):
        queryset.update(status='spam')
    mark_spam.short_description = _('Mark selected enquiries as Spam')


@admin.register(EnquiryResponse)
class EnquiryResponseAdmin(admin.ModelAdmin):
    """Admin for EnquiryResponse model."""

    list_display = ['enquiry', 'responder', 'is_internal', 'sent_via_email', 'created_at']
    list_filter = ['is_internal', 'sent_via_email', 'responder', 'created_at']
    search_fields = ['enquiry__subject', 'enquiry__name', 'message']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    """Admin for NewsletterSubscriber model."""

    list_display = ['email', 'name', 'is_active', 'confirmed_at', 'created_at']
    list_filter = ['is_active', 'confirmed_at', 'created_at']
    search_fields = ['email', 'name']
    readonly_fields = ['created_at', 'updated_at', 'ip_address', 'confirmed_at', 'unsubscribed_at']
    ordering = ['-created_at']
    actions = ['activate_subscribers', 'deactivate_subscribers']

    def activate_subscribers(self, request, queryset):
        queryset.update(is_active=True)
    activate_subscribers.short_description = _('Activate selected subscribers')

    def deactivate_subscribers(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_subscribers.short_description = _('Deactivate selected subscribers')