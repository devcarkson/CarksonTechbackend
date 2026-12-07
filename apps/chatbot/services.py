"""
Services for chatbot app - AI and Human Handover (Email-based).
"""

import json
import logging
import os
import requests
from typing import Optional, Dict, Any, List

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


class AIService:
    """AI service for generating chatbot responses."""

    def __init__(self):
        self.provider = getattr(settings, 'CHATBOT_AI_PROVIDER', 'groq')
        self.api_key = getattr(settings, 'CHATBOT_AI_API_KEY', '')
        self.model = getattr(settings, 'CHATBOT_AI_MODEL', 'openai/gpt-oss-120b')
        self.temperature = getattr(settings, 'CHATBOT_AI_TEMPERATURE', 0.7)
        self.max_tokens = getattr(settings, 'CHATBOT_AI_MAX_TOKENS', 500)

    def _get_dynamic_company_knowledge(self) -> str:
        """Fetch actual website content from database models."""
        knowledge_parts = []
        
        try:
            # Company Info
            from apps.company.models import CompanyInfo, TeamMember, Value, Testimonial
            company = CompanyInfo.get_instance()
            
            if company.name:
                knowledge_parts.append(f"COMPANY: {company.name}")
            if company.tagline:
                knowledge_parts.append(f"Tagline: {company.tagline}")
            if company.description:
                knowledge_parts.append(f"Description: {company.description}")
            if company.mission:
                knowledge_parts.append(f"Mission: {company.mission}")
            if company.vision:
                knowledge_parts.append(f"Vision: {company.vision}")
            if company.founded_year:
                knowledge_parts.append(f"Founded: {company.founded_year}")
            if company.email:
                knowledge_parts.append(f"Email: {company.email}")
            if company.phone:
                knowledge_parts.append(f"Phone: {company.phone}")
            if company.address:
                knowledge_parts.append(f"Address: {company.address}, {company.city}, {company.country} {company.postal_code}")
            
            # Team Members
            team = TeamMember.objects.filter(is_active=True).order_by('order')[:10]
            if team.exists():
                team_info = []
                for member in team:
                    team_info.append(f"  - {member.name}: {member.title} ({member.get_role_display()})")
                knowledge_parts.append("TEAM MEMBERS:\n" + "\n".join(team_info))
            
            # Company Values
            values = Value.objects.filter(is_active=True).order_by('order')
            if values.exists():
                values_info = [f"  - {v.title}: {v.description}" for v in values]
                knowledge_parts.append("COMPANY VALUES:\n" + "\n".join(values_info))
            
            # Featured Testimonials
            testimonials = Testimonial.objects.filter(is_active=True, is_featured=True).order_by('order')[:3]
            if testimonials.exists():
                test_info = [f"  - {t.client_name} ({t.client_title} at {t.client_company}): \"{t.content[:200]}\"" for t in testimonials]
                knowledge_parts.append("TESTIMONIALS:\n" + "\n".join(test_info))
                
        except Exception as e:
            logger.warning(f"Could not fetch company info: {e}")
        
        try:
            # Services
            from apps.services.models import Service, ServiceCategory
            services = Service.objects.filter(is_active=True).select_related('category').order_by('order')
            if services.exists():
                service_info = []
                for svc in services:
                    cats = svc.category.name if svc.category else "General"
                    caps = list(svc.capabilities.filter(is_active=True).values_list('name', flat=True)[:3])
                    feats = list(svc.features.filter(is_active=True).values_list('name', flat=True)[:3])
                    cap_str = f" | Capabilities: {', '.join(caps)}" if caps else ""
                    feat_str = f" | Features: {', '.join(feats)}" if feats else ""
                    service_info.append(f"  - {svc.name} ({cats}): {svc.short_description}{cap_str}{feat_str}")
                knowledge_parts.append("SERVICES:\n" + "\n".join(service_info))
        except Exception as e:
            logger.warning(f"Could not fetch services: {e}")
        
        try:
            # Products
            from apps.products.models import Product, ProductCategory
            products = Product.objects.filter(is_active=True).select_related('category').order_by('-is_featured', 'order')
            if products.exists():
                product_info = []
                for prod in products:
                    cats = prod.category.name if prod.category else "General"
                    pricing = f" | Pricing: {prod.pricing}" if prod.pricing else ""
                    product_info.append(f"  - {prod.name} ({cats}): {prod.short_description}{pricing}")
                knowledge_parts.append("PRODUCTS:\n" + "\n".join(product_info))
        except Exception as e:
            logger.warning(f"Could not fetch products: {e}")
        
        return "\n\n".join(knowledge_parts) if knowledge_parts else ""

    def _get_system_prompt(self) -> str:
        """Get the system prompt with dynamic company knowledge."""
        from apps.chatbot.models import ChatbotSettings
        chatbot_settings = ChatbotSettings.get_instance()

        base_prompt = chatbot_settings.system_prompt or (
            "You are a helpful customer support assistant for CarksonTech, "
            "a technology company. Answer questions about our services, "
            "products, and general enquiries. Be professional, friendly, "
            "and concise. If you cannot answer a question confidently, "
            "offer to connect the visitor with a human support agent.\n\n"
            "FORMAT YOUR RESPONSES USING MARKDOWN:\n"
            "- Use **bold** for key terms, service names, and important info\n"
            "- Use bullet points (•) for lists of services, features, or options\n"
            "- Use numbered lists for step-by-step processes\n"
            "- Use `inline code` for technical terms, pricing, or specific values\n"
            "- Use **headings** (##) for major sections in longer responses\n"
            "- Keep paragraphs short (2-3 sentences max)\n"
            "- Add a friendly closing line when appropriate\n"
            "- Never use raw HTML, only standard Markdown"
        )

        # Get dynamic website content
        dynamic_knowledge = self._get_dynamic_company_knowledge()
        
        company_knowledge = chatbot_settings.company_knowledge
        if company_knowledge:
            base_prompt += f"\n\nAdditional Company Information (from settings):\n{company_knowledge}"
        
        if dynamic_knowledge:
            base_prompt += f"\n\n=== LIVE WEBSITE CONTENT (USE THIS FOR ACCURATE ANSWERS) ===\n{dynamic_knowledge}"

        return base_prompt

    def _get_quick_replies(self) -> List[str]:
        """Get quick reply suggestions."""
        from apps.chatbot.models import ChatbotSettings
        chatbot_settings = ChatbotSettings.get_instance()
        return chatbot_settings.quick_replies or [
            "Our Services",
            "Pricing",
            "Speak to Support"
        ]

    def generate_response(
        self,
        conversation_history: List[Dict[str, str]],
        user_message: str,
        is_human_support_active: bool = False
    ) -> Dict[str, Any]:
        """
        Generate AI response for the conversation.

        Returns dict with: content, model_used, tokens_used, suggested_quick_replies
        """
        if not self.api_key:
            return self._fallback_response(user_message, is_human_support_active)

        if self.provider == 'groq':
            return self._groq_response(conversation_history, user_message, is_human_support_active)
        else:
            return self._fallback_response(user_message, is_human_support_active)

    def _groq_response(
        self,
        conversation_history: List[Dict[str, str]],
        user_message: str,
        is_human_support_active: bool
    ) -> Dict[str, Any]:
        """Generate response using Groq API (OpenAI-compatible)."""
        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.groq.com/openai/v1"
            )

            messages = [
                {"role": "system", "content": self._get_system_prompt()}
            ]

            # Add conversation history (last 10 messages)
            for msg in conversation_history[-10:]:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

            # Add current user message
            messages.append({"role": "user", "content": user_message})

            # Add instruction if human support is active
            if is_human_support_active:
                messages.append({
                    "role": "system",
                    "content": "A human support agent is currently handling this conversation. "
                               "Only respond if the user explicitly asks to switch back to AI assistance. "
                               "Otherwise, acknowledge that a human agent is helping them."
                })

            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            content = response.choices[0].message.content or ""
            tokens_used = response.usage.total_tokens if response.usage else 0

            # Check if AI suggests human support
            should_escalate = self._should_escalate(content, user_message)

            return {
                "content": content,
                "model_used": self.model,
                "tokens_used": tokens_used,
                "should_escalate": should_escalate,
                "quick_replies": self._get_quick_replies() if not is_human_support_active else []
            }

        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return self._fallback_response(user_message, is_human_support_active)

    def _fallback_response(self, user_message: str, is_human_support_active: bool) -> Dict[str, Any]:
        """Fallback response when AI is not available."""
        if is_human_support_active:
            return {
                "content": "A human support agent is currently assisting you. Please wait for their response.",
                "model_used": "fallback",
                "tokens_used": 0,
                "should_escalate": False,
                "quick_replies": []
            }

        # Simple keyword-based responses
        lower_msg = user_message.lower()

        if any(kw in lower_msg for kw in ['price', 'pricing', 'cost', 'quote']):
            content = "For pricing information, I'd be happy to connect you with our sales team. Would you like me to arrange a call?"
        elif any(kw in lower_msg for kw in ['service', 'services', 'what do you do', 'offer']):
            content = "We offer a range of technology services including web development, mobile apps, cloud solutions, and digital transformation. Which area interests you most?"
        elif any(kw in lower_msg for kw in ['support', 'help', 'human', 'agent', 'person', 'talk to someone']):
            content = "I can connect you with a human support agent. Would you like me to do that?"
        elif any(kw in lower_msg for kw in ['hello', 'hi', 'hey', 'greetings']):
            content = "Hello! Welcome to CarksonTech. How can we help you today?"
        else:
            content = "Thank you for your message. I'm here to help with questions about CarksonTech's services. For detailed enquiries, I can connect you with our team. What would you like to know?"

        return {
            "content": content,
            "model_used": "fallback",
            "tokens_used": 0,
            "should_escalate": False,
            "quick_replies": self._get_quick_replies()
        }

    def _should_escalate(self, ai_response: str, user_message: str) -> bool:
        """Check if conversation should be escalated to human support."""
        from apps.chatbot.models import ChatbotSettings
        chatbot_settings = ChatbotSettings.get_instance()

        # Check auto-escalate keywords
        auto_keywords = chatbot_settings.auto_escalate_keywords or [
            'refund', 'complaint', 'angry', 'disappointed', 'cancel',
            'legal', 'lawyer', 'sue', 'urgent', 'emergency'
        ]

        lower_user = user_message.lower()
        lower_ai = ai_response.lower()

        for keyword in auto_keywords:
            if keyword in lower_user or keyword in lower_ai:
                return True

        # Check if AI explicitly suggests human support
        escalation_phrases = [
            'speak to a human', 'talk to a person', 'human agent',
            'connect you with', 'transfer you', 'support team'
        ]

        for phrase in escalation_phrases:
            if phrase in lower_ai:
                return True

        return False


# Human Handover Service (Email-based, no Telegram required)
class HumanHandoverService:
    """Email-based human support handover service."""
    
    def __init__(self):
        self.support_email = getattr(settings, 'SUPPORT_EMAIL', '')
        self.admin_email = getattr(settings, 'ADMIN_EMAIL', '')
        self.from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', '')
        self.frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        self.admin_url = getattr(settings, 'ADMIN_URL', '')
        
    def is_configured(self) -> bool:
        """Check if email is configured."""
        return bool(self.support_email or self.admin_email)
    
    def _get_recipient_list(self) -> List[str]:
        """Get list of recipient emails."""
        recipients = []
        if self.support_email:
            recipients.append(self.support_email)
        if self.admin_email and self.admin_email not in recipients:
            recipients.append(self.admin_email)
        return recipients
    
    def notify_human_support_request(
        self,
        conversation_id: str,
        session_id: str,
        visitor_message: str,
        conversation_history: List[Dict[str, str]],
        visitor_info: Dict[str, Any]
    ) -> bool:
        """Send human support request notification via email."""
        if not self.is_configured():
            logger.warning("Support email not configured, skipping notification")
            return False
        
        # Build conversation history HTML
        history_rows = ""
        for msg in conversation_history[-10:]:
            role_label = {
                'user': 'Visitor',
                'assistant': 'AI Assistant',
                'human_agent': 'Human Agent',
                'system': 'System'
            }.get(msg['role'], msg['role'])
            content = msg['content'][:500].replace('\n', '<br>')
            history_rows += f"""
            <tr>
                <td style="padding: 8px 12px; border-bottom: 1px solid #e2e8f0;"><strong style="color: #ED9B40;">{role_label}:</strong></td>
                <td style="padding: 8px 12px; border-bottom: 1px solid #e2e8f0;">{content}</td>
            </tr>
            """
        
        # Build plain text history
        history_plain = ""
        for msg in conversation_history[-10:]:
            role_label = {
                'user': 'Visitor',
                'assistant': 'AI Assistant',
                'human_agent': 'Human Agent',
                'system': 'System'
            }.get(msg['role'], msg['role'])
            content = msg['content'][:500]
            history_plain += f"{role_label}: {content}\n\n"
        
        # Build visitor info HTML
        info_items = ""
        if visitor_info.get('ip'):
            info_items += f"<li><strong>IP:</strong> {visitor_info['ip']}</li>"
        if visitor_info.get('referrer'):
            info_items += f"<li><strong>Referrer:</strong> {visitor_info['referrer']}</li>"
        if visitor_info.get('user_agent'):
            info_items += f"<li><strong>User Agent:</strong> {visitor_info['user_agent'][:200]}</li>"
        if not info_items:
            info_items = "<li>No additional info</li>"

        # Build visitor info plain text
        info_lines = []
        if visitor_info.get('ip'):
            info_lines.append(f"IP: {visitor_info['ip']}")
        if visitor_info.get('referrer'):
            info_lines.append(f"Referrer: {visitor_info['referrer']}")
        if visitor_info.get('user_agent'):
            info_lines.append(f"User Agent: {visitor_info['user_agent'][:200]}")
        info_plain = "\n".join(info_lines) if info_lines else "No additional info"
        
        # Build admin dashboard link
        admin_chat_url = f"{self.frontend_url.rstrip('/')}/admin/chat"
        
        subject = f"New Human Support Request - {conversation_id[:8]}"
        
        # Plain text body
        text_body = f"""
New Human Support Request

Conversation ID: {conversation_id}
Session ID: {session_id}

Visitor's Latest Message:
{visitor_message}

Conversation History:
{history_plain or 'No previous messages'}

Visitor Info:
{info_plain}

Reply to this email or visit the admin dashboard to respond.
        """
        
        # HTML body with branding
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 0; background-color: #f8fafc;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color: #f8fafc;">
        <tr>
            <td align="center" style="padding: 20px;">
                <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width: 600px; background-color: #ffffff; border-radius: 8px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); overflow: hidden;">
                    
                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 30px 24px; text-align: center;">
                            <h1 style="margin: 0; color: #ffffff; font-size: 24px; font-weight: 700; letter-spacing: -0.025em;">CarksonTech</h1>
                            <p style="margin: 4px 0 0; color: #94a3b8; font-size: 14px;">Technology. Innovation. Possibilities.</p>
                        </td>
                    </tr>
                    
                    <!-- Title -->
                    <tr>
                        <td style="padding: 24px 24px 0 24px;">
                            <h2 style="margin: 0 0 12px; color: #0f172a; font-size: 20px; font-weight: 600;">New Human Support Request</h2>
                            <p style="margin: 0; color: #64748b; font-size: 14px;">A visitor has requested to speak with a human support agent.</p>
                        </td>
                    </tr>
                    
                    <!-- Conversation Info -->
                    <tr>
                        <td style="padding: 16px 24px; background-color: #f1f5f9;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                                <tr>
                                    <td style="padding: 4px 0; color: #64748b; font-size: 13px;"><strong>Conversation ID:</strong></td>
                                    <td style="padding: 4px 0; color: #0f172a; font-size: 13px; text-align: right;">{conversation_id[:8]}...</td>
                                </tr>
                                <tr>
                                    <td style="padding: 4px 0; color: #64748b; font-size: 13px;"><strong>Session ID:</strong></td>
                                    <td style="padding: 4px 0; color: #0f172a; font-size: 13px; text-align: right;">{session_id}</td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                    
                    <!-- Latest Message -->
                    <tr>
                        <td style="padding: 24px 24px 0 24px;">
                            <h3 style="margin: 0 0 8px; color: #0f172a; font-size: 16px; font-weight: 600;">Visitor's Latest Message</h3>
                            <div style="background-color: #f8fafc; border-left: 4px solid #ED9B40; padding: 12px 16px; border-radius: 4px; font-size: 14px; color: #334155; margin: 0;">
                                {visitor_message.replace('\n', '<br>')}
                            </div>
                        </td>
                    </tr>
                    
                    <!-- Conversation History -->
                    <tr>
                        <td style="padding: 24px 24px 0 24px;">
                            <h3 style="margin: 0 0 12px; color: #0f172a; font-size: 16px; font-weight: 600;">Conversation History</h3>
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse: collapse;">
                                {history_rows or '<tr><td style="padding: 8px 12px; color: #94a3b8; font-style: italic;">No previous messages</td></tr>'}
                            </table>
                        </td>
                    </tr>
                    
                    <!-- Visitor Info -->
                    <tr>
                        <td style="padding: 24px; background-color: #f1f5f9;">
                            <h3 style="margin: 0 0 12px; color: #0f172a; font-size: 16px; font-weight: 600;">Visitor Information</h3>
                            <ul style="margin: 0; padding-left: 20px; color: #334155; font-size: 14px;">
                                {info_items}
                            </ul>
                        </td>
                    </tr>
                    
                    <!-- Action Buttons -->
                    <tr>
                        <td style="padding: 24px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                                <tr>
                                    <td align="center">
                                        <a href="{admin_chat_url}" style="display: inline-block; background-color: #ED9B40; color: #ffffff; text-decoration: none; padding: 12px 24px; border-radius: 6px; font-weight: 600; font-size: 14px;">Open Chat Dashboard</a>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="padding: 24px; border-top: 1px solid #e2e8f0; text-align: center;">
                            <p style="margin: 0 0 8px; color: #64748b; font-size: 12px;">Reply to this email or visit the admin dashboard to respond.</p>
                            <p style="margin: 0; color: #94a3b8; font-size: 11px;">CarksonTech &middot; {self.from_email}</p>
                        </td>
                    </tr>
                    
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        try:
            from django.core.mail import EmailMultiAlternatives
            msg = EmailMultiAlternatives(
                subject=subject,
                body=text_body,
                from_email=self.from_email,
                to=self._get_recipient_list(),
            )
            msg.attach_alternative(html_body, "text/html")
            msg.send(fail_silently=True)
            logger.info(f"Human support email sent for conversation {conversation_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to send support email: {e}")
            return False


# Admin Response Service (for agents to reply via API)
class AdminResponseService:
    """Service for admin agents to respond to conversations."""
    
    @staticmethod
    def send_agent_reply(
        conversation_id: str,
        agent_user_id: int,
        message_text: str
    ) -> 'Optional[Message]':
        """Save agent's reply to conversation."""
        from apps.chatbot.models import Conversation, Message, MessageRole, ConversationStatus
        from django.utils import timezone
        
        try:
            conversation = Conversation.objects.get(id=conversation_id)
            
            # Update status if waiting
            if conversation.status == ConversationStatus.WAITING_HUMAN:
                conversation.status = ConversationStatus.HUMAN_ACTIVE
                conversation.human_agent_joined_at = timezone.now()
                conversation.save(update_fields=['status', 'human_agent_joined_at', 'updated_at'])
                
                # Add system message
                Message.objects.create(
                    conversation=conversation,
                    role=MessageRole.SYSTEM,
                    content="A human support agent has joined the conversation.",
                    metadata={'human_agent_joined': True, 'agent_user_id': agent_user_id}
                )
            
            # Save agent's message
            agent_message = Message.objects.create(
                conversation=conversation,
                role=MessageRole.HUMAN_AGENT,
                content=message_text,
                metadata={'agent_user_id': agent_user_id}
            )
            
            logger.info(f"Agent {agent_user_id} replied to conversation {conversation_id}")
            return agent_message
            
        except Conversation.DoesNotExist:
            logger.error(f"Conversation {conversation_id} not found")
            return None
    
    @staticmethod
    def close_conversation(conversation_id: str, agent_user_id: int) -> bool:
        """Close human support session."""
        from apps.chatbot.models import Conversation, Message, MessageRole, ConversationStatus
        from django.utils import timezone
        
        try:
            conversation = Conversation.objects.get(id=conversation_id)
            conversation.status = ConversationStatus.CLOSED
            conversation.closed_at = timezone.now()
            conversation.save(update_fields=['status', 'closed_at', 'updated_at'])
            
            Message.objects.create(
                conversation=conversation,
                role=MessageRole.SYSTEM,
                content="Support session closed by agent.",
                metadata={'closed_by_agent': True, 'agent_user_id': agent_user_id}
            )
            return True
        except Conversation.DoesNotExist:
            return False


# Singleton instances
ai_service = AIService()
human_handover_service = HumanHandoverService()
admin_response_service = AdminResponseService()