"""
Chatbot models for CarksonTech.
"""

import os
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.company.models import TimeStampedModel


def chat_attachment_upload_to(instance, filename):
    """Generate upload path for chat attachments."""
    ext = filename.split('.')[-1].lower()
    return f'chat_attachments/{instance.message.conversation_id}/{uuid.uuid4()}.{ext}'


class ConversationStatus(models.TextChoices):
    """Conversation status choices."""

    ACTIVE = 'active', _('Active')
    WAITING_HUMAN = 'waiting_human', _('Waiting for Human Support')
    HUMAN_ACTIVE = 'human_active', _('Human Agent Active')
    CLOSED = 'closed', _('Closed')
    ARCHIVED = 'archived', _('Archived')


class MessageRole(models.TextChoices):
    """Message role choices."""

    USER = 'user', _('User')
    ASSISTANT = 'assistant', _('AI Assistant')
    HUMAN_AGENT = 'human_agent', _('Human Agent')
    SYSTEM = 'system', _('System')


class MessageType(models.TextChoices):
    """Message content type choices."""

    TEXT = 'text', _('Text')
    IMAGE = 'image', _('Image')
    FILE = 'file', _('File')


class Conversation(TimeStampedModel):
    """Website visitor conversation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(_('session ID'), max_length=100, db_index=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=ConversationStatus.choices,
        default=ConversationStatus.ACTIVE
    )
    visitor_ip = models.GenericIPAddressField(_('visitor IP'), blank=True, null=True)
    visitor_user_agent = models.TextField(_('visitor user agent'), blank=True)
    visitor_referrer = models.URLField(_('visitor referrer'), blank=True)
    # Human support fields
    human_agent_joined_at = models.DateTimeField(_('human agent joined at'), blank=True, null=True)
    closed_at = models.DateTimeField(_('closed at'), blank=True, null=True)
    # Metadata
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)

    class Meta:
        verbose_name = _('conversation')
        verbose_name_plural = _('conversations')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_id', 'status']),
        ]

    def __str__(self):
        return f'Conversation {self.id} ({self.status})'

    @property
    def is_human_support_active(self):
        """Check if human support is currently active."""
        return self.status in [
            ConversationStatus.WAITING_HUMAN,
            ConversationStatus.HUMAN_ACTIVE
        ]


class Message(TimeStampedModel):
    """Chat message within a conversation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name='messages'
    )
    role = models.CharField(_('role'), max_length=20, choices=MessageRole.choices)
    content = models.TextField(_('content'), blank=True)
    message_type = models.CharField(
        _('message type'),
        max_length=10,
        choices=MessageType.choices,
        default=MessageType.TEXT
    )
    # For AI messages
    model_used = models.CharField(_('model used'), max_length=50, blank=True)
    tokens_used = models.PositiveIntegerField(_('tokens used'), blank=True, null=True)
    # Metadata
    metadata = models.JSONField(_('metadata'), default=dict, blank=True)

    class Meta:
        verbose_name = _('message')
        verbose_name_plural = _('messages')
        ordering = ['created_at']

    def __str__(self):
        return f'{self.role}: {self.content[:50]}'


class MessageAttachment(TimeStampedModel):
    """File attachment for chat messages."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(
        Message, on_delete=models.CASCADE, related_name='attachments'
    )
    file = models.FileField(_('file'), upload_to=chat_attachment_upload_to)
    filename = models.CharField(_('filename'), max_length=255)
    file_size = models.PositiveIntegerField(_('file size'))
    mime_type = models.CharField(_('MIME type'), max_length=100)
    # For images
    width = models.PositiveIntegerField(_('width'), blank=True, null=True)
    height = models.PositiveIntegerField(_('height'), blank=True, null=True)

    class Meta:
        verbose_name = _('message attachment')
        verbose_name_plural = _('message attachments')
        ordering = ['created_at']

    def __str__(self):
        return f'{self.filename} ({self.file_size} bytes)'

    @property
    def is_image(self):
        return self.mime_type.startswith('image/')

    @property
    def file_url(self):
        if self.file:
            return self.file.url
        return None


class ChatbotSettings(TimeStampedModel):
    """Configuration for the chatbot AI."""

    # Singleton pattern
    id = models.BigIntegerField(primary_key=True, default=1)

    # AI Configuration
    ai_provider = models.CharField(_('AI provider'), max_length=50, default='groq')
    ai_model = models.CharField(_('AI model'), max_length=100, default='openai/gpt-oss-120b')
    ai_temperature = models.FloatField(_('AI temperature'), default=0.7)
    ai_max_tokens = models.PositiveIntegerField(_('AI max tokens'), default=500)

    # System prompt with company knowledge
    system_prompt = models.TextField(_('system prompt'), blank=True, help_text=_('Base system prompt for the AI'))
    company_knowledge = models.TextField(_('company knowledge'), blank=True, help_text=_('Additional company information for the AI'))

    # Feature flags
    enable_ai = models.BooleanField(_('enable AI responses'), default=True)
    enable_human_support = models.BooleanField(_('enable human support'), default=True)
    auto_escalate_keywords = models.JSONField(
        _('auto-escalate keywords'),
        default=list,
        blank=True,
        help_text=_('Keywords that trigger human support suggestion')
    )

    # Welcome message
    welcome_message = models.TextField(
        _('welcome message'),
        default='Hello! Welcome to CarksonTech. How can we help you today?'
    )

    # Quick replies
    quick_replies = models.JSONField(
        _('quick replies'),
        default=list,
        blank=True,
        help_text=_('Pre-defined quick reply suggestions')
    )

    class Meta:
        verbose_name = _('chatbot settings')
        verbose_name_plural = _('chatbot settings')

    def __str__(self):
        return 'Chatbot Settings'

    def save(self, *args, **kwargs):
        self.id = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_instance(cls):
        """Get or create the singleton instance."""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj