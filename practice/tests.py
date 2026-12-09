from io import BytesIO
from tempfile import TemporaryDirectory
from datetime import timedelta

from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import (
    WritingExamAttempt,
    WritingPracticeSubmission,
    WritingPrompt,
    WritingResponse,
)


class WritingPracticeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="practice-writer",
            password="PracticePassword!314",
        )
        cls.task_1_prompt = WritingPrompt.objects.get(slug="city-commuting-line-graph")
        cls.task_2_prompt = WritingPrompt.objects.get(slug="opinion-essay-public-transport")

    def setUp(self):
        self.client.force_login(self.user)

    def test_homepage_previews_features_and_account_access_for_guests(self):
        self.client.logout()

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "IELTS writing practice")
        self.assertContains(response, "AI writing evaluation")
        self.assertContains(response, "AI IELTS tutor")
        self.assertContains(response, "Student dashboard")
        self.assertContains(response, "Learning tools")
        self.assertContains(response, reverse("accounts:register"))
        self.assertContains(response, reverse("accounts:login"))

    def test_practice_library_prompts_and_model_answers_require_login(self):
        self.client.logout()
        urls = (
            reverse("practice:index"),
            reverse("practice:prompt_detail", args=(self.task_1_prompt.slug,)),
            reverse("practice:model_answer", args=(self.task_1_prompt.slug,)),
        )

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    f"{reverse('accounts:login')}?next={url}",
                )

    def test_library_lists_all_task_types_and_starter_prompts(self):
        response = self.client.get(reverse("practice:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Academic Writing Task 1")
        self.assertContains(response, "General Training Task 1")
        self.assertContains(response, "Writing Task 2")
        self.assertContains(response, "Process Diagram")
        self.assertContains(response, "Two-part Question")
        self.assertEqual(WritingPrompt.objects.filter(is_active=True).count(), 14)

    def test_academic_task_1_prompts_show_matching_visuals(self):
        prompts = WritingPrompt.objects.filter(category__startswith="academic_")
        self.assertEqual(prompts.count(), 6)

        for prompt in prompts:
            with self.subTest(prompt=prompt.slug):
                self.assertTrue(prompt.default_question_visual)
                self.assertTrue(finders.find(prompt.default_question_visual))
                response = self.client.get(
                    reverse("practice:prompt_detail", args=(prompt.slug,))
                )
                self.assertContains(
                    response,
                    f'src="{static(prompt.default_question_visual)}"',
                )
                self.assertContains(
                    response,
                    f'alt="{prompt.question_visual_alt_text}"',
                )

        other_prompts = WritingPrompt.objects.exclude(
            category__startswith="academic_"
        )
        self.assertFalse(any(prompt.default_question_visual for prompt in other_prompts))

    def test_every_starter_prompt_has_a_complete_model_answer(self):
        prompts = WritingPrompt.objects.filter(is_active=True)
        self.assertEqual(prompts.count(), 14)
        for prompt in prompts:
            with self.subTest(prompt=prompt.slug):
                self.assertTrue(prompt.model_answer)
                self.assertTrue(prompt.vocabulary_explanations)
                self.assertTrue(prompt.sentence_structures)
                expected_minimum = 250 if prompt.category.startswith("task_2_") else 150
                self.assertGreaterEqual(
                    len(prompt.model_answer.split()),
                    expected_minimum,
                )

    def test_model_answer_page_shows_sample_and_language_notes(self):
        response = self.client.get(
            reverse(
                "practice:model_answer",
                args=(self.task_1_prompt.slug,),
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Band 9-style model answer")
        self.assertContains(response, "not an official IELTS answer")
        self.assertContains(response, "accounting for")
        self.assertContains(response, "Sentence structures")

    def test_prompt_page_links_to_its_model_answer(self):
        response = self.client.get(
            reverse(
                "practice:prompt_detail",
                args=(self.task_1_prompt.slug,),
            )
        )

        self.assertContains(response, "View model answer")

    def test_prompt_editor_shows_recommended_words_and_timer(self):
        response = self.client.get(
            reverse("practice:prompt_detail", args=(self.task_1_prompt.slug,))
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-min-words=\"150\"")
        self.assertContains(response, "data-time-limit=\"20\"")
        self.assertContains(response, "Write at least 150 words")

        response = self.client.get(
            reverse("practice:prompt_detail", args=(self.task_2_prompt.slug,))
        )
        self.assertContains(response, "data-min-words=\"250\"")
        self.assertContains(response, "data-time-limit=\"40\"")

    def test_uploaded_question_image_is_visible_on_prompt_page(self):
        image_buffer = BytesIO()
        Image.new("RGB", (4, 4), color="white").save(image_buffer, format="PNG")
        upload = SimpleUploadedFile(
            "commuting-chart.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.task_1_prompt.question_image.save(
                    upload.name,
                    upload,
                    save=False,
                )
                self.task_1_prompt.image_alt_text = "Greyford commuting line graph"
                self.task_1_prompt.save(
                    update_fields=("question_image", "image_alt_text")
                )

                response = self.client.get(
                    reverse(
                        "practice:prompt_detail",
                        args=(self.task_1_prompt.slug,),
                    )
                )

                self.assertContains(
                    response,
                    'alt="Greyford commuting line graph"',
                )
                self.assertContains(response, self.task_1_prompt.question_image.url)

    def test_only_authenticated_users_can_save_their_own_response(self):
        detail_url = reverse(
            "practice:prompt_detail",
            args=(self.task_1_prompt.slug,),
        )
        self.client.logout()
        response = self.client.post(detail_url, {"response_text": "My first draft."})
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={detail_url}",
        )
        self.assertFalse(WritingResponse.objects.exists())

        self.client.force_login(self.user)
        response = self.client.post(detail_url, {"response_text": "My first draft."})
        self.assertRedirects(response, detail_url)
        saved = WritingResponse.objects.get(user=self.user, prompt=self.task_1_prompt)
        self.assertEqual(saved.response_text, "My first draft.")

        response = self.client.post(detail_url, {"response_text": "An updated draft."})
        self.assertRedirects(response, detail_url)
        self.assertEqual(WritingResponse.objects.filter(user=self.user).count(), 1)
        saved.refresh_from_db()
        self.assertEqual(saved.response_text, "An updated draft.")
        self.assertEqual(
            list(
                WritingPracticeSubmission.objects.filter(
                    user=self.user,
                    prompt=self.task_1_prompt,
                ).order_by("pk").values_list("response_text", flat=True)
            ),
            ["My first draft.", "An updated draft."],
        )


class WritingExamTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="exam-writer",
            password="ExamPassword!314",
        )
        cls.task1_prompt = WritingPrompt.objects.get(slug="city-commuting-line-graph")
        cls.task2_prompt = WritingPrompt.objects.get(slug="opinion-essay-public-transport")

    def create_attempt(self, **kwargs):
        return WritingExamAttempt.objects.create(
            user=self.user,
            task1_prompt=self.task1_prompt,
            task2_prompt=self.task2_prompt,
            **kwargs,
        )

    def test_exam_requires_login(self):
        response = self.client.get(reverse("practice:exam_index"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('practice:exam_index')}",
        )

    def test_start_creates_full_exam_with_sixty_minute_deadline(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("practice:start_exam"))
        attempt = WritingExamAttempt.objects.get(user=self.user)
        self.assertRedirects(
            response,
            reverse("practice:exam_session", args=(attempt.pk,)),
        )
        self.assertIn(
            attempt.task1_prompt.category,
            {
                "academic_line_graph",
                "academic_bar_chart",
                "academic_pie_chart",
                "academic_table",
                "academic_map",
                "academic_process",
                "general_formal_letter",
                "general_semi_formal_letter",
                "general_informal_letter",
            },
        )
        self.assertTrue(attempt.task2_prompt.category.startswith("task_2_"))
        self.assertEqual(
            attempt.deadline_at - attempt.started_at,
            timedelta(minutes=60),
        )

        response = self.client.get(response.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TIME REMAINING")
        self.assertContains(response, "Task 1")
        self.assertContains(response, "Task 2")
        self.assertContains(response, "data-exam-form")

    def test_autosave_and_manual_submission_are_saved_to_history(self):
        self.client.force_login(self.user)
        attempt = self.create_attempt()
        autosave_url = reverse("practice:exam_autosave", args=(attempt.pk,))
        response = self.client.post(
            autosave_url,
            {
                "task1_response": "Task one draft",
                "task2_response": "Task two draft",
            },
        )
        self.assertEqual(response.status_code, 200)
        attempt.refresh_from_db()
        self.assertEqual(attempt.task1_response, "Task one draft")
        self.assertEqual(attempt.task2_response, "Task two draft")

        response = self.client.post(
            reverse("practice:exam_submit", args=(attempt.pk,)),
            {
                "task1_response": "Final task one",
                "task2_response": "Final task two",
                "auto_submitted": "0",
            },
        )
        self.assertRedirects(
            response,
            reverse("practice:exam_attempt_detail", args=(attempt.pk,)),
        )
        attempt.refresh_from_db()
        self.assertIsNotNone(attempt.submitted_at)
        self.assertFalse(attempt.auto_submitted)
        self.assertEqual(attempt.task1_response, "Final task one")
        self.assertEqual(attempt.task2_response, "Final task two")
        history_response = self.client.get(reverse("practice:exam_history"))
        self.assertContains(history_response, "Submitted by you")
        detail_response = self.client.get(
            reverse("practice:exam_attempt_detail", args=(attempt.pk,))
        )
        self.assertContains(detail_response, "Final task one")

    def test_expired_attempt_is_automatically_submitted(self):
        self.client.force_login(self.user)
        attempt = self.create_attempt(
            started_at=timezone.now() - timedelta(minutes=61),
            task1_response="Saved before time ran out",
        )
        response = self.client.get(
            reverse("practice:exam_session", args=(attempt.pk,)),
        )
        self.assertRedirects(
            response,
            reverse("practice:exam_attempt_detail", args=(attempt.pk,)),
        )
        attempt.refresh_from_db()
        self.assertEqual(attempt.submitted_at, attempt.deadline_at)
        self.assertTrue(attempt.auto_submitted)
        detail_response = self.client.get(
            reverse("practice:exam_attempt_detail", args=(attempt.pk,))
        )
        self.assertContains(detail_response, "submitted automatically")

    def test_autosave_at_deadline_saves_final_text_and_submits(self):
        self.client.force_login(self.user)
        attempt = self.create_attempt(started_at=timezone.now() - timedelta(minutes=61))
        response = self.client.post(
            reverse("practice:exam_autosave", args=(attempt.pk,)),
            {"task1_response": "Last task one words", "task2_response": "Last task two words"},
        )
        self.assertEqual(response.status_code, 409)
        attempt.refresh_from_db()
        self.assertEqual(attempt.task1_response, "Last task one words")
        self.assertEqual(attempt.task2_response, "Last task two words")
        self.assertTrue(attempt.auto_submitted)
