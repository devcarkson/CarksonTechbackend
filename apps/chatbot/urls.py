"""
URLs for chatbot app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ConversationViewSet,
    ChatbotSettingsViewSet,
    ChatbotSettingsAdminViewSet,
    AdminConversationViewSet,
)

# Public API router
router = DefaultRouter()
router.register(r'conversations', ConversationViewSet, basename='conversation')
router.register(r'settings', ChatbotSettingsViewSet, basename='chatbot-settings')

# Admin API router
admin_router = DefaultRouter()
admin_router.register(r'chatbot/settings', ChatbotSettingsAdminViewSet, basename='admin-chatbot-settings')
admin_router.register(r'chatbot/conversations', AdminConversationViewSet, basename='admin-chatbot-conversations')

urlpatterns = [
    # Public endpoints
    path('', include(router.urls)),

    # Admin endpoints (include under /api/v1/admin/)
    path('admin/', include(admin_router.urls)),
]