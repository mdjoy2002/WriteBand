import json
import logging
from email.utils import parseaddr
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)


class EmailDeliveryError(Exception):
    """Raised when an email cannot be delivered through the configured backend."""


class BrevoEmailBackend(BaseEmailBackend):
    api_url = "https://api.brevo.com/v3/smtp/email"

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        sent_count = 0
        for message in email_messages:
            try:
                self._send_message(message)
            except Exception as exc:
                root_error = exc.__cause__ or exc
                logger.error(
                    "Brevo email delivery failed (error_type=%s)",
                    type(root_error).__name__,
                )
                if not self.fail_silently:
                    if isinstance(exc, EmailDeliveryError):
                        raise
                    raise EmailDeliveryError("Brevo email delivery failed.") from exc
            else:
                sent_count += 1
        return sent_count

    def _send_message(self, message):
        api_key = getattr(settings, "BREVO_API_KEY", "").strip()
        if not api_key:
            raise EmailDeliveryError("BREVO_API_KEY is not configured.")
        if message.attachments:
            raise EmailDeliveryError("The Brevo backend does not support attachments.")

        default_from = getattr(settings, "DEFAULT_FROM_EMAIL", "")
        sender_name, sender_email = parseaddr(message.from_email or default_from)
        if not sender_email:
            raise EmailDeliveryError("A valid sender email address is required.")
        if not message.to:
            raise EmailDeliveryError("At least one recipient is required.")

        payload = {
            "sender": {"email": sender_email},
            "to": [{"email": recipient} for recipient in message.to],
            "subject": message.subject,
        }
        if sender_name:
            payload["sender"]["name"] = sender_name
        if message.cc:
            payload["cc"] = [{"email": recipient} for recipient in message.cc]
        if message.bcc:
            payload["bcc"] = [{"email": recipient} for recipient in message.bcc]
        if message.reply_to:
            payload["replyTo"] = {"email": message.reply_to[0]}

        if message.content_subtype == "html":
            payload["htmlContent"] = message.body
        else:
            payload["textContent"] = message.body

        for content, mimetype in getattr(message, "alternatives", ()):
            if mimetype == "text/html":
                payload["htmlContent"] = content
            elif mimetype == "text/plain" and "textContent" not in payload:
                payload["textContent"] = content

        request = Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "api-key": api_key,
                "accept": "application/json",
                "content-type": "application/json",
            },
            method="POST",
        )

        timeout = getattr(settings, "EMAIL_TIMEOUT", 15)
        try:
            with urlopen(request, timeout=timeout) as response:
                status = getattr(response, "status", None) or response.getcode()
                if not 200 <= status < 300:
                    raise EmailDeliveryError(
                        f"Brevo returned an unexpected HTTP status ({status})."
                    )
        except EmailDeliveryError:
            raise
        except HTTPError as exc:
            logger.error("Brevo rejected an email request (HTTP %s)", exc.code)
            raise EmailDeliveryError(
                f"Brevo rejected the email request (HTTP {exc.code})."
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise EmailDeliveryError(
                f"Brevo connection failed ({type(exc).__name__})."
            ) from exc