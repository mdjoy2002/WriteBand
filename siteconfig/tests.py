from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import SiteSettings


class WebsiteSettingsTests(TestCase):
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
                self.assertContains(response, "2022059010")

    def test_homepage_shows_course_previews_and_free_plan_limits(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="courses"')
        self.assertContains(response, "IELTS Writing Bundle")
        self.assertContains(response, "৳100")
        self.assertContains(response, "৳500")
        self.assertContains(response, "Coming soon")
        self.assertContains(response, "no payment can be made yet")
        self.assertContains(response, "A free account is required to use study tools.")
        self.assertContains(response, "account-specific free-tier limits are not configured yet")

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
        self.assertContains(homepage, "your personal practice space for IELTS Writing")
        self.assertContains(homepage, "Explore WriteBand step by step")
        self.assertContains(homepage, "Get AI writing feedback")
        self.assertContains(homepage, "Track your progress")
        self.assertContains(homepage, "/static/images/writeband-logo.png")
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
