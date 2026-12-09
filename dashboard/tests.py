from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from evaluation.models import WritingEvaluation
from practice.models import (
    WritingExamAttempt,
    WritingPracticeSubmission,
    WritingPrompt,
)


def evaluation_report(grammar_band=5.5, weakness="Grammar accuracy needs attention."):
    return {
        "criteria": [
            {"key": "task_achievement_response", "band": 6.5},
            {"key": "coherence_cohesion", "band": 6.0},
            {"key": "lexical_resource", "band": 6.5},
            {"key": "grammatical_range_accuracy", "band": grammar_band},
        ],
        "weaknesses": [weakness],
        "improvement_suggestions": ["Check subject-verb agreement."],
    }


class StudentDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="dashboard-writer",
            password="DashboardPassword!314",
        )
        cls.other_user = User.objects.create_user(
            username="another-writer",
            password="AnotherPassword!314",
        )
        cls.task1_prompt = WritingPrompt.objects.get(
            slug="city-commuting-line-graph"
        )
        cls.task2_prompt = WritingPrompt.objects.get(
            slug="opinion-essay-public-transport"
        )

    def create_evaluation(self, user, prompt, band, report=None):
        return WritingEvaluation.objects.create(
            user=user,
            prompt=prompt,
            overall_band=band,
            report=report or evaluation_report(),
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard:index"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('dashboard:index')}",
        )

    def test_empty_dashboard_shows_starting_state(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'data-personal-greeting data-name="dashboard-writer"',
        )
        self.assertContains(response, "Tip for dashboard-writer:")
        self.assertContains(response, "Review your recent trend and weakest criterion")
        self.assertContains(response, "Your progress starts with a first evaluation")
        self.assertContains(response, "Only successful AI evaluations")
        self.assertNotContains(response, "Band score progression")
        self.assertEqual(response.context["total_tests"], 0)

    def test_dashboard_calculates_metrics_and_insights_for_current_user(self):
        self.client.force_login(self.user)
        self.create_evaluation(self.user, self.task1_prompt, 6.0)
        self.create_evaluation(self.user, self.task1_prompt, 6.5)
        self.create_evaluation(self.user, self.task2_prompt, 7.5)
        self.create_evaluation(
            self.other_user,
            self.task2_prompt,
            9.0,
            evaluation_report(grammar_band=9.0, weakness="Other student's feedback."),
        )

        response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tests"], 3)
        self.assertAlmostEqual(float(response.context["average_band"]), 20 / 3)
        self.assertEqual(float(response.context["highest_band"]), 7.5)
        self.assertEqual(float(response.context["task1_average"]), 6.25)
        self.assertEqual(float(response.context["task2_average"]), 7.5)
        self.assertEqual(response.context["task1_count"], 2)
        self.assertEqual(response.context["task2_count"], 1)
        self.assertEqual(len(response.context["progress_chart"]["points"]), 3)
        self.assertEqual(
            response.context["weakest_criteria"][0]["name"],
            "Grammatical Range & Accuracy",
        )
        self.assertEqual(
            response.context["common_weaknesses"][0]["text"],
            "Grammar accuracy needs attention.",
        )
        self.assertEqual(response.context["common_weaknesses"][0]["count"], 3)
        self.assertContains(response, "Prioritize Task 1 practice")
        self.assertContains(response, "Recent test history")
        self.assertNotContains(response, "Other student")

    def test_dashboard_time_range_compares_with_the_previous_period(self):
        self.client.force_login(self.user)
        older = self.create_evaluation(self.user, self.task1_prompt, 5.0)
        WritingEvaluation.objects.filter(pk=older.pk).update(
            created_at=timezone.now() - timedelta(days=10)
        )
        self.create_evaluation(self.user, self.task2_prompt, 7.0)

        response = self.client.get(reverse("dashboard:index"), {"range": "7d"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tests"], 1)
        self.assertEqual(float(response.context["average_band"]), 7.0)
        self.assertEqual(float(response.context["period_delta"]), 2.0)
        self.assertContains(response, "Average band change vs previous period")

    def test_dashboard_rejects_an_unknown_analytics_range(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:index"), {"range": "forever"})

        self.assertEqual(response.status_code, 400)

    def test_history_requires_login(self):
        response = self.client.get(reverse("dashboard:history"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('dashboard:history')}",
        )

    def test_history_shows_only_current_users_task_exam_evaluation_and_chat_data(self):
        self.client.force_login(self.user)
        WritingPracticeSubmission.objects.create(
            user=self.user,
            prompt=self.task1_prompt,
            response_text="My saved practice response.",
        )
        WritingPracticeSubmission.objects.create(
            user=self.other_user,
            prompt=self.task2_prompt,
            response_text="Another student's private response.",
        )
        WritingExamAttempt.objects.create(
            user=self.user,
            task1_prompt=self.task1_prompt,
            task2_prompt=self.task2_prompt,
            task1_response="Task one answer",
            task2_response="Task two answer",
            submitted_at=timezone.now(),
        )
        WritingExamAttempt.objects.create(
            user=self.other_user,
            task1_prompt=self.task1_prompt,
            task2_prompt=self.task2_prompt,
            task1_response="Private other attempt",
            submitted_at=timezone.now(),
        )
        self.create_evaluation(self.user, self.task1_prompt, 6.5)
        self.create_evaluation(self.other_user, self.task2_prompt, 9.0)
        session = self.client.session
        session["tutor_messages"] = [
            {
                "question": "How do I improve my introduction?",
                "answer": "Start with a clear position.",
                "provider_label": "Groq",
            }
        ]
        session.save()

        response = self.client.get(reverse("dashboard:history"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My saved practice response.")
        self.assertContains(response, "Review attempt")
        self.assertContains(response, "6.5")
        self.assertContains(response, "How do I improve my introduction?")
        self.assertContains(response, "Start with a clear position.")
        self.assertNotContains(response, "Another student's private response.")
        self.assertNotContains(response, "Private other attempt")
        self.assertEqual(len(response.context["practice_submissions"]), 1)
        self.assertEqual(len(response.context["exam_attempts"]), 1)
        self.assertEqual(len(response.context["evaluations"]), 1)
        self.assertEqual(len(response.context["chat_turns"]), 1)
