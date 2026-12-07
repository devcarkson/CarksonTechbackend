"""
Django settings for CarksonTech project.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-dev-key-change-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.environ.get('DEBUG', 'True').lower() in ('true', '1', 'yes')

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get('ALLOWED_HOSTS', '').split(',')
    if host.strip()
]

# Application definition
INSTALLED_APPS = [
    'unfold',
    'unfold.contrib.filters',
    'unfold.contrib.forms',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    # Local apps
    'apps.core',
    'apps.company',
    'apps.services',
    'apps.portfolio',
    'apps.products',
    'apps.enquiries',
    'apps.blog',
    'apps.authentication',
    'apps.chatbot',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'carksontech.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.frontend_url',
            ],
        },
    },
]

WSGI_APPLICATION = 'carksontech.wsgi.application'

# Database
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'en-gb'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# JWT Settings
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': None,
    'JWK_URL': None,
    'LEEWAY': 0,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'TOKEN_USER_CLASS': 'rest_framework_simplejwt.models.TokenUser',
    'JTI_CLAIM': 'jti',
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=60),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=7),
}

# CORS Settings
CORS_ALLOWED_ORIGINS = os.environ.get('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173').split(',')
CORS_ALLOW_CREDENTIALS = True

# CSRF Settings
CSRF_TRUSTED_ORIGINS = os.environ.get('CSRF_TRUSTED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173').split(',')

# Security Settings (Production)
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_PRELOAD = True
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Rate limiting
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'

# Throttle rates for DRF
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 12,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '1000/hour',
        'user': '10000/hour',
        'enquiry': '50/hour',
        'newsletter': '100/hour',
        'comment': '100/hour',
    },
}

# Caching
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# DRF Spectacular (OpenAPI)
SPECTACULAR_SETTINGS = {
    'TITLE': 'CarksonTech API',
    'DESCRIPTION': 'API for CarksonTech corporate website and CMS',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SCHEMA_PATH_PREFIX': '/api/v1/',
    'TAGS': [
        {'name': 'Company', 'description': 'Company information and team'},
        {'name': 'Services', 'description': 'Services offered by CarksonTech'},
        {'name': 'Portfolio', 'description': 'Projects and case studies'},
        {'name': 'Products', 'description': 'Digital products by CarksonTech'},
        {'name': 'Enquiries', 'description': 'Contact form and enquiry submissions'},
        {'name': 'Blog', 'description': 'Articles and insights'},
    ],
}

# File Upload Settings
FILE_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10MB

# Custom User Model
AUTH_USER_MODEL = 'core.User'

# Email Settings (configured via environment)
EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'localhost')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True').lower() in ('true', '1', 'yes')
EMAIL_USE_SSL = os.environ.get('EMAIL_USE_SSL', 'False').lower() in ('true', '1', 'yes')
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'CarksonTech <support@reservewithease.com>')
SUPPORT_EMAIL = os.environ.get('SUPPORT_EMAIL', '')
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', '')

# Frontend URL for password reset links
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:5173')

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}

# Chatbot Settings
CHATBOT_AI_PROVIDER = os.environ.get('CHATBOT_AI_PROVIDER', 'openai')
CHATBOT_AI_API_KEY = os.environ.get('CHATBOT_AI_API_KEY', '')
CHATBOT_AI_MODEL = os.environ.get('CHATBOT_AI_MODEL', 'gpt-4o-mini')
CHATBOT_AI_TEMPERATURE = float(os.environ.get('CHATBOT_AI_TEMPERATURE', '0.7'))
CHATBOT_AI_MAX_TOKENS = int(os.environ.get('CHATBOT_AI_MAX_TOKENS', '500'))

TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_ADMIN_CHAT_ID = os.environ.get('TELEGRAM_ADMIN_CHAT_ID', '')
TELEGRAM_WEBHOOK_SECRET = os.environ.get('TELEGRAM_WEBHOOK_SECRET', '')
TELEGRAM_WEBHOOK_URL = os.environ.get('TELEGRAM_WEBHOOK_URL', '')

# Unfold Admin Configuration
UNFOLD = {
    'SITE_TITLE': 'CarksonTech Admin',
    'SITE_HEADER': 'CarksonTech Administration',
    'SITE_SUBHEADER': 'CMS & Management',
    'SITE_URL': os.environ.get('FRONTEND_URL', 'http://localhost:5173'),
    'SITE_ICON': {
        'light': '/static/logo/logo-icon.webp',
        'dark': '/static/logo/logo-icon.webp',
    },
    'SITE_LOGO': {
        'light': '/static/logo/logo-horizontal.webp',
        'dark': '/static/logo/logo-horizontal-dark.webp',
    },
    'SITE_SYMBOL': 'code',
    'SITE_FAVICONS': [
        {
            'rel': 'icon',
            'type': 'image/webp',
            'href': '/static/logo/logo-icon.webp',
            'sizes': '32x32',
        },
        {
            'rel': 'icon',
            'type': 'image/svg+xml',
            'href': '/static/logo/logo-icon.svg',
            'sizes': 'any',
        },
        {
            'rel': 'apple-touch-icon',
            'href': '/static/logo/logo-icon.webp',
            'sizes': '180x180',
        },
    ],
    'SHOW_HISTORY': True,
    'SHOW_VIEW_ON_SITE': True,
    'DASHBOARD_CALLBACK': 'apps.core.views.dashboard_callback',
    'LOGIN': {
        # 'image': '/static/logo/logo-horizontal-dark.webp',
        'redirect_after': '/admin/',
    },
    'STYLES': [
        '/static/css/admin-custom.css',
    ],
    'SCRIPTS': [],
    'COLORS': {
        'primary': {
            '50': '255 247 237',
            '100': '255 237 213',
            '200': '254 215 170',
            '300': '253 186 116',
            '400': '251 146 60',
            '500': '249 115 22',
            '600': '234 88 12',
            '700': '194 65 12',
            '800': '154 52 18',
            '900': '124 45 18',
            '950': '63 18 5',
        },
    },
    'EXTENSIONS': {
        'modeltranslation': {
            'flags': {
                'en': '🇬🇧',
                'fr': '🇫🇷',
                'de': '🇩🇪',
            },
        },
    },
    'TABS': [
        {
            'title': 'Support',
            'items': [
                {
                    'title': 'Chat Dashboard',
                    'icon': 'chat',
                    'link': '/admin/chat/',
                },
            ],
        },
    ],
    'SIDEBAR': {
        'show_search': True,
        'show_all_applications': True,
        'navigation': [
            {
                'title': 'Navigation',
                'separator': True,
                'items': [
                    {
                        'title': 'Dashboard',
                        'icon': 'dashboard',
                        'link': '/admin/',
                    },
                ],
            },
            {
                'title': 'Content Management',
                'separator': True,
                'items': [
                    {
                        'title': 'Company Info',
                        'icon': 'business',
                        'link': '/admin/company/companyinfo/',
                    },
                    {
                        'title': 'Services',
                        'icon': 'design_services',
                        'link': '/admin/services/service/',
                    },
                    {
                        'title': 'Portfolio',
                        'icon': 'folder',
                        'link': '/admin/portfolio/project/',
                    },
                    {
                        'title': 'Products',
                        'icon': 'inventory_2',
                        'link': '/admin/products/product/',
                    },
                    {
                        'title': 'Blog',
                        'icon': 'article',
                        'link': '/admin/blog/article/',
                    },
                    {
                        'title': 'Values',
                        'icon': 'favorite',
                        'link': '/admin/company/value/',
                    },
                    {
                        'title': 'Testimonials',
                        'icon': 'format_quote',
                        'link': '/admin/company/testimonial/',
                    },
                    {
                        'title': 'Team',
                        'icon': 'groups',
                        'link': '/admin/company/teammember/',
                    },
                ],
            },
            {
                'title': 'Communications',
                'separator': True,
                'items': [
                    {
                        'title': 'Enquiries',
                        'icon': 'mail',
                        'link': '/admin/enquiries/enquiry/',
                    },
                    {
                        'title': 'Newsletter',
                        'icon': 'email',
                        'link': '/admin/enquiries/newslettersubscriber/',
                    },
                    {
                        'title': 'Chatbot Conversations',
                        'icon': 'chat',
                        'link': '/admin/chatbot/conversation/',
                    },
                ],
            },
            {
                'title': 'Authentication',
                'separator': True,
                'items': [
                    {
                        'title': 'Users',
                        'icon': 'person',
                        'link': '/admin/core/user/',
                    },
                    {
                        'title': 'Groups',
                        'icon': 'groups',
                        'link': '/admin/auth/group/',
                    },
                ],
            },
        ],
    },
}