"""
Core views for CarksonTech.
"""

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.chatbot.models import Conversation
from apps.enquiries.models import Enquiry, NewsletterSubscriber


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for monitoring and load balancers.
    """
    return Response({'status': 'healthy', 'service': 'carksontech-api'})


@login_required
def dashboard_callback(request, context):
    """
    Custom dashboard callback for Unfold admin.
    Adds statistics cards to the admin dashboard.
    """
    context.update({
        'total_conversations': Conversation.objects.count(),
        'active_conversations': Conversation.objects.filter(status='active').count(),
        'waiting_human': Conversation.objects.filter(status='waiting_human').count(),
        'total_enquiries': Enquiry.objects.count(),
        'new_enquiries': Enquiry.objects.filter(status='new').count(),
        'newsletter_subscribers': NewsletterSubscriber.objects.filter(is_active=True).count(),
    })
    return context