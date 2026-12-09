import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import EmailMessage, EmailMultiAlternatives, get_connection
from django.templatetags.static import static
from django.template.loader import render_to_string
from django.urls import reverse
from django.db import transaction
from django.utils import timezone

from .backends import EmailDeliveryError
from .models import PasswordResetCode

logger = logging.getLogger(__name__)

PASSWORD_RESET_CODE_TTL = timedelta(minutes=10)


def _deliver_code_email(email, code, subject, purpose):
    body = (
        f"Your WriteBand {purpose} code is {code}.\n\n"
        "This code expires in 10 minutes. "
        "If you did not request this, you can ignore this email."
    )

    try:
        with get_connection(fail_silently=False) as connection:
            msg = EmailMessage(
                subject=subject,
                body=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email],
                connection=connection,
            )
            sent = msg.send(fail_silently=False)

        if sent != 1:
            raise EmailDeliveryError("The email backend did not accept the message.")
        logger.info("Email backend accepted %s email", purpose)
        return True
    except EmailDeliveryError:
        logger.error("Failed to deliver %s email", purpose)
        raise
    except Exception as exc:
        smtp_code = getattr(exc, "smtp_code", None)
        logger.error(
            "Failed to deliver %s email (error_type=%s, smtp_code=%s)",
            purpose,
            type(exc).__name__,
            smtp_code,
        )
        raise EmailDeliveryError("Email delivery failed.") from exc


def issue_password_reset_code(user):
    code = f"{secrets.randbelow(1_000_000):06d}"
    now = timezone.now()

    with transaction.atomic():
        PasswordResetCode.objects.update_or_create(
            user=user,
            defaults={
                "code_hash": make_password(code),
                "expires_at": now + PASSWORD_RESET_CODE_TTL,
                "sent_at": now,
                "attempts": 0,
            },
        )

        transaction.on_commit(
            lambda: _deliver_code_email(
                user.email,
                code,
                "Reset your WriteBand password",
                "password reset",
            )
        )


def send_login_notification_email(request, user):
    email_address = (user.email or "").strip()
    if not email_address:
        logger.warning(
            "Skipped login notification because user_id=%s has no email address",
            user.pk,
        )
        return False

    greeting_name = user.first_name.strip() or user.username
    dashboard_url = request.build_absolute_uri(reverse("dashboard:index"))
    password_reset_url = request.build_absolute_uri(reverse("accounts:password_reset"))
    logo_url = request.build_absolute_uri(static("images/writeband-logo.png"))
    context = {
        "greeting_name": greeting_name,
        "dashboard_url": dashboard_url,
        "password_reset_url": password_reset_url,
        "logo_url": logo_url,
    }
    subject = "Thanks for signing in to WriteBand"
    text_body = (
        f"Hi {greeting_name},\n\n"
        "Thanks for signing in to WriteBand. Your next writing session is ready.\n\n"
        f"Continue practicing: {dashboard_url}\n\n"
        f"If this wasn't you, reset your password: {password_reset_url}\n"
    )
    html_body = render_to_string(
        "accounts/emails/login_notification.html",
        context,
    )

    try:
        with get_connection(fail_silently=False) as connection:
            message = EmailMultiAlternatives(
                subject=subject,
                body=text_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email_address],
                connection=connection,
            )
            message.attach_alternative(html_body, "text/html")
            sent = message.send(fail_silently=False)

        if sent != 1:
            raise EmailDeliveryError("The email backend did not accept the message.")
        logger.info("Email backend accepted login notification (user_id=%s)", user.pk)
        return True
    except EmailDeliveryError:
        raise
    except Exception as exc:
        smtp_code = getattr(exc, "smtp_code", None)
        logger.error(
            "Failed to deliver login notification (error_type=%s, smtp_code=%s)",
            type(exc).__name__,
            smtp_code,
        )
        raise EmailDeliveryError("Login notification email delivery failed.") from exc