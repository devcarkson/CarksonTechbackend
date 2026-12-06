"""
Serializers for chatbot app.
"""

from rest_framework import serializers

from .models import Conversation, Message, ChatbotSettings, ConversationStatus, MessageRole, MessageType, MessageAttachment


class AttachmentSerializer(serializers.ModelSerializer):
    """Serializer for message attachments."""

    file_url = serializers.SerializerMethodField()
    is_image = serializers.SerializerMethodField()

    class Meta:
        model = MessageAttachment
        fields = [
            'id', 'filename', 'file_size', 'mime_type',
            'width', 'height', 'file_url', 'is_image',
            'created_at'
        ]
        read_only_fields = fields

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        elif obj.file:
            return obj.file.url
        return None

    def get_is_image(self, obj):
        return obj.mime_type.startswith('image/')


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for chat messages."""

    attachments = AttachmentSerializer(many=True, read_only=True)
    message_type = serializers.CharField(read_only=True)

    class Meta:
        model = Message
        fields = [
            'id', 'role', 'content', 'message_type', 'model_used', 'tokens_used',
            'metadata', 'attachments', 'created_at'
        ]
        read_only_fields = fields


class ConversationListSerializer(serializers.ModelSerializer):
    """Serializer for conversation list view."""

    last_message = serializers.SerializerMethodField()
    messages_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'id', 'session_id', 'status', 'visitor_ip',
            'human_agent_joined_at', 'closed_at',
            'last_message', 'messages_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = fields

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-created_at').first()
        if last_msg:
            return {
                'role': last_msg.role,
                'content': last_msg.content[:100],
                'message_type': last_msg.message_type,
                'created_at': last_msg.created_at
            }
        return None

    def get_messages_count(self, obj):
        return obj.messages.count()


class ConversationDetailSerializer(serializers.ModelSerializer):
    """Serializer for conversation detail with messages."""

    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = [
            'id', 'session_id', 'status', 'visitor_ip',
            'visitor_user_agent', 'visitor_referrer',
            'human_agent_joined_at', 'closed_at',
            'metadata', 'messages',
            'created_at', 'updated_at'
        ]
        read_only_fields = fields


class ConversationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new conversation."""

    class Meta:
        model = Conversation
        fields = ['session_id', 'visitor_ip', 'visitor_user_agent', 'visitor_referrer']
        read_only_fields = ['id', 'status', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Check if conversation already exists for this session
        session_id = validated_data.get('session_id')
        if session_id:
            existing = Conversation.objects.filter(
                session_id=session_id,
                status__in=[ConversationStatus.ACTIVE, ConversationStatus.WAITING_HUMAN, ConversationStatus.HUMAN_ACTIVE]
            ).first()
            if existing:
                return existing

        return super().create(validated_data)


class SendMessageSerializer(serializers.Serializer):
    """Serializer for sending a message."""

    content = serializers.CharField(required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=MessageRole.choices, default=MessageRole.USER, required=False)
    attachments = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        write_only=True
    )


class HumanSupportRequestSerializer(serializers.Serializer):
    """Serializer for human support request."""

    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)


class ChatbotSettingsSerializer(serializers.ModelSerializer):
    """Serializer for chatbot settings (public)."""

    welcome_message = serializers.CharField(read_only=True)
    quick_replies = serializers.JSONField(read_only=True)

    class Meta:
        model = ChatbotSettings
        fields = ['welcome_message', 'quick_replies']


class ChatbotSettingsAdminSerializer(serializers.ModelSerializer):
    """Serializer for chatbot settings (admin)."""

    class Meta:
        model = ChatbotSettings
        fields = [
            'ai_provider', 'ai_model', 'ai_temperature', 'ai_max_tokens',
            'system_prompt', 'company_knowledge',
            'enable_ai', 'enable_human_support', 'auto_escalate_keywords',
            'welcome_message', 'quick_replies'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']