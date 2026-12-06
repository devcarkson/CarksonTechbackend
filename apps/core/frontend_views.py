"""
Views for serving React frontend.
"""
from django.views.generic import TemplateView


class AdminChatView(TemplateView):
    """Serve React frontend for admin chat dashboard."""
    template_name = 'admin_chat.html'