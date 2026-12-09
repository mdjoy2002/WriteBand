from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.backends import EmailDeliveryError

from .models import CourseEnrollment, SiteSettings


class WebsiteSettingsTests(TestCase):
    def test_homepage_greeting_uses_profile_name_or_username(self):
        user_model = get_user_model()
        named_user = user_model.objects.create_user(
            username="amina",
            password="GreetingPassword!314",
            first_name="Amina",
            last_name="Rahman",
        )
        self.client.force_login(named_user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-personal-greeting data-name="Amina Rahman"')
        self.assertContains(response, "js/personalized-greeting.js")
        self.assertContains(response, 'aria-label="Personalized study suggestion"')
        self.assertContains(response, "Tip for Amina Rahman:")
        self.assertContains(response, "one small Writing or Reading goal")

        unnamed_user = user_model.objects.create_user(
            username="learner",
            password="GreetingPassword!314",
        )
        self.client.force_login(unnamed_user)

        response = self.client.get(reverse("home"))

        self.assertContains(response, 'data-personal-greeting data-name="learner"')

    def test_suggestion_changes_for_the_current_page(self):
        user = get_user_model().objects.create_user(
            username="page-guide",
            password="GreetingPassword!314",
            first_name="Amina",
            last_name="Rahman",
        )
        self.client.force_login(user)

        dashboard = self.client.get(reverse("dashboard:index"))
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, "Tip for Amina Rahman:")
        self.assertContains(dashboard, "Review your recent trend and weakest criterion")

        vocabulary_test = self.client.get(reverse("learning:own_vocabulary_test"))
        self.assertEqual(vocabulary_test.status_code, 200)
        self.assertContains(vocabulary_test, "Your saved words make this test personal")

    def test_shared_team_ticker_is_rendered_on_public_and_account_pages(self):
        for url in (reverse("home"), reverse("accounts:login")):
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Md. Imtiaz Sarder")
                self.assertContains(response, "20232150010")
                self.assertContains(response, "Shamman Hossan")
                self.assertContains(response, "20232157010")
                self.assertContains(response, "Farhaz Ahmed")
                self.assertContains(response, "20222059010")
                self.assertNotContains(response, "2022059010")

    def test_shared_footer_uses_contrast_safe_logo_and_includes_banner(self):
        for url in (reverse("home"), reverse("accounts:login")):
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "/static/images/writeband-logo-transparent.png")
                self.assertContains(response, "/static/images/writeband-logo-dark.png")
                self.assertContains(response, "/static/images/writeband-banner.png")
                html = response.content.decode()
                footer_html = html.split('<footer class="site-footer">', 1)[1]
                self.assertIn("/static/images/writeband-logo-dark.png", footer_html)
                self.assertNotIn("/static/images/writeband-logo-transparent.png", footer_html)
                team_list = html.split(
                    '<ol class="footer-team-list" aria-label="WriteBand team members">',
                    1,
                )[1].split("</ol>", 1)[0]
                members = (
                    ("Farhaz Ahmed", "20222059010", "team/farhaz.jpg", "farhaz-ahmed"),
                    ("Md. Imtiaz Sarder", "20232150010", "team/imtiaz.jpeg", "imtiaz-sarder"),
                    ("Shamman Hossan", "20232157010", "team/shamman.jpg", "shamman-hossan"),
                )
                positions = []
                for name, student_id, photo, member_slug in members:
                    self.assertIn(name, team_list)
                    self.assertIn(student_id, team_list)
                    self.assertIn(photo, team_list)
                    self.assertIn(
                        f'href="{reverse("siteconfig:team_member", args=(member_slug,))}"',
                        team_list,
                    )
                    positions.append(team_list.index(name))

                self.assertEqual(positions, sorted(positions))

    def test_team_member_pages_show_identity_and_contribution(self):
        members = (
            (
                "farhaz-ahmed",
                "Farhaz Ahmed",
                "20222059010",
                (
                    "Contributed ideas for IELTS practice and learning functionality.",
                    "Helped shape the direction of WriteBand",
                ),
                "team/farhaz.jpg",
            ),
            (
                "imtiaz-sarder",
                "Md. Imtiaz Sarder",
                "20232150010",
                (
                    "Developed and coded WriteBand",
                    "Implemented the",
                ),
                "team/imtiaz.jpeg",
            ),
            (
                "shamman-hossan",
                "Shamman Hossan",
                "20232157010",
                (
                    "Contributed design ideas for the IELTS practice experience.",
                    "Reviewed the interface to identify issues and areas for improvement.",
                    "Suggested corrections to make the experience clearer and more polished.",
                ),
                "team/shamman.jpg",
            ),
        )
        for member_slug, name, student_id, contributions, photo in members:
            with self.subTest(member=member_slug):
                response = self.client.get(
                    reverse("siteconfig:team_member", args=(member_slug,))
                )

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, name)
                self.assertContains(response, student_id)
                self.assertContains(response, "North Western University")
                for contribution in contributions:
                    self.assertContains(response, contribution)
                self.assertContains(response, photo)

    def test_unknown_team_member_returns_not_found(self):
        response = self.client.get(
            reverse("siteconfig:team_member", args=("unknown-member",))
        )

        self.assertEqual(response.status_code, 404)

    def test_homepage_shows_course_previews_and_free_plan_limits(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A smarter way to build your IELTS confidence")
        self.assertNotContains(response, 'aria-label="Personalized study suggestion"')
        self.assertContains(response, "Your next IELTS milestone")
        self.assertContains(response, "starts with one focused session.")
        self.assertContains(response, "Practice IELTS Writing and Reading")
        self.assertContains(response, 'id="courses"')
        self.assertContains(response, "IELTS Writing Bundle")
        self.assertContains(response, "IELTS Academic Reading")
        self.assertContains(response, "IELTS General Training Reading")
        self.assertContains(response, "IELTS Reading Bundle")
        self.assertContains(response, "৳100")
        self.assertContains(response, "৳200")
        self.assertContains(response, "৳500")
        self.assertContains(response, "Enroll in demo", count=8)
        self.assertContains(response, "No payment is collected")
        self.assertContains(response, "A free account is required to use study tools.")
        self.assertContains(response, "Demo enrollment does not activate paid course access")


class CourseEnrollmentTests(TestCase):
    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_enrollment_saves_request_and_sends_confirmation_email(self):
        response = self.client.post(
            reverse("siteconfig:course_enroll", args=("task-1",)),
            {"email": "Learner@Example.com"},
        )

        self.assertRedirects(response, "/#courses", fetch_redirect_response=False)
        enrollment = CourseEnrollment.objects.get()
        self.assertEqual(enrollment.course_title, "IELTS Writing Task 1")
        self.assertEqual(enrollment.email, "learner@example.com")
        self.assertTrue(enrollment.email_sent)
        self.assertIsNotNone(enrollment.email_sent_at)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["learner@example.com"])
        self.assertIn("IELTS Writing Task 1", mail.outbox[0].subject)
        self.assertNotIn("demo", mail.outbox[0].subject.lower())
        self.assertIn("No payment has been processed yet", mail.outbox[0].body)
        self.assertNotIn("demo", mail.outbox[0].body.lower())
        self.assertEqual(mail.outbox[0].alternatives[0][1], "text/html")
        html_body = mail.outbox[0].alternatives[0][0]
        self.assertIn("/static/images/writeband-logo.png", html_body)
        self.assertIn("/static/images/writeband-banner.png", html_body)
        self.assertNotIn("demo", html_body.lower())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_academic_reading_course_uses_the_same_enrollment_flow(self):
        response = self.client.post(
            reverse("siteconfig:course_enroll", args=("academic-reading",)),
            {"email": "reader@example.com"},
        )

        self.assertEqual(response.status_code, 302)
        enrollment = CourseEnrollment.objects.get()
        self.assertEqual(enrollment.course_title, "IELTS Academic Reading")
        self.assertEqual(enrollment.price_bdt, 100)
        self.assertEqual(mail.outbox[0].to, ["reader@example.com"])
        self.assertIn("IELTS Academic Reading", mail.outbox[0].subject)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_invalid_email_does_not_create_enrollment_or_send_email(self):
        response = self.client.post(
            reverse("siteconfig:course_enroll", args=("task-1",)),
            {"email": "not-an-email"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a valid email address.")
        self.assertFalse(CourseEnrollment.objects.exists())
        self.assertEqual(mail.outbox, [])

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_duplicate_enrollment_does_not_create_or_send_duplicate(self):
        url = reverse("siteconfig:course_enroll", args=("task-1",))
        for _ in range(2):
            with self.subTest(submission=_):
                response = self.client.post(url, {"email": "learner@example.com"})
                self.assertEqual(response.status_code, 302)

        self.assertEqual(CourseEnrollment.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_delivery_failure_keeps_request_and_reports_the_error(self):
        with patch(
            "siteconfig.views.send_course_enrollment_confirmation",
            side_effect=EmailDeliveryError("email unavailable"),
        ):
            response = self.client.post(
                reverse("siteconfig:course_enroll", args=("task-2",)),
                {"email": "learner@example.com"},
                follow=True,
            )

        enrollment = CourseEnrollment.objects.get()
        self.assertFalse(enrollment.email_sent)
        self.assertContains(response, "we could not send the confirmation email")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend")
    def test_console_backend_does_not_claim_external_email_was_sent(self):
        with patch("sys.stdout", new_callable=StringIO):
            response = self.client.post(
                reverse("siteconfig:course_enroll", args=("grammar",)),
                {"email": "learner@example.com"},
                follow=True,
            )

        enrollment = CourseEnrollment.objects.get()
        self.assertFalse(enrollment.email_sent)
        self.assertContains(response, "prints emails to the server console")

    def test_unknown_course_returns_404(self):
        response = self.client.get(
            reverse("siteconfig:course_enroll", args=("not-a-course",))
        )

        self.assertEqual(response.status_code, 404)


class WebsiteSettingsAdminTests(TestCase):
    def test_admin_can_update_public_site_content(self):
        admin_user = get_user_model().objects.create_superuser(
            username="site-admin",
            email="admin@example.com",
            password="AdminPassword!314",
        )
        self.client.force_login(admin_user)

        response = self.client.post(
            reverse("admin:siteconfig_sitesettings_add"),
            {
                "site_name": "WriteBand Studio",
                "homepage_eyebrow": "Practice with purpose",
                "homepage_heading": "Write clearly.",
                "homepage_highlight": "Improve every day.",
                "homepage_tagline": "An updated homepage introduction.",
                "announcement": "New practice prompts are available.",
                "support_email": "support@example.com",
                "footer_tagline": "A new footer message.",
            },
        )

        self.assertEqual(response.status_code, 302)
        settings = SiteSettings.objects.get(pk=1)
        self.assertEqual(settings.site_name, "WriteBand Studio")
        self.assertEqual(settings.support_email, "support@example.com")

        homepage = self.client.get(reverse("home"))
        self.assertContains(homepage, "WriteBand Studio")
        self.assertContains(homepage, "Write clearly.")
        self.assertContains(homepage, "Practise IELTS Writing Task 1 and Task 2, take Reading tests")
        self.assertContains(homepage, "Explore WriteBand step by step")
        self.assertContains(homepage, "Get AI writing feedback")
        self.assertContains(homepage, "Track your progress")
        self.assertContains(homepage, "/static/images/writeband-logo-transparent.png")
        self.assertContains(homepage, "/static/images/writeband-logo-dark.png")
        self.assertContains(homepage, "/static/images/writeband-banner.png")
        self.assertContains(homepage, 'class="theme-toggle"')
        self.assertContains(homepage, "/static/js/theme.js")
        self.assertContains(homepage, "IELTS writing practice")
        self.assertContains(homepage, "Explore WriteBand")
        self.assertContains(homepage, "© ")
        self.assertContains(homepage, "New practice prompts are available.")
        self.assertContains(homepage, "mailto:support@example.com")


class AdminPanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser(
            username="content-admin",
            email="content-admin@example.com",
            password="AdminPassword!314",
        )

    def setUp(self):
        self.client.force_login(self.admin_user)

    def test_admin_exposes_users_prompts_attempts_reports_and_settings(self):
        admin_pages = (
            "admin:auth_user_changelist",
            "admin:practice_writingprompt_changelist",
            "admin:practice_writingresponse_changelist",
            "admin:practice_writingexamattempt_changelist",
            "admin:evaluation_writingevaluation_changelist",
            "admin:siteconfig_sitesettings_changelist",
            "admin:siteconfig_courseenrollment_changelist",
        )

        for page_name in admin_pages:
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertEqual(response.status_code, 200)

    def test_prompt_admin_includes_image_upload(self):
        response = self.client.get(reverse("admin:practice_writingprompt_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'type="file" name="question_image"')
        self.assertContains(response, "image_alt_text")
