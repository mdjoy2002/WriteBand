import json
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from config.ai_providers import AIProviderError, generate_provider_text
from practice.models import WritingPrompt, WritingResponse

from .ai_tutor import TutorError, answer_student
from .models import TutorConversation, TutorTurn
from .views import MAX_CHAT_TURNS, MAX_CONTEXT_HISTORY


@override_settings(
    GEMINI_API_KEY="",
    GROQ_API_KEY="test-groq-key",
    OPENROUTER_API_KEY="test-openrouter-key",
)
class TutorViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="tutor-writer",
            password="TutorPassword!314",
        )
        cls.prompt = WritingPrompt.objects.get(slug="city-commuting-line-graph")

    def setUp(self):
        self.client.force_login(self.user)

    def test_tutor_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("chatbot:index"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('chatbot:index')}",
        )

    def test_tutor_page_offers_navigation_to_related_practice_tools(self):
        response = self.client.get(reverse("chatbot:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Explore more tools")
        self.assertContains(response, reverse("evaluation:index"))
        self.assertContains(response, reverse("reading:index"))
        self.assertContains(response, reverse("learning:vocabulary"))

    def test_prompt_link_loads_saved_answer_and_model_answer_context(self):
        WritingResponse.objects.create(
            user=self.user,
            prompt=self.prompt,
            response_text="My saved response about commuting.",
        )

        response = self.client.get(
            reverse("chatbot:index"),
            {"prompt": self.prompt.slug},
        )

        self.assertEqual(response.status_code, 200)
        context = self.client.session["tutor_context"]
        self.assertEqual(context["prompt_slug"], self.prompt.slug)
        self.assertEqual(
            context["student_response"],
            "My saved response about commuting.",
        )
        self.assertEqual(context["model_answer"], self.prompt.model_answer)
        self.assertContains(response, self.prompt.title)
        self.assertContains(response, "Explain the model answer")
        self.assertNotContains(response, "Tutor role")
        self.assertNotContains(response, 'name="provider"')
        self.assertContains(response, "Automatic fallback order: OpenRouter")
        self.assertContains(response, "Groq")

    def test_question_receives_context_and_is_saved_with_tutor_reply(self):
        context = {
            "prompt_title": self.prompt.title,
            "student_response": "The number increased.",
            "evaluation_report": {"overall_estimated_band": 6.5},
        }
        history = [
            {
                "question": "What is my band?",
                "answer": "It was estimated at 6.5.",
                "provider_label": "Groq",
            }
        ]
        session = self.client.session
        session["tutor_context"] = context
        session["tutor_messages"] = history
        session.save()

        with patch(
            "chatbot.views.answer_student",
            return_value=("এই বাক্যে subject-verb agreement ঠিক করুন।", "groq"),
        ) as mock_answer:
            response = self.client.post(
                reverse("chatbot:index"),
                {"message": "Correct my grammar."},
            )

        self.assertRedirects(response, reverse("chatbot:index"))
        mock_answer.assert_called_once_with(
            "Correct my grammar.",
            context,
            history,
        )
        self.assertEqual(
            self.client.session["tutor_messages"][-1],
            {
                "question": "Correct my grammar.",
                "answer": "এই বাক্যে subject-verb agreement ঠিক করুন।",
                "provider_label": "Groq",
            },
        )

    def test_conversation_is_limited_and_clear_keeps_study_context(self):
        context = {"prompt_title": self.prompt.title}
        history = [
            {
                "question": f"Question {number}",
                "answer": f"Answer {number}",
                "provider_label": "Groq",
            }
            for number in range(MAX_CHAT_TURNS)
        ]
        session = self.client.session
        session["tutor_context"] = context
        session["tutor_messages"] = history
        session.save()

        with patch(
            "chatbot.views.answer_student",
            return_value=("A new explanation.", "openrouter"),
        ) as tutor:
            response = self.client.post(
                reverse("chatbot:index"),
                {
                    "message": "Explain again.",
                },
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.client.session["tutor_messages"]), MAX_CHAT_TURNS)
        self.assertEqual(self.client.session["tutor_messages"][0], history[1])
        tutor.assert_called_once_with(
            "Explain again.",
            context,
            history[-MAX_CONTEXT_HISTORY:],
        )

        response = self.client.post(
            reverse("chatbot:index"),
            {"action": "clear"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session["tutor_messages"], [])
        self.assertEqual(self.client.session["tutor_context"], context)

    def test_tutor_history_is_saved_and_can_be_reopened(self):
        context = {"prompt_title": self.prompt.title}
        session = self.client.session
        session["tutor_context"] = context
        session.save()

        with patch(
            "chatbot.views.answer_student",
            return_value=("A focused explanation.", "groq"),
        ):
            response = self.client.post(
                reverse("chatbot:index"),
                {"message": "Explain my topic sentence."},
            )

        self.assertEqual(response.status_code, 302)
        conversation = TutorConversation.objects.get(user=self.user)
        saved_turn = TutorTurn.objects.get(conversation=conversation)
        self.assertEqual(conversation.context, context)
        self.assertEqual(saved_turn.question, "Explain my topic sentence.")

        self.client.session.flush()
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("chatbot:index"),
            {"conversation": conversation.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["turns"][0]["answer"],
            "A focused explanation.",
        )
        self.assertEqual(response.context["context"], context)
        self.assertContains(response, conversation.title)
        self.assertContains(response, 'aria-label="Previous tutor conversations"')

    def test_tutor_history_is_private_to_its_owner(self):
        other_user = User.objects.create_user(
            username="other-tutor-writer",
            password="OtherTutorPassword!314",
        )
        other_conversation = TutorConversation.objects.create(
            user=other_user,
            title="Another student's private conversation",
        )

        response = self.client.get(
            reverse("chatbot:index"),
            {"conversation": other_conversation.pk},
        )

        self.assertEqual(response.status_code, 404)

    def test_provider_error_is_shown_without_saving_a_turn(self):
        with patch(
            "chatbot.views.answer_student",
            side_effect=TutorError(
                "All configured AI providers failed. Groq is unavailable."
            ),
        ):
            response = self.client.post(
                reverse("chatbot:index"),
                {
                    "message": "Explain my writing.",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "All configured AI providers failed.")
        self.assertEqual(self.client.session.get("tutor_messages", []), [])

    def test_tutor_automatically_falls_back_to_next_configured_provider(self):
        context = {
            "student_response": "The number increase.",
            "evaluation_report": {"overall_estimated_band": 6.5},
        }
        history = [{"question": "Why?", "answer": "Because of agreement."}]
        with patch(
            "chatbot.ai_tutor.generate_provider_text",
            side_effect=[
                AIProviderError("OpenRouter is temporarily unavailable."),
                "Grammar explanation",
            ],
        ) as generate:
            answer = answer_student(
                "Correct this sentence.",
                context,
                history,
            )

        self.assertEqual(answer, ("Grammar explanation", "groq"))
        self.assertEqual(generate.call_count, 2)
        self.assertEqual(generate.call_args_list[0].args[0], "openrouter")
        self.assertEqual(generate.call_args_list[1].args[0], "groq")
        self.assertEqual(generate.call_args.kwargs["timeout_seconds"], 90)
        self.assertEqual(generate.call_args.kwargs["max_output_tokens"], 1200)
        self.assertIn("Infer whether", generate.call_args.args[1])
        payload = json.loads(generate.call_args.args[2])
        self.assertEqual(payload["context"], context)
        self.assertEqual(
            payload["recent_conversation"],
            [{"question": "Why?", "answer": "Because of agreement."}],
        )
        self.assertEqual(payload["current_question"], "Correct this sentence.")

    @override_settings(GEMINI_API_KEY="test-gemini-key")
    def test_tutor_uses_gemini_before_openrouter_and_groq(self):
        with patch(
            "chatbot.ai_tutor.generate_provider_text",
            return_value="A Gemini explanation.",
        ) as generate:
            answer = answer_student("How can I improve?", {}, [])

        self.assertEqual(answer, ("A Gemini explanation.", "gemini"))
        generate.assert_called_once()
        self.assertEqual(generate.call_args.args[0], "gemini")


@override_settings(
    GEMINI_API_KEY="",
    GROQ_API_KEY="test-groq-key",
    OPENROUTER_API_KEY="test-openrouter-key",
)
class TutorWidgetApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="widget-writer",
            password="WidgetPassword!314",
        )
        self.client.force_login(self.user)
        self.url = reverse("chatbot:widget_api")

    def test_widget_api_requires_login_with_json_response(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.json(),
            {
                "authenticated": False,
                "login_url": reverse("accounts:login"),
            },
        )

    def test_widget_api_returns_session_history_and_provider_status(self):
        turns = [
            {
                "question": "How can I improve?",
                "answer": "Use clearer topic sentences.",
                "provider_label": "Groq",
            }
        ]
        session = self.client.session
        session["tutor_messages"] = turns
        session.save()

        with patch("chatbot.views.configured_providers", return_value=["groq"]):
            response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "authenticated": True,
                "configured": True,
                "turns": turns,
            },
        )

    def test_widget_api_saves_valid_turn(self):
        with patch(
            "chatbot.views.answer_student",
            return_value=("Use a clearer topic sentence.", "groq"),
        ) as tutor:
            response = self.client.post(
                self.url,
                data=json.dumps({"message": "Help me improve."}),
                content_type="application/json",
            )

        self.assertEqual(response.status_code, 200)
        turn = {
            "question": "Help me improve.",
            "answer": "Use a clearer topic sentence.",
            "provider_label": "Groq",
        }
        self.assertEqual(response.json()["turn"], turn)
        self.assertEqual(self.client.session["tutor_messages"], [turn])
        self.assertEqual(TutorTurn.objects.get().question, "Help me improve.")
        tutor.assert_called_once_with("Help me improve.", {}, [])

    def test_widget_api_rejects_bad_payload_and_reports_provider_failure(self):
        invalid_response = self.client.post(
            self.url,
            data="{",
            content_type="application/json",
        )

        self.assertEqual(invalid_response.status_code, 400)
        self.assertIn("error", invalid_response.json())

        with patch(
            "chatbot.views.answer_student",
            side_effect=TutorError("The tutor is temporarily unavailable."),
        ):
            failure_response = self.client.post(
                self.url,
                data=json.dumps({"message": "Please explain."}),
                content_type="application/json",
            )

        self.assertEqual(failure_response.status_code, 502)
        self.assertEqual(
            failure_response.json()["error"],
            "The tutor is temporarily unavailable.",
        )
        self.assertEqual(self.client.session.get("tutor_messages", []), [])

    def test_widget_api_clear_preserves_study_context(self):
        session = self.client.session
        session["tutor_context"] = {"prompt_title": "A writing prompt"}
        session["tutor_messages"] = [
            {"question": "Question", "answer": "Answer"}
        ]
        session.save()

        response = self.client.post(
            self.url,
            data=json.dumps({"action": "clear"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"turns": []})
        self.assertEqual(self.client.session["tutor_messages"], [])
        self.assertEqual(
            self.client.session["tutor_context"],
            {"prompt_title": "A writing prompt"},
        )
        self.assertEqual(
            TutorConversation.objects.filter(user=self.user).count(),
            1,
        )

    def test_global_widget_renders_on_home_and_login_pages(self):
        for url in (reverse("home"), reverse("accounts:login")):
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "data-chat-widget")
                self.assertContains(response, f'data-api-url="{self.url}"')
                self.assertContains(response, "History")


@override_settings(
    GEMINI_API_KEY="",
    GROQ_API_KEY="test-groq-key",
    GROQ_MODEL="openai/gpt-oss-20b",
)
class ProviderClientTests(TestCase):
    @override_settings(
        GEMINI_API_KEY=" test-gemini-key ",
        GEMINI_MODEL=" gemini-3.6-flash ",
    )
    def test_gemini_json_mode_requests_json_response(self):
        response_body = json.dumps(
            {"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}
        ).encode("utf-8")
        with patch(
            "config.gemini.urlopen",
            return_value=BytesIO(response_body),
        ) as mock_urlopen:
            answer = generate_provider_text(
                "gemini",
                "Return a JSON object.",
                '{"question": "Help"}',
                json_mode=True,
            )

        self.assertEqual(answer, "{}")
        request = mock_urlopen.call_args.args[0]
        request_body = json.loads(request.data.decode("utf-8"))
        headers = {
            name.lower(): value for name, value in request.header_items()
        }
        self.assertEqual(
            request_body["generationConfig"]["responseMimeType"],
            "application/json",
        )
        self.assertIn(
            "/models/gemini-3.6-flash:generateContent",
            request.full_url,
        )
        self.assertEqual(headers["x-goog-api-key"], "test-gemini-key")

    @override_settings(
        GEMINI_API_KEY="test-gemini-key",
        GEMINI_MODEL="gemini-3.6-flash",
    )
    def test_gemini_http_error_includes_provider_detail(self):
        error_body = json.dumps(
            {"error": {"code": 400, "message": "Invalid JSON response mode."}}
        ).encode("utf-8")
        http_error = HTTPError(
            "https://generativelanguage.googleapis.com/",
            400,
            "Bad Request",
            {},
            BytesIO(error_body),
        )
        with patch("config.gemini.urlopen", side_effect=http_error):
            with self.assertRaisesRegex(
                AIProviderError,
                "Details: Invalid JSON response mode.",
            ):
                generate_provider_text(
                    "gemini",
                    "Return JSON.",
                    '{"question":"Help"}',
                    json_mode=True,
                )

    def test_groq_request_uses_configured_model_and_parses_reply(self):
        response_body = json.dumps(
            {"choices": [{"message": {"content": "A Bengali explanation."}}]}
        ).encode("utf-8")
        with patch(
            "config.ai_providers.urlopen",
            return_value=BytesIO(response_body),
        ) as mock_urlopen:
            answer = generate_provider_text(
                "groq",
                "System instructions",
                '{"question": "Help"}',
            )

        self.assertEqual(answer, "A Bengali explanation.")
        request = mock_urlopen.call_args.args[0]
        request_body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(
            request.get_header("Authorization"),
            "Bearer test-groq-key",
        )
        self.assertEqual(request_body["model"], "openai/gpt-oss-20b")
        self.assertEqual(request_body["max_completion_tokens"], 1200)
        self.assertEqual(request_body["messages"][0]["role"], "system")
        self.assertEqual(mock_urlopen.call_args.kwargs["timeout"], 90)

    @override_settings(
        OPENROUTER_API_KEY="test-openrouter-key",
        OPENROUTER_MODEL="openai/gpt-4o",
        OPENROUTER_HTTP_REFERER="https://writeband.example",
        OPENROUTER_APP_NAME="WriteBand test",
    )
    def test_openrouter_request_uses_its_chat_endpoint_and_model(self):
        response_body = json.dumps(
            {"choices": [{"message": {"content": "OpenRouter response."}}]}
        ).encode("utf-8")
        with patch(
            "config.ai_providers.urlopen",
            return_value=BytesIO(response_body),
        ) as mock_urlopen:
            answer = generate_provider_text(
                "openrouter",
                "System instructions",
                '{"question": "Help"}',
            )

        request = mock_urlopen.call_args.args[0]
        request_body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(answer, "OpenRouter response.")
        self.assertEqual(
            request.full_url,
            "https://openrouter.ai/api/v1/chat/completions",
        )
        self.assertEqual(request_body["model"], "openai/gpt-4o")
        self.assertEqual(request_body["max_tokens"], 1200)
        headers = {
            name.lower(): value for name, value in request.header_items()
        }
        self.assertEqual(headers["http-referer"], "https://writeband.example")
        self.assertEqual(headers["x-title"], "WriteBand test")

    @override_settings(
        OPENROUTER_API_KEY="test-openrouter-key",
        OPENROUTER_MODEL="openai/gpt-oss-20b",
    )
    def test_openrouter_json_mode_requests_structured_output(self):
        response_body = json.dumps(
            {"choices": [{"message": {"content": "{}"}}]}
        ).encode("utf-8")
        with patch(
            "config.ai_providers.urlopen",
            return_value=BytesIO(response_body),
        ) as mock_urlopen:
            generate_provider_text(
                "openrouter",
                "Return a JSON object.",
                '{"task": "evaluate"}',
                json_mode=True,
            )

        request = mock_urlopen.call_args.args[0]
        request_body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(
            request_body["response_format"],
            {"type": "json_object"},
        )
