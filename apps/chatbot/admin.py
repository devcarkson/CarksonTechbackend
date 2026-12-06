"""
Admin configuration for chatbot app.
"""

from django.contrib import admin
from .models import Conversation, Message, ChatbotSettings


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'session_id', 'status', 'visitor_ip', 'created_at', 'closed_at']
    list_filter = ['status', 'created_at', 'closed_at']
    search_fields = ['id', 'session_id', 'visitor_ip']
    readonly_fields = ['id', 'created_at', 'updated_at', 'human_agent_joined_at', 'closed_at']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('messages')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'role', 'content_preview', 'model_used', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['content', 'conversation__id', 'conversation__session_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'

    def content_preview(self, obj):
        return obj.content[:100] + ('...' if len(obj.content) > 100 else '')
    content_preview.short_description = 'Content'


@admin.register(ChatbotSettings)
class ChatbotSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('AI Configuration', {
            'fields': ('ai_provider', 'ai_model', 'ai_temperature', 'ai_max_tokens')
        }),
        ('Prompts & Knowledge', {
            'fields': ('system_prompt', 'company_knowledge')
        }),
        ('Features', {
            'fields': ('enable_ai', 'enable_human_support', 'auto_escalate_keywords')
        }),
        ('Messages', {
            'fields': ('welcome_message', 'quick_replies')
        }),
    )
    readonly_fields = ['id', 'created_at', 'updated_at']

    def has_add_permission(self, request):
        # Only allow one instance
        return not ChatbotSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False