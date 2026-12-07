import re
from datetime import timedelta
import json
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from django.contrib.auth.models import User
from django.core.mail import EmailMessage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core import mail
from django.utils import timezone
from django.test import TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from PIL import Image

from .backends import BrevoEmailBackend, EmailDeliveryError
from .models import EmailVerificationCode, UserProfile


class AccountFlowTests(TransactionTestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="writer",
            email="writer@example.com",
            password="OriginalPassword!314",
        )

    def test_login_accepts_username_or_case_insensitive_email(self):
        login_url = reverse("accounts:login")
        for identifier in ("writer", "writer@example.com", "WRITER@EXAMPLE.COM"):
            response = self.client.post(
                login_url,
                {"username": identifier, "password": "OriginalPassword!314"},
            )
            self.assertRedirects(response, reverse("dashboard:index"))
            self.assertEqual(
                int(self.client.session["_auth_user_id"]),
                self.user.pk,
            )
            self.client.post(reverse("accounts:logout"))

        response = self.client.post(
            login_url,
            {"username": "writer@example.com", "password": "incorrect"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_registration_requires_email_and_logout_clears_session(self):
        registration_url = reverse("accounts:register")
        response = self.client.post(
            registration_url,
            {
                "username": "new-writer",
                "email": "new-writer@example.com",
                "password1": "NewAccountPassword!357",
                "password2": "NewAccountPassword!357",
            },
        )
        self.assertRedirects(response, reverse("accounts:verify_email"))
        new_user = User.objects.get(username="new-writer")
        self.assertFalse(new_user.is_active)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(len(mail.outbox), 1)
        login_response = self.client.post(
            reverse("accounts:login"),
            {"username": "new-writer", "password": "NewAccountPassword!357"},
        )
        self.assertEqual(login_response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

        code = re.search(r"\b(\d{6})\b", mail.outbox[0].body).group(1)
        response = self.client.post(
            reverse("accounts:verify_email"),
            {"code": code},
        )
        self.assertRedirects(response, reverse("dashboard:index"))
        new_user.refresh_from_db()
        self.assertTrue(new_user.is_active)
        self.assertTrue(self.client.session.get("_auth_user_id"))

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

        response = self.client.post(
            registration_url,
            {
                "username": "no-email-writer",
                "password1": "NewAccountPassword!357",
                "password2": "NewAccountPassword!357",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="no-email-writer").exists())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("accounts.services._deliver_code_email", side_effect=EmailDeliveryError)
    def test_registration_reports_delivery_failure_without_claiming_success(self, _deliver):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "mail-failure-writer",
                "email": "mail-failure@example.com",
                "password1": "NewAccountPassword!357",
                "password2": "NewAccountPassword!357",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        user = User.objects.get(username="mail-failure-writer")
        self.assertFalse(user.is_active)
        self.assertEqual(
            self.client.session["pending_email_verification_user_id"],
            user.pk,
        )
        self.assertContains(response, "Your account was created")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_verification_code_expires_and_can_be_resent_after_cooldown(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "otp-writer",
                "email": "otp-writer@example.com",
                "password1": "NewAccountPassword!357",
                "password2": "NewAccountPassword!357",
            },
        )
        self.assertRedirects(response, reverse("accounts:verify_email"))
        user = User.objects.get(username="otp-writer")
        verification = EmailVerificationCode.objects.get(user=user)
        verification.expires_at = timezone.now()
        verification.sent_at = timezone.now() - timedelta(seconds=61)
        verification.save(update_fields=["expires_at", "sent_at"])

        response = self.client.post(
            reverse("accounts:verify_email"),
            {"code": "123456"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This code has expired")
        self.assertFalse(user.is_active)

        response = self.client.post(reverse("accounts:resend_verification_code"))
        self.assertRedirects(response, reverse("accounts:verify_email"))
        self.assertEqual(len(mail.outbox), 2)
        verification.refresh_from_db()
        self.assertGreater(verification.expires_at, timezone.now())
        self.assertEqual(verification.attempts, 0)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_verification_can_be_resent_without_the_original_session(self):
        user = User.objects.create_user(
            username="lost-session-writer",
            email="lost-session@example.com",
            password="NewAccountPassword!357",
            is_active=False,
        )
        response = self.client.post(
            reverse("accounts:request_verification_code"),
            {"email": user.email},
        )
        self.assertRedirects(
            response,
            reverse("accounts:request_verification_code"),
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            self.client.session["pending_email_verification_user_id"],
            user.pk,
        )

        code = re.search(r"\b(\d{6})\b", mail.outbox[0].body).group(1)
        response = self.client.post(
            reverse("accounts:verify_email"),
            {"code": code},
        )
        self.assertRedirects(response, reverse("dashboard:index"))
        user.refresh_from_db()
        self.assertTrue(user.is_active)

    def test_profile_requires_login_and_updates_user_details(self):
        profile_url = reverse("accounts:profile")
        response = self.client.get(profile_url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={profile_url}")

        self.client.force_login(self.user)
        response = self.client.post(
            profile_url,
            {"username": "writer-updated", "email": self.user.email},
        )
        self.assertRedirects(response, profile_url)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "writer-updated")
        self.assertEqual(self.user.email, "writer@example.com")

    def test_profile_saves_personal_details_and_uploaded_photo(self):
        image_buffer = BytesIO()
        Image.new("RGB", (32, 32), color="teal").save(image_buffer, format="PNG")
        self.client.force_login(self.user)
        profile_url = reverse("accounts:profile")
        page = self.client.get(profile_url)
        self.assertContains(page, 'enctype="multipart/form-data"')
        self.assertContains(page, 'type="file"')
        self.assertContains(page, "Upload your profile photo")

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    profile_url,
                    {
                        "username": "writer",
                        "first_name": "Amina",
                        "last_name": "Rahman",
                        "email": self.user.email,
                        "phone": "+880 1700 000000",
                        "location": "Dhaka, Bangladesh",
                        "target_band": "7.5",
                        "bio": "Practicing IELTS writing every day.",
                        "picture": SimpleUploadedFile(
                            "profile.png",
                            image_buffer.getvalue(),
                            content_type="image/png",
                        ),
                    },
                )

                self.assertRedirects(response, reverse("accounts:profile"))
                self.user.refresh_from_db()
                profile = UserProfile.objects.get(user=self.user)
                self.assertEqual(self.user.first_name, "Amina")
                self.assertEqual(self.user.last_name, "Rahman")
                self.assertEqual(profile.phone, "+880 1700 000000")
                self.assertEqual(profile.location, "Dhaka, Bangladesh")
                self.assertEqual(str(profile.target_band), "7.5")
                self.assertEqual(profile.bio, "Practicing IELTS writing every day.")
                self.assertTrue(profile.picture.storage.exists(profile.picture.name))

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_changing_profile_email_requires_verification(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("accounts:profile"),
            {"username": self.user.username, "email": "updated@example.com"},
        )
        self.assertRedirects(response, reverse("accounts:verify_email"))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertEqual(self.user.email, "updated@example.com")
        self.assertNotIn("_auth_user_id", self.client.session)

        code = re.search(r"\b(\d{6})\b", mail.outbox[0].body).group(1)
        response = self.client.post(reverse("accounts:verify_email"), {"code": code})
        self.assertRedirects(response, reverse("dashboard:index"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)

    def test_password_change_keeps_user_logged_in(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("accounts:password_change"),
            {
                "old_password": "OriginalPassword!314",
                "new_password1": "NewSecurePassword!927",
                "new_password2": "NewSecurePassword!927",
            },
        )
        self.assertRedirects(response, reverse("accounts:password_change_done"))
        self.assertTrue(self.client.session.get("_auth_user_id"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewSecurePassword!927"))

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_code_resets_password(self):
        response = self.client.post(
            reverse("accounts:password_reset"),
            {"email": self.user.email},
        )
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        code = re.search(r"\b(\d{6})\b", mail.outbox[0].body).group(1)
        self.assertNotIn("http://", mail.outbox[0].body)

        response = self.client.post(
            reverse("accounts:password_reset_verify"),
            {
                "email": self.user.email,
                "code": code,
                "new_password1": "ResetSecurePassword!486",
                "new_password2": "ResetSecurePassword!486",
            },
        )
        self.assertRedirects(response, reverse("accounts:password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("ResetSecurePassword!486"))

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_does_not_send_to_unknown_email(self):
        response = self.client.post(
            reverse("accounts:password_reset"),
            {"email": "unknown@example.com"},
        )
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_code_can_activate_pending_signup(self):
        user = User.objects.create_user(
            username="pending-reset-writer",
            email="pending-reset@example.com",
            password="OriginalPassword!314",
            is_active=False,
        )
        response = self.client.post(
            reverse("accounts:password_reset"),
            {"email": user.email},
        )
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)

        code = re.search(r"\b(\d{6})\b", mail.outbox[0].body).group(1)
        response = self.client.post(
            reverse("accounts:password_reset_verify"),
            {
                "email": user.email,
                "code": code,
                "new_password1": "ResetSecurePassword!486",
                "new_password2": "ResetSecurePassword!486",
            },
        )
        self.assertRedirects(response, reverse("accounts:password_reset_complete"))
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password("ResetSecurePassword!486"))


class BrevoEmailBackendTests(TestCase):
    @override_settings(
        BREVO_API_KEY="test-api-key",
        DEFAULT_FROM_EMAIL="WriteBand <sender@example.com>",
    )
    @patch("accounts.backends.urlopen")
    def test_sends_plain_text_email_through_brevo_api(self, mock_urlopen):
        response = MagicMock()
        response.status = 201
        response.__enter__.return_value = response
        mock_urlopen.return_value = response
        message = EmailMessage(
            subject="Test subject",
            body="Test body",
            to=["recipient@example.com"],
        )

        sent = BrevoEmailBackend().send_messages([message])

        self.assertEqual(sent, 1)
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, BrevoEmailBackend.api_url)
        self.assertEqual(request.get_header("Api-key"), "test-api-key")
        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            {
                "sender": {"name": "WriteBand", "email": "sender@example.com"},
                "to": [{"email": "recipient@example.com"}],
                "subject": "Test subject",
                "textContent": "Test body",
            },
        )

    @override_settings(BREVO_API_KEY="")
    def test_missing_brevo_key_is_a_delivery_error(self):
        message = EmailMessage(
            subject="Test subject",
            body="Test body",
            from_email="sender@example.com",
            to=["recipient@example.com"],
        )

        with self.assertRaises(EmailDeliveryError):
            BrevoEmailBackend().send_messages([message])
