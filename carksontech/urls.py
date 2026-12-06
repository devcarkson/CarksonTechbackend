"""
URL configuration for CarksonTech project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # API v1
    path('api/v1/company/', include('apps.company.urls')),
    path('api/v1/services/', include('apps.services.urls')),
    path('api/v1/portfolio/', include('apps.portfolio.urls')),
    path('api/v1/products/', include('apps.products.urls')),
    path('api/v1/enquiries/', include('apps.enquiries.urls')),
    path('api/v1/blog/', include('apps.blog.urls')),
    path('api/v1/auth/', include('apps.authentication.urls')),
    path('api/v1/chatbot/', include('apps.chatbot.urls')),

    # Health check
    path('api/v1/health/', include('apps.core.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)