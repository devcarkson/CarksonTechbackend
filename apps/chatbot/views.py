"""
Views for chatbot app.
"""

import logging
import mimetypes
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone

from .models import Conversation, Message, ChatbotSettings, ConversationStatus, MessageRole, MessageType, MessageAttachment
from .serializers import (
    ConversationListSerializer,
    ConversationDetailSerializer,
    ConversationCreateSerializer,
    SendMessageSerializer,
    HumanSupportRequestSerializer,
    ChatbotSettingsSerializer,
    ChatbotSettingsAdminSerializer,
    MessageSerializer,
)
from .services import ai_service, human_handover_service, admin_response_service

logger = logging.getLogger(__name__)


class ConversationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing conversations."""

    queryset = Conversation.objects.all()
    permission_classes = [permissions.AllowAny]
    lookup_field = 'id'

    def get_serializer_class(self):
        if self.action == 'list':
            return ConversationListSerializer
        elif self.action == 'create':
            return ConversationCreateSerializer
        return ConversationDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filter by session_id for visitor access
        session_id = self.request.query_params.get('session_id')
        if session_id and self.action in ['list', 'retrieve']:
            queryset = queryset.filter(session_id=session_id)

        return queryset

    def create(self, request, *args, **kwargs):
        """Create or retrieve conversation for a session."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        conversation = serializer.save()

        # Add welcome message if new conversation
        if not conversation.messages.exists():
            welcome_msg = ChatbotSettings.get_instance().welcome_message
            Message.objects.create(
                conversation=conversation,
                role=MessageRole.ASSISTANT,
                content=welcome_msg,
                model_used='system'
            )

        # Return full conversation detail
        detail_serializer = ConversationDetailSerializer(conversation)
        return Response(detail_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def messages(self, request, id=None):
        """Send a message and get AI response."""
        conversation = self.get_object()

        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        content = serializer.validated_data.get('content', '')
        role = serializer.validated_data.get('role', MessageRole.USER)
        attachments = serializer.validated_data.get('attachments', [])

        # Check if human support is active - allow visitor messages but don't generate AI response
        is_human_support_active = conversation.status in [ConversationStatus.WAITING_HUMAN, ConversationStatus.HUMAN_ACTIVE]

        # Determine message type based on attachments
        message_type = MessageType.TEXT
        if attachments:
            first_mime = getattr(attachments[0], 'content_type', '') or ''
            if first_mime.startswith('image/'):
                message_type = MessageType.IMAGE
            else:
                message_type = MessageType.FILE

        # Save user message
        user_message = Message.objects.create(
            conversation=conversation,
            role=role,
            content=content,
            message_type=message_type
        )

        # Save attachments
        for attachment in attachments:
            try:
                mime_type = getattr(attachment, 'content_type', None) or mimetypes.guess_type(attachment.name)[0] or 'application/octet-stream'
                MessageAttachment.objects.create(
                    message=user_message,
                    file=attachment,
                    filename=attachment.name,
                    file_size=attachment.size,
                    mime_type=mime_type
                )
            except Exception as e:
                logger.error(f"Failed to save attachment {attachment.name}: {e}")
                # Continue with other attachments

        # If human support is active, just return the user message (no AI response)
        if is_human_support_active:
            serializer = MessageSerializer(user_message, context={'request': request})
            return Response({
                'user_message': serializer.data,
                'ai_message': None,
                'conversation_status': conversation.status,
                'quick_replies': []
            })

        # Get conversation history for AI
        history = list(conversation.messages.order_by('created_at').values('role', 'content'))

        # Generate AI response
        ai_result = ai_service.generate_response(
            conversation_history=history,
            user_message=content,
            is_human_support_active=False
        )

        # Save AI response
        ai_message = Message.objects.create(
            conversation=conversation,
            role=MessageRole.ASSISTANT,
            content=ai_result['content'],
            model_used=ai_result.get('model_used', ''),
            tokens_used=ai_result.get('tokens_used', 0),
            metadata={
                'should_escalate': ai_result.get('should_escalate', False),
                'quick_replies': ai_result.get('quick_replies', [])
            }
        )

        # Check if should escalate
        if ai_result.get('should_escalate') and not conversation.is_human_support_active:
            conversation.status = ConversationStatus.WAITING_HUMAN
            conversation.save(update_fields=['status', 'updated_at'])

            # Add system message about escalation
            Message.objects.create(
                conversation=conversation,
                role=MessageRole.SYSTEM,
                content="This conversation has been flagged for human support. A team member will be with you shortly.",
                metadata={'auto_escalated': True}
            )

        # Return both messages
        user_serializer = MessageSerializer(user_message, context={'request': request})
        ai_serializer = MessageSerializer(ai_message, context={'request': request})
        return Response({
            'user_message': user_serializer.data,
            'ai_message': ai_serializer.data,
            'conversation_status': conversation.status,
            'quick_replies': ai_result.get('quick_replies', [])
        })

    @action(detail=True, methods=['post'])
    def human_support(self, request, id=None):
        """Request human support for this conversation."""
        conversation = self.get_object()

        if conversation.is_human_support_active:
            return Response(
                {'error': 'Human support already requested or active'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = HumanSupportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reason = serializer.validated_data.get('reason', '')

        # Update conversation status
        conversation.status = ConversationStatus.WAITING_HUMAN
        conversation.save(update_fields=['status', 'updated_at'])

        # Add system message
        system_msg = Message.objects.create(
            conversation=conversation,
            role=MessageRole.SYSTEM,
            content="You have requested human support. A team member will be with you shortly.",
            metadata={'human_support_requested': True, 'reason': reason}
        )

        # Get conversation history for notification
        history = list(conversation.messages.order_by('created_at').values('role', 'content'))

        # Get visitor info
        visitor_info = {
            'ip': conversation.visitor_ip,
            'referrer': conversation.visitor_referrer,
            'user_agent': conversation.visitor_user_agent,
        }

        # Send email notification
        email_sent = human_handover_service.notify_human_support_request(
            conversation_id=str(conversation.id),
            session_id=conversation.session_id,
            visitor_message=reason or "Visitor requested human support",
            conversation_history=history,
            visitor_info=visitor_info
        )

        return Response({
            'message': 'Your request has been sent to our support team. A human agent will respond shortly.',
            'conversation_status': conversation.status,
            'notifications': {
                'email': email_sent
            },
            'system_message': {
                'id': str(system_msg.id),
                'role': system_msg.role,
                'content': system_msg.content,
                'created_at': system_msg.created_at
            }
        })

    @action(detail=True, methods=['post'])
    def close(self, request, id=None):
        """Close human support session and resume AI."""
        conversation = self.get_object()

        if not conversation.is_human_support_active:
            return Response(
                {'error': 'No active human support session'},
                status=status.HTTP_400_BAD_REQUEST
            )

        conversation.status = ConversationStatus.ACTIVE
        conversation.closed_at = timezone.now()
        conversation.human_agent_joined_at = None
        conversation.save(update_fields=['status', 'closed_at', 'human_agent_joined_at', 'updated_at'])

        # Add system message
        system_msg = Message.objects.create(
            conversation=conversation,
            role=MessageRole.SYSTEM,
            content="Human support session ended. AI assistant is now available again.",
            metadata={'human_support_closed': True}
        )

        return Response({
            'message': 'Support session closed. AI assistant is now available.',
            'conversation_status': conversation.status,
            'system_message': {
                'id': str(system_msg.id),
                'role': system_msg.role,
                'content': system_msg.content,
                'created_at': system_msg.created_at
            }
        })

    @action(detail=True, methods=['post'])
    def switch_to_ai(self, request, id=None):
        """Switch from human support back to AI (visitor initiated)."""
        conversation = self.get_object()

        if conversation.status != ConversationStatus.HUMAN_ACTIVE:
            return Response(
                {'error': 'No active human support session'},
                status=status.HTTP_400_BAD_REQUEST
            )

        conversation.status = ConversationStatus.ACTIVE
        conversation.save(update_fields=['status', 'updated_at'])

        system_msg = Message.objects.create(
            conversation=conversation,
            role=MessageRole.SYSTEM,
            content="You've switched back to AI assistance. How can I help you?",
            metadata={'switched_to_ai': True}
        )

        return Response({
            'message': 'Switched to AI assistance.',
            'conversation_status': conversation.status,
            'system_message': {
                'id': str(system_msg.id),
                'role': system_msg.role,
                'content': system_msg.content,
                'created_at': system_msg.created_at
            }
        })


class ChatbotSettingsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for chatbot settings (public)."""

    queryset = ChatbotSettings.objects.all()
    serializer_class = ChatbotSettingsSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_object(self):
        return ChatbotSettings.get_instance()

    def list(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class ChatbotSettingsAdminViewSet(viewsets.ModelViewSet):
    """ViewSet for chatbot settings (admin)."""

    queryset = ChatbotSettings.objects.all()
    serializer_class = ChatbotSettingsAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = None

    def get_object(self):
        return ChatbotSettings.get_instance()


# Admin API ViewSet for agents to manage conversations
class AdminConversationViewSet(viewsets.ViewSet):
    """Admin API for support agents to manage conversations."""
    permission_classes = [permissions.IsAdminUser]
    
    def list(self, request):
        """List all conversations with optional status filter."""
        status_filter = request.query_params.get('status')
        queryset = Conversation.objects.all().order_by('-created_at')
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        serializer = ConversationListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        """Get full conversation detail with messages."""
        try:
            conversation = Conversation.objects.prefetch_related('messages__attachments').get(id=pk)
            serializer = ConversationDetailSerializer(conversation, context={'request': request})
            return Response(serializer.data)
        except Conversation.DoesNotExist:
            return Response({'error': 'Conversation not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def reply(self, request, pk=None):
        """Agent sends a reply to a conversation."""
        conversation_id = pk
        # Handle both JSON and multipart/form-data
        if request.content_type and 'multipart' in request.content_type:
            message_text = request.data.get('message', '').strip()
            attachments = request.FILES.getlist('attachments')
        else:
            message_text = request.data.get('message', '').strip()
            attachments = request.data.get('attachments', [])
        
        if not message_text and not attachments:
            return Response({'error': 'Message cannot be empty'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status if waiting
        from apps.chatbot.models import Conversation, Message, MessageRole, ConversationStatus, MessageType, MessageAttachment
        from django.utils import timezone
        import mimetypes
        
        try:
            conversation = Conversation.objects.get(id=conversation_id)
            
            if conversation.status == ConversationStatus.WAITING_HUMAN:
                conversation.status = ConversationStatus.HUMAN_ACTIVE
                conversation.human_agent_joined_at = timezone.now()
                conversation.save(update_fields=['status', 'human_agent_joined_at', 'updated_at'])
                
                # Add system message
                Message.objects.create(
                    conversation=conversation,
                    role=MessageRole.SYSTEM,
                    content="A human support agent has joined the conversation.",
                    metadata={'human_agent_joined': True, 'agent_user_id': request.user.id}
                )
            
            # Determine message type based on attachments
            message_type = MessageType.TEXT
            if attachments:
                first_mime = getattr(attachments[0], 'content_type', '') or ''
                if first_mime.startswith('image/'):
                    message_type = MessageType.IMAGE
                else:
                    message_type = MessageType.FILE
            
            # Save agent's message
            agent_message = Message.objects.create(
                conversation=conversation,
                role=MessageRole.HUMAN_AGENT,
                content=message_text,
                message_type=message_type,
                metadata={'agent_user_id': request.user.id}
            )
            
            # Save attachments
            for attachment in attachments:
                try:
                    mime_type = getattr(attachment, 'content_type', None) or mimetypes.guess_type(attachment.name)[0] or 'application/octet-stream'
                    MessageAttachment.objects.create(
                        message=agent_message,
                        file=attachment,
                        filename=attachment.name,
                        file_size=attachment.size,
                        mime_type=mime_type
                    )
                except Exception as e:
                    logger.error(f"Failed to save attachment {getattr(attachment, 'name', 'unknown')}: {e}")
                    # Continue with other attachments
            
            # Refetch message with attachments for proper serialization
            agent_message = Message.objects.prefetch_related('attachments').get(id=agent_message.id)
            
            serializer = MessageSerializer(agent_message, context={'request': request})
            return Response({
                'message': 'Reply sent successfully',
                'agent_message': serializer.data
            })
            
        except Conversation.DoesNotExist:
            return Response({'error': 'Conversation not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(f"Failed to send agent reply: {e}")
            return Response({'error': 'Failed to send reply'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        """Agent closes a conversation."""
        conversation_id = pk
        success = admin_response_service.close_conversation(
            conversation_id=conversation_id,
            agent_user_id=request.user.id
        )
        
        if not success:
            return Response({'error': 'Conversation not found'}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({'message': 'Conversation closed successfully'})
    
    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        """Get all messages for a conversation."""
        try:
            conversation = Conversation.objects.prefetch_related('messages__attachments').get(id=pk)
            messages = conversation.messages.all().order_by('created_at')
            serializer = MessageSerializer(messages, many=True, context={'request': request})
            return Response({
                'conversation_id': str(conversation.id),
                'status': conversation.status,
                'messages': serializer.data
            })
        except Conversation.DoesNotExist:
            return Response({'error': 'Conversation not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all conversations waiting for human support."""
        conversations = Conversation.objects.filter(
            status=ConversationStatus.WAITING_HUMAN
        ).order_by('-created_at')
        serializer = ConversationListSerializer(conversations, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get all active human support conversations."""
        conversations = Conversation.objects.filter(
            status=ConversationStatus.HUMAN_ACTIVE
        ).order_by('-human_agent_joined_at')
        serializer = ConversationListSerializer(conversations, many=True)
        return Response(serializer.data)