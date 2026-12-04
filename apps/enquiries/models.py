"""
Enquiries models for CarksonTech.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.company.models import TimeStampedModel


class Enquiry(TimeStampedModel):
    """Contact form enquiry model."""

    STATUS_CHOICES = [
        ('new', _('New')),
        ('in_progress', _('In Progress')),
        ('resolved', _('Resolved')),
        ('spam', _('Spam')),
    ]

    PRIORITY_CHOICES = [
        ('low', _('Low')),
        ('normal', _('Normal')),
        ('high', _('High')),
        ('urgent', _('Urgent')),
    ]

    ENQUIRY_TYPE_CHOICES = [
        ('general', _('General Enquiry')),
        ('project', _('Project Enquiry')),
        ('support', _('Support Request')),
        ('partnership', _('Partnership')),
        ('careers', _('Careers')),
        ('other', _('Other')),
    ]

    name = models.CharField(_('name'), max_length=200)
    email = models.EmailField(_('email'))
    phone = models.CharField(_('phone'), max_length=50, blank=True)
    company = models.CharField(_('company'), max_length=200, blank=True)
    enquiry_type = models.CharField(
        _('enquiry type'), max_length=20, choices=ENQUIRY_TYPE_CHOICES, default='general'
    )
    subject = models.CharField(_('subject'), max_length=300)
    message = models.TextField(_('message'))
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='new')
    priority = models.CharField(_('priority'), max_length=20, choices=PRIORITY_CHOICES, default='normal')
    assigned_to = models.ForeignKey(
        'core.User', on_delete=models.SET_NULL, related_name='assigned_enquiries',
        blank=True, null=True
    )
    notes = models.TextField(_('internal notes'), blank=True)
    ip_address = models.GenericIPAddressField(_('IP address'), blank=True, null=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    referrer = models.URLField(_('referrer'), blank=True)

    class Meta:
        verbose_name = _('enquiry')
        verbose_name_plural = _('enquiries')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.subject}'

    @property
    def whatsapp_url(self):
        """Generate WhatsApp URL for this enquiry."""
        from django.conf import settings
        company_info = None
        try:
            from apps.company.models import CompanyInfo
            company_info = CompanyInfo.get_instance()
        except Exception:
            pass

        whatsapp_number = getattr(company_info, 'whatsapp_number', None) or getattr(settings, 'WHATSAPP_NUMBER', '')
        if whatsapp_number:
            text = f"Hi, I'm {self.name} ({self.email}). Regarding: {self.subject}"
            return f"https://wa.me/{whatsapp_number}?text={text}"
        return None


class EnquiryResponse(TimeStampedModel):
    """Response to an enquiry."""

    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name='responses')
    responder = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='enquiry_responses')
    message = models.TextField(_('response message'))
    is_internal = models.BooleanField(_('internal note'), default=False)
    sent_via_email = models.BooleanField(_('sent via email'), default=False)

    class Meta:
        verbose_name = _('enquiry response')
        verbose_name_plural = _('enquiry responses')
        ordering = ['created_at']

    def __str__(self):
        return f'Response to {self.enquiry.subject} by {self.responder}'


class NewsletterSubscriber(TimeStampedModel):
    """Newsletter subscription model."""

    email = models.EmailField(_('email'), unique=True)
    name = models.CharField(_('name'), max_length=200, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    confirmed_at = models.DateTimeField(_('confirmed at'), blank=True, null=True)
    unsubscribed_at = models.DateTimeField(_('unsubscribed at'), blank=True, null=True)
    ip_address = models.GenericIPAddressField(_('IP address'), blank=True, null=True)

    class Meta:
        verbose_name = _('newsletter subscriber')
        verbose_name_plural = _('newsletter subscribers')
        ordering = ['-created_at']

    def __str__(self):
        return self.email