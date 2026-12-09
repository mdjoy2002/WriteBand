import json
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from config.ai_providers import AIProviderError
from practice.models import WritingPrompt, WritingResponse

from .models import WritingEvaluation
from .ai_service import (
    EvaluationConfigurationError,
    EvaluationServiceError,
    _normalize_report,
    evaluate_writing,
)


def provider_report():
    return {
        "criteria": {
            "task_achievement_response": {
                "band": 6.5,
                "feedback": "The response addresses the main parts of the prompt.",
            },
            "coherence_cohesion": {
                "band": 7,
                "feedback": "Ideas are ordered clearly with useful transitions.",
            },
            "lexical_resource": {
                "band": 6.5,
                "feedback": "Vocabulary is appropriate, with some repetition.",
            },
            "grammatical_range_accuracy": {
                "band": 7,
                "feedback": "Sentence forms vary and errors rarely affect meaning.",
            },
        },
        "grammar_mistakes": [
            {
                "original": "The number increase.",
                "correction": "The number increases.",
                "explanation": "Use subject-verb agreement.",
            }
        ],
        "vocabulary_improvements": [
            {
                "word_or_phrase": "a lot",
                "suggestion": "substantially",
                "reason": "This is more precise in formal writing.",
            }
        ],
        "sentence_corrections": [
            {
                "original": "The city grew. It changed quickly.",
                "revision": "The city grew and changed rapidly.",
                "reason": "Combining the ideas improves flow.",
            }
        ],
        "paragraph_improvements": [
            {
                "paragraph_number": 1,
                "feedback": "Add a clearer topic sentence.",
                "suggested_revision": "Overall, the figures show steady growth.",
            }
        ],
        "off_topic": {
            "detected": False,
            "explanation": "The response remains focused on the prompt.",
        },
        "strengths": ["The main trend is identified."],
        "weaknesses": ["Some comparisons need more detail."],
        "improvement_suggestions": ["Support each comparison with a figure."],
    }


def gemini_response(report=None):
    content = json.dumps(report or provider_report())
    return BytesIO(
        json.dumps(
            {
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": content}]},
                    }
                ]
            }
        ).encode("utf-8")
    )


@override_settings(OPENROUTER_API_KEY="", GROQ_API_KEY="")
class GeminiEvaluationServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.task1_prompt = WritingPrompt.objects.get(
            slug="city-commuting-line-graph"
        )
        cls.task2_prompt = WritingPrompt.objects.get(
            slug="opinion-essay-public-transport"
        )

    @override_settings(
        GEMINI_API_KEY="test-gemini-key",
        GEMINI_MODEL="gemini-3.6-flash",
    )
    @patch("config.gemini.urlopen")
    def test_sends_prompt_and_response_and_normalizes_report(self, mock_urlopen):
        mock_urlopen.return_value = gemini_response()

        report = evaluate_writing(
            self.task1_prompt,
            "The number of commuters increased over the period.",
        )

        request = mock_urlopen.call_args.args[0]
        request_body = json.loads(request.data.decode("utf-8"))
        user_content = json.loads(
            request_body["contents"][0]["parts"][0]["text"]
        )
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("X-goog-api-key"), "test-gemini-key")
        self.assertEqual(
            user_content["task_type"],
            self.task1_prompt.get_category_display(),
        )
        self.assertEqual(
            user_content["student_response"],
            "The number of commuters increased over the period.",
        )
        self.assertEqual(
            request_body["generationConfig"]["responseMimeType"],
            "application/json",
        )
        self.assertEqual(report["overall_estimated_band"], 7.0)
        self.assertEqual(report["criteria"][0]["name"], "Task Achievement")
        self.assertEqual(report["paragraph_improvements"][0]["paragraph_number"], 1)

    @override_settings(GEMINI_API_KEY="")
    def test_missing_api_key_fails_without_sending_a_request(self):
        with patch("config.gemini.urlopen") as mock_urlopen:
            with self.assertRaises(EvaluationConfigurationError):
                evaluate_writing(self.task1_prompt, "A complete response.")
        mock_urlopen.assert_not_called()

    @override_settings(
        GEMINI_API_KEY="test-gemini-key",
        GEMINI_MODEL="gemini-3.6-flash",
    )
    def test_temporary_503_is_retried_once(self):
        unavailable = HTTPError(
            "https://generativelanguage.googleapis.com/",
            503,
            "Unavailable",
            {"Retry-After": "1"},
            None,
        )
        with (
            patch(
                "config.gemini.urlopen",
                side_effect=[unavailable, gemini_response()],
            ) as mock_urlopen,
            patch("config.gemini.time.sleep") as mock_sleep,
        ):
            report = evaluate_writing(self.task1_prompt, "A short writing response.")

        self.assertEqual(mock_urlopen.call_count, 2)
        mock_sleep.assert_called_once_with(1.0)
        self.assertEqual(report["overall_estimated_band"], 7.0)

    @override_settings(
        GEMINI_API_KEY="test-gemini-key",
        GEMINI_MODEL="gemini-3.6-flash",
    )
    def test_repeated_503_returns_a_clear_temporary_error(self):
        unavailable = HTTPError(
            "https://generativelanguage.googleapis.com/",
            503,
            "Unavailable",
            {},
            None,
        )
        with (
            patch(
                "config.gemini.urlopen",
                side_effect=[unavailable, unavailable],
            ) as mock_urlopen,
            patch("config.gemini.time.sleep"),
        ):
            with self.assertRaisesMessage(
                EvaluationServiceError,
                "Gemini is temporarily unavailable (503).",
            ):
                evaluate_writing(self.task1_prompt, "A short writing response.")

        self.assertEqual(mock_urlopen.call_count, 2)

    @override_settings(
        GEMINI_API_KEY="test-gemini-key",
        GEMINI_MODEL="gemini-3.6-flash",
    )
    def test_timeout_returns_a_clear_retry_message(self):
        with patch(
            "config.gemini.urlopen",
            side_effect=TimeoutError,
        ) as mock_urlopen:
            with self.assertRaisesMessage(
                EvaluationServiceError,
                "Gemini did not respond within 45 seconds.",
            ):
                evaluate_writing(self.task1_prompt, "A short writing response.")
        self.assertEqual(mock_urlopen.call_args.kwargs["timeout"], 45)

    @override_settings(
        GEMINI_API_KEY="test-gemini-key",
        GEMINI_MODEL="gemini-3.6-flash",
        OPENROUTER_API_KEY="test-openrouter-key",
        OPENROUTER_MODEL="openai/gpt-oss-20b",
        GROQ_API_KEY="test-groq-key",
        GROQ_MODEL="openai/gpt-oss-20b",
    )
    @patch(
        "evaluation.ai_service.generate_provider_text",
        side_effect=[
            AIProviderError("Gemini's request limit or quota was reached."),
            "not valid JSON",
            json.dumps(provider_report()),
        ],
    )
    def test_evaluation_falls_back_across_all_providers(
        self,
        mock_generate,
    ):
        report = evaluate_writing(self.task1_prompt, "A complete response.")

        self.assertEqual(report["overall_estimated_band"], 7.0)
        self.assertEqual(mock_generate.call_count, 3)
        self.assertEqual(
            [call.args[0] for call in mock_generate.call_args_list],
            ["gemini", "openrouter", "groq"],
        )
        self.assertIsNone(mock_generate.call_args_list[0].kwargs["response_schema"])
        self.assertTrue(mock_generate.call_args_list[0].kwargs["json_mode"])
        self.assertTrue(mock_generate.call_args_list[1].kwargs["json_mode"])

    def test_invalid_band_score_is_rejected(self):
        data = provider_report()
        data["criteria"]["lexical_resource"]["band"] = 9.5

        with self.assertRaises(EvaluationServiceError):
            _normalize_report(data, self.task1_prompt)

    def test_task_two_uses_task_response_label(self):
        report = _normalize_report(provider_report(), self.task2_prompt)

        self.assertEqual(report["criteria"][0]["name"], "Task Response")


class EvaluationViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="evaluation-writer",
            password="EvaluationPassword!314",
        )
        cls.prompt = WritingPrompt.objects.get(slug="city-commuting-line-graph")

    def test_evaluation_requires_login(self):
        response = self.client.get(reverse("evaluation:index"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('evaluation:index')}",
        )

    def test_selected_saved_response_is_prefilled(self):
        self.client.force_login(self.user)
        WritingResponse.objects.create(
            user=self.user,
            prompt=self.prompt,
            response_text="A saved response about commuting.",
        )

        response = self.client.get(
            reverse("evaluation:index"),
            {"prompt": self.prompt.slug},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A saved response about commuting.")
        self.assertContains(response, "not official IELTS results")

    @override_settings(GEMINI_API_KEY="test-gemini-key")
    @patch("evaluation.views.evaluate_writing")
    def test_submission_renders_all_feedback_categories(self, mock_evaluate):
        self.client.force_login(self.user)
        mock_evaluate.return_value = _normalize_report(
            provider_report(),
            self.prompt,
        )

        response = self.client.post(
            reverse("evaluation:index"),
            {
                "prompt": self.prompt.pk,
                "response_text": "The number of commuters increased over time.",
            },
        )

        self.assertEqual(response.status_code, 200)
        mock_evaluate.assert_called_once_with(
            self.prompt,
            "The number of commuters increased over time.",
        )
        self.assertContains(response, "Overall estimated band")
        self.assertContains(response, "Grammar mistakes")
        self.assertContains(response, "Vocabulary improvements")
        self.assertContains(response, "Sentence corrections")
        self.assertContains(response, "Paragraph improvement")
        self.assertNotContains(response, "Possible off-topic writing")
        self.assertContains(response, "Discuss my feedback")
        tutor_context = self.client.session["tutor_context"]
        self.assertEqual(
            tutor_context["student_response"],
            "The number of commuters increased over time.",
        )
        self.assertEqual(tutor_context["evaluation_report"], mock_evaluate.return_value)
        self.assertEqual(self.client.session["tutor_messages"], [])
        saved_evaluation = WritingEvaluation.objects.get(user=self.user)
        self.assertEqual(saved_evaluation.prompt, self.prompt)
        self.assertEqual(saved_evaluation.overall_band, 7.0)
        self.assertEqual(saved_evaluation.report, mock_evaluate.return_value)
        self.assertNotIn(
            "The number of commuters increased over time.",
            str(saved_evaluation.report),
        )

    @override_settings(
        GEMINI_API_KEY="",
        OPENROUTER_API_KEY="",
        GROQ_API_KEY="",
    )
    def test_missing_configuration_is_explained_without_provider_call(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("evaluation:index"),
            {
                "prompt": self.prompt.pk,
                "response_text": "The number of commuters increased over time.",
            },
        )

        self.assertContains(response, "No AI provider is configured.")
        self.assertContains(response, "GEMINI_API_KEY")

    def test_provider_failure_is_shown_to_the_student(self):
        self.client.force_login(self.user)
        with patch(
            "evaluation.views.evaluate_writing",
            side_effect=EvaluationServiceError(
                "Gemini's request limit or quota was reached."
            ),
        ):
            response = self.client.post(
                reverse("evaluation:index"),
                {
                    "prompt": self.prompt.pk,
                    "response_text": "The number of commuters increased over time.",
                },
            )

        self.assertContains(response, "request limit or quota was reached")
        self.assertNotContains(response, "Overall estimated band")
        self.assertFalse(WritingEvaluation.objects.exists())

    def test_response_over_limit_is_rejected_before_provider_call(self):
        self.client.force_login(self.user)
        with patch("evaluation.views.evaluate_writing") as mock_evaluate:
            response = self.client.post(
                reverse("evaluation:index"),
                {
                    "prompt": self.prompt.pk,
                    "response_text": "x" * 12001,
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at most 12000 characters")
        mock_evaluate.assert_not_called()
