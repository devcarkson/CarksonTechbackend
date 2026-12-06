"""
Utility functions for CarksonTech core app.
"""

from django.conf import settings


def environment_callback(request):
    """
    Callback to determine the environment for Unfold admin.
    Shows environment badge in admin header.
    """
    if settings.DEBUG:
        return ['Development', 'primary']
    return ['Production', 'danger']