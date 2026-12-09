import logging
import smtplib

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.core.mail.backends.console import EmailBackend as ConsoleEmailBackend
from django.templatetags.static import static
from django.template.loader import render_to_string
from django.urls import reverse

from accounts.backends import EmailDeliveryError

from .models import SiteSettings

logger = logging.getLogger(__name__)


def send_course_enrollment_confirmation(enrollment, request):
    connection = get_connection(fail_silently=False)
    is_console_backend = isinstance(connection, ConsoleEmailBackend)
    home_url = request.build_absolute_uri(f"{reverse('home')}#courses")
    site_settings = SiteSettings.objects.filter(pk=1).first() or SiteSettings()
    context = {
        "enrollment": enrollment,
        "home_url": home_url,
        "logo_url": request.build_absolute_uri(static("images/writeband-logo.png")),
        "banner_url": request.build_absolute_uri(static("images/writeband-banner.png")),
        "site_name": site_settings.site_name,
        "support_email": site_settings.support_email,
    }
    text_body = render_to_string(
        "siteconfig/emails/course_enrollment_confirmation.txt",
        context,
    )
    html_body = render_to_string(
        "siteconfig/emails/course_enrollment_confirmation.html",
        context,
    )

    try:
        with connection:
            message = EmailMultiAlternatives(
                subject=f"Enrollment request received: {enrollment.course_title}",
                body=text_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[enrollment.email],
                connection=connection,
            )
            message.attach_alternative(html_body, "text/html")
            sent = message.send(fail_silently=False)

        if sent != 1:
            raise EmailDeliveryError("The email backend did not accept the message.")
    except EmailDeliveryError:
        logger.error(
            "Failed to send course enrollment confirmation (enrollment_id=%s)",
            enrollment.pk,
        )
        raise
    except (OSError, smtplib.SMTPException, TimeoutError) as exc:
        logger.error(
            "Failed to send course enrollment confirmation "
            "(enrollment_id=%s, error_type=%s)",
            enrollment.pk,
            type(exc).__name__,
        )
        raise EmailDeliveryError(
            "Course enrollment confirmation email delivery failed."
        ) from exc

    logger.info(
        "Email backend accepted course enrollment confirmation "
        "(enrollment_id=%s)",
        enrollment.pk,
    )
    return not is_console_backend
