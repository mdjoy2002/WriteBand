import json
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import (
    ReadingAnswerOption,
    ReadingAIFeature,
    ReadingAIInteraction,
    ReadingAttempt,
    ReadingBandConversion,
    ReadingPassage,
    ReadingQuestion,
    ReadingQuestionType,
    ReadingStudentAnswer,
    ReadingTest,
    SavedVocabulary,
)
from .services import (
    answer_is_correct,
    build_question_snapshot,
    validate_student_answer,
)


class ReadingTestDataMixin:
    def create_test(self, *, test_format=ReadingTest.Format.PRACTICE, test_type=ReadingTest.TestType.ACADEMIC):
        test = ReadingTest.objects.create(
            test_type=test_type,
            test_format=test_format,
            title=f"{test_type} reading practice",
            slug=f"{test_type}-{test_format}-test",
            is_published=True,
        )
        passage = ReadingPassage.objects.create(
            test=test,
            section_number=1,
            title="A short passage",
            body="A short passage about rivers, cities, and clean water.",
        )
        return test, passage

    def create_question(
        self,
        test,
        passage,
        number,
        question_type,
        *,
        allow_multiple_answers=False,
        correct_answers=None,
        secret=False,
    ):
        is_option = question_type in {
            ReadingQuestionType.MULTIPLE_CHOICE,
            ReadingQuestionType.MATCHING_HEADINGS,
            ReadingQuestionType.MATCHING_INFORMATION,
            ReadingQuestionType.MATCHING_FEATURES,
            ReadingQuestionType.MATCHING_SENTENCE_ENDINGS,
        }
        if correct_answers is None:
            if question_type == ReadingQuestionType.TRUE_FALSE_NOT_GIVEN:
                correct_answers = ["True"]
            elif question_type == ReadingQuestionType.YES_NO_NOT_GIVEN:
                correct_answers = ["Yes"]
            elif is_option:
                correct_answers = ["A", "B"] if allow_multiple_answers else ["B"]
            else:
                correct_answers = ["ultra secret answer"] if secret else ["accepted answer"]
        question = ReadingQuestion.objects.create(
            test=test,
            passage=passage,
            question_number=number,
            question_type=question_type,
            question_text=f"Question {number}: choose or enter your answer.",
            correct_answers=correct_answers,
            explanation="SECRET_EXPLANATION_FOR_TESTING" if secret else "Look for evidence in the passage.",
            allow_multiple_answers=allow_multiple_answers,
            word_limit=3,
        )
        if is_option:
            ReadingAnswerOption.objects.create(
                question=question,
                label="A",
                text="First option",
                sort_order=1,
            )
            ReadingAnswerOption.objects.create(
                question=question,
                label="B",
                text="Second option",
                sort_order=2,
            )
        return question


class ReadingQuestionTypeTests(ReadingTestDataMixin, TestCase):
    def setUp(self):
        self.test, self.passage = self.create_test()

    def test_all_fourteen_question_types_use_their_expected_input_and_validate(self):
        question_types = [value for value, _ in ReadingQuestionType.choices]
        self.assertEqual(len(question_types), 14)

        for number, question_type in enumerate(question_types, 1):
            with self.subTest(question_type=question_type):
                multiple = question_type == ReadingQuestionType.MULTIPLE_CHOICE
                question = self.create_question(
                    self.test,
                    self.passage,
                    number,
                    question_type,
                    allow_multiple_answers=multiple,
                )
                snapshot = build_question_snapshot(
                    self.test,
                    scope=ReadingAttempt.Scope.QUESTION_TYPE,
                    passage=self.passage,
                    question_type=question_type,
                )["questions"][0]

                if question_type in {
                    ReadingQuestionType.MULTIPLE_CHOICE,
                    ReadingQuestionType.TRUE_FALSE_NOT_GIVEN,
                    ReadingQuestionType.YES_NO_NOT_GIVEN,
                }:
                    self.assertIn(snapshot["input_kind"], {"radio", "checkbox"})
                elif question_type in {
                    ReadingQuestionType.MATCHING_HEADINGS,
                    ReadingQuestionType.MATCHING_INFORMATION,
                    ReadingQuestionType.MATCHING_FEATURES,
                    ReadingQuestionType.MATCHING_SENTENCE_ENDINGS,
                }:
                    self.assertEqual(snapshot["input_kind"], "select")
                else:
                    self.assertEqual(snapshot["input_kind"], "text")

                submitted = list(snapshot["correct_answers"])
                self.assertEqual(validate_student_answer(snapshot, submitted), submitted)
                self.assertTrue(answer_is_correct(snapshot, submitted))
                self.assertFalse(answer_is_correct(snapshot, ["wrong answer"]))
                question.delete()

    def test_multiple_choice_requires_exact_set_when_multiple_answers_are_enabled(self):
        question = self.create_question(
            self.test,
            self.passage,
            1,
            ReadingQuestionType.MULTIPLE_CHOICE,
            allow_multiple_answers=True,
        )
        snapshot = build_question_snapshot(
            self.test,
            scope=ReadingAttempt.Scope.FULL,
        )["questions"][0]

        self.assertTrue(answer_is_correct(snapshot, ["A", "B"]))
        self.assertFalse(answer_is_correct(snapshot, ["A"]))
        self.assertFalse(answer_is_correct(snapshot, ["A", "B", "A"]))
        self.assertIsNone(validate_student_answer(snapshot, ["C"]))
        question.delete()

    def test_completion_enforces_word_limit_and_accepts_case_and_punctuation_variants(self):
        question = self.create_question(
            self.test,
            self.passage,
            1,
            ReadingQuestionType.SENTENCE_COMPLETION,
            correct_answers=["accepted answer"],
        )
        snapshot = build_question_snapshot(
            self.test,
            scope=ReadingAttempt.Scope.FULL,
        )["questions"][0]

        self.assertTrue(answer_is_correct(snapshot, ["ACCEPTED answer."]))
        self.assertIsNone(
            validate_student_answer(snapshot, ["one two three four"])
        )

    def test_published_full_test_requires_three_sections_and_forty_numbered_questions(self):
        test, _ = self.create_test(test_format=ReadingTest.Format.FULL)

        with self.assertRaises(ValidationError) as error:
            test.full_clean()

        self.assertIn("is_published", error.exception.message_dict)

    def test_published_full_test_sections_must_be_numbered_one_to_three(self):
        test, _ = self.create_test(test_format=ReadingTest.Format.FULL)
        ReadingPassage.objects.filter(test=test).delete()
        passages = []
        for section_number in (1, 2, 4):
            passages.append(ReadingPassage.objects.create(
                test=test,
                section_number=section_number,
                title=f"Section {section_number}",
                body="A full-test section.",
            ))
        ReadingQuestion.objects.bulk_create(
            [
                ReadingQuestion(
                    test=test,
                    passage=passages[0],
                    question_number=number,
                    question_type=ReadingQuestionType.SHORT_ANSWER,
                    question_text=f"Question {number}",
                    correct_answers=[f"answer {number}"],
                )
                for number in range(1, 41)
            ]
        )

        with self.assertRaises(ValidationError) as error:
            test.full_clean()

        self.assertEqual(
            error.exception.message_dict["is_published"],
            ["Full test passages or sections must be numbered 1, 2, and 3."],
        )


class ReadingWorkflowTests(ReadingTestDataMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="reading-student",
            email="reading@example.com",
            password="ReadingPassword!314",
        )
        cls.other_user = User.objects.create_user(
            username="other-reading-student",
            password="OtherReadingPassword!314",
        )

    def setUp(self):
        self.client.force_login(self.user)
        self.test, self.passage = self.create_test()
        self.questions = [
            self.create_question(
                self.test,
                self.passage,
                1,
                ReadingQuestionType.SENTENCE_COMPLETION,
                correct_answers=["ultra secret answer"],
                secret=True,
            ),
            self.create_question(
                self.test,
                self.passage,
                2,
                ReadingQuestionType.TRUE_FALSE_NOT_GIVEN,
            ),
            self.create_question(
                self.test,
                self.passage,
                3,
                ReadingQuestionType.MATCHING_HEADINGS,
            ),
        ]
        self.snapshot = build_question_snapshot(
            self.test,
            scope=ReadingAttempt.Scope.FULL,
        )

    def create_attempt(self, user=None, snapshot=None, **kwargs):
        return ReadingAttempt.objects.create(
            user=user or self.user,
            test=self.test,
            scope=ReadingAttempt.Scope.FULL,
            duration_minutes=60,
            question_snapshot=snapshot or self.snapshot,
            **kwargs,
        )

    def test_reading_dashboard_requires_login_and_lists_published_tests(self):
        self.client.logout()
        response = self.client.get(reverse("reading:index"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('reading:index')}",
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("reading:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.test.title)
        self.assertContains(response, ".reading-page")
        self.assertContains(response, "Practice by question type")
        self.assertContains(response, "Practice by passage")

    def test_original_starter_tests_cover_all_question_types_and_passages(self):
        starter_tests = ReadingTest.objects.filter(
            slug__in=(
                "academic-reading-starter-cooler-streets",
                "general-training-reading-starter-local-services",
            )
        )
        self.assertEqual(starter_tests.count(), 2)

        supported_types = {value for value, _ in ReadingQuestionType.choices}
        for starter_test in starter_tests:
            with self.subTest(test=starter_test.slug):
                self.assertEqual(starter_test.test_format, ReadingTest.Format.PRACTICE)
                self.assertEqual(starter_test.passages.count(), 3)
                self.assertEqual(starter_test.questions.count(), 14)
                self.assertEqual(
                    set(starter_test.questions.values_list("question_type", flat=True)),
                    supported_types,
                )
                starter_test.full_clean()

    def test_familiar_topic_practice_sets_have_valid_passages_and_questions(self):
        practice_sets = ReadingTest.objects.filter(slug__startswith="familiar-")
        self.assertEqual(practice_sets.count(), 12)

        for practice in practice_sets:
            with self.subTest(test=practice.slug):
                self.assertTrue(practice.is_published)
                self.assertEqual(practice.test_format, ReadingTest.Format.PRACTICE)
                self.assertEqual(practice.passages.count(), 1)
                self.assertEqual(practice.questions.count(), 10)
                practice.full_clean()

    def test_thirsty_crow_passage_can_start_as_passage_practice(self):
        practice = ReadingTest.objects.get(slug="familiar-thirsty-crow")
        passage = practice.passages.get()

        response = self.client.post(
            reverse("reading:start_attempt", args=(practice.slug,)),
            {
                "scope": ReadingAttempt.Scope.PASSAGE,
                "passage_id": passage.pk,
            },
        )

        attempt = ReadingAttempt.objects.get(user=self.user, test=practice)
        self.assertRedirects(response, reverse("reading:attempt", args=(attempt.pk,)))
        self.assertEqual(attempt.total_questions, 10)

    def test_familiar_passage_question_type_practice_has_multiple_questions(self):
        practice = ReadingTest.objects.get(slug="familiar-thirsty-crow")

        response = self.client.post(
            reverse("reading:start_attempt", args=(practice.slug,)),
            {
                "scope": ReadingAttempt.Scope.QUESTION_TYPE,
                "question_type": ReadingQuestionType.MULTIPLE_CHOICE,
            },
        )

        attempt = ReadingAttempt.objects.get(user=self.user, test=practice)
        self.assertRedirects(response, reverse("reading:attempt", args=(attempt.pk,)))
        self.assertEqual(attempt.total_questions, 2)

    def test_attempt_hides_correct_answers_and_explanations_before_submission(self):
        attempt = self.create_attempt()

        response = self.client.get(reverse("reading:attempt", args=(attempt.pk,)))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A short passage")
        self.assertNotContains(response, "SECRET_EXPLANATION_FOR_TESTING")
        self.assertNotContains(response, "ultra secret answer")
        self.assertNotIn("correct_answers", response.context["questions"][0])

    def test_autosave_submission_scoring_review_and_duplicate_submission(self):
        attempt = self.create_attempt()
        response = self.client.post(
            reverse("reading:save_answer", args=(attempt.pk,)),
            {"question_id": self.questions[0].pk, "answer": "ultra secret answer"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "saved"})

        invalid = self.client.post(
            reverse("reading:save_answer", args=(attempt.pk,)),
            {"question_id": self.questions[1].pk, "answer": "Maybe"},
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(invalid.json()["status"], "invalid_answer")

        response = self.client.post(
            reverse("reading:submit", args=(attempt.pk,)),
            {
                f"q-{self.questions[0].pk}": "ultra secret answer",
                f"q-{self.questions[1].pk}": "False",
                f"q-{self.questions[2].pk}": "A",
            },
        )
        self.assertRedirects(response, reverse("reading:result", args=(attempt.pk,)))
        attempt.refresh_from_db()
        self.assertEqual(attempt.correct_count, 1)
        self.assertEqual(attempt.incorrect_count, 2)
        self.assertEqual(attempt.unanswered_count, 0)
        self.assertIsNone(attempt.estimated_band)
        self.assertIsNotNone(attempt.submitted_at)
        self.assertEqual(ReadingStudentAnswer.objects.filter(attempt=attempt).count(), 3)

        result_response = self.client.get(reverse("reading:result", args=(attempt.pk,)))
        self.assertContains(result_response, "Detailed answer review")
        self.assertContains(result_response, "SECRET_EXPLANATION_FOR_TESTING")
        self.assertContains(result_response, "Correct")

        self.client.post(
            reverse("reading:submit", args=(attempt.pk,)),
            {f"q-{self.questions[0].pk}": "wrong late answer"},
        )
        attempt.refresh_from_db()
        self.assertEqual(attempt.correct_count, 1)
        self.assertEqual(
            list(
                ReadingStudentAnswer.objects.filter(attempt=attempt)
                .order_by("question__question_number")
                .values_list("answer", flat=True)
            )[0],
            ["ultra secret answer"],
        )

    def test_matching_practice_start_filters_to_requested_question_type(self):
        response = self.client.post(
            reverse("reading:start_attempt", args=(self.test.slug,)),
            {
                "scope": ReadingAttempt.Scope.QUESTION_TYPE,
                "question_type": ReadingQuestionType.MATCHING_HEADINGS,
            },
        )
        attempt = ReadingAttempt.objects.get(user=self.user)
        self.assertRedirects(response, reverse("reading:attempt", args=(attempt.pk,)))
        self.assertEqual(attempt.total_questions, 1)
        self.assertEqual(
            attempt.question_snapshot["questions"][0]["question_type"],
            ReadingQuestionType.MATCHING_HEADINGS,
        )

    def test_single_question_session_explains_why_next_is_unavailable(self):
        snapshot = build_question_snapshot(
            self.test,
            scope=ReadingAttempt.Scope.PASSAGE,
            passage=self.passage,
            question_type=ReadingQuestionType.TRUE_FALSE_NOT_GIVEN,
        )
        attempt = ReadingAttempt.objects.create(
            user=self.user,
            test=self.test,
            scope=ReadingAttempt.Scope.PASSAGE,
            duration_minutes=15,
            question_snapshot=snapshot,
        )

        response = self.client.get(reverse("reading:attempt", args=(attempt.pk,)))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only one question is available in this session.")
        self.assertContains(response, "Choose another practice option")
        self.assertContains(response, 'data-question-next disabled')

    def test_full_test_start_requires_admin_created_full_test_and_has_sixty_minutes(self):
        test = ReadingTest.objects.create(
            test_type=ReadingTest.TestType.GENERAL_TRAINING,
            test_format=ReadingTest.Format.FULL,
            title="General Training mock",
            slug="general-training-mock-full",
            is_published=True,
        )
        for section_number in range(1, 4):
            passage = ReadingPassage.objects.create(
                test=test,
                section_number=section_number,
                title=f"Section {section_number}",
                body=f"General Training reading section {section_number}.",
            )
            ReadingQuestion.objects.bulk_create(
                [
                    ReadingQuestion(
                        test=test,
                        passage=passage,
                        question_number=question_number,
                        question_type=ReadingQuestionType.SHORT_ANSWER,
                        question_text=f"Question {question_number}",
                        correct_answers=[f"answer {question_number}"],
                    )
                    for question_number in range(
                        (section_number - 1) * 13 + 1,
                        section_number * 13 + 1,
                    )
                ]
            )
        ReadingQuestion.objects.create(
            test=test,
            passage=test.passages.get(section_number=3),
            question_number=40,
            question_type=ReadingQuestionType.SHORT_ANSWER,
            question_text="Question 40",
            correct_answers=["answer 40"],
        )

        response = self.client.post(
            reverse("reading:start_attempt", args=(test.slug,)),
            {"scope": ReadingAttempt.Scope.FULL},
        )
        attempt = ReadingAttempt.objects.get(user=self.user, test=test)
        self.assertRedirects(response, reverse("reading:attempt", args=(attempt.pk,)))
        self.assertEqual(attempt.total_questions, 40)
        self.assertEqual(attempt.duration_minutes, 60)
        self.assertEqual(len(attempt.question_snapshot["passages"]), 3)
        self.assertTrue(all(item["number"] == index for index, item in enumerate(
            attempt.question_snapshot["questions"], 1
        )))
        self.assertEqual(
            test.section_label,
            "Section",
        )
        response = self.client.post(
            reverse("reading:submit", args=(attempt.pk,)),
            {
                f"q-{question['id']}": question["correct_answers"][0]
                for question in attempt.question_snapshot["questions"]
            },
        )
        self.assertRedirects(response, reverse("reading:result", args=(attempt.pk,)))
        attempt.refresh_from_db()
        self.assertEqual(attempt.correct_count, 40)
        self.assertEqual(attempt.estimated_band, 9.0)

    def test_attempt_result_is_private_to_its_owner(self):
        attempt = self.create_attempt(user=self.other_user)

        response = self.client.get(reverse("reading:attempt", args=(attempt.pk,)))

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            self.client.get(reverse("reading:result", args=(attempt.pk,))).status_code,
            404,
        )

    def test_expired_attempt_is_submitted_by_the_server(self):
        attempt = self.create_attempt(
            started_at=timezone.now() - timedelta(minutes=61),
        )
        ReadingStudentAnswer.objects.create(
            attempt=attempt,
            question=self.questions[0],
            answer=["ultra secret answer"],
        )

        response = self.client.get(reverse("reading:attempt", args=(attempt.pk,)))

        self.assertRedirects(response, reverse("reading:result", args=(attempt.pk,)))
        attempt.refresh_from_db()
        self.assertTrue(attempt.auto_submitted)
        self.assertEqual(attempt.correct_count, 1)
        self.assertEqual(attempt.unanswered_count, 2)

    def test_band_conversion_ranges_are_separate_and_editable_by_test_type(self):
        academic = ReadingBandConversion.objects.get(
            test_type=ReadingTest.TestType.ACADEMIC,
            raw_score_min__lte=30,
            raw_score_max__gte=30,
        )
        general = ReadingBandConversion.objects.get(
            test_type=ReadingTest.TestType.GENERAL_TRAINING,
            raw_score_min__lte=30,
            raw_score_max__gte=30,
        )
        self.assertNotEqual(academic.band_score, general.band_score)

        overlap = ReadingBandConversion(
            test_type=ReadingTest.TestType.ACADEMIC,
            raw_score_min=30,
            raw_score_max=31,
            band_score=7,
        )
        with self.assertRaises(ValidationError):
            overlap.full_clean()


class ReadingAITests(ReadingTestDataMixin, TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="reading-ai-student",
            password="ReadingAIPassword!314",
        )
        self.other_user = User.objects.create_user(
            username="other-reading-ai-student",
            password="OtherReadingAIPassword!314",
        )
        self.client.force_login(self.user)
        self.test, self.passage = self.create_test()
        self.question = self.create_question(
            self.test,
            self.passage,
            1,
            ReadingQuestionType.SHORT_ANSWER,
        )
        self.snapshot = build_question_snapshot(
            self.test,
            scope=ReadingAttempt.Scope.PASSAGE,
            passage=self.passage,
        )
        self.attempt = ReadingAttempt.objects.create(
            user=self.user,
            test=self.test,
            scope=ReadingAttempt.Scope.PASSAGE,
            duration_minutes=15,
            question_snapshot=self.snapshot,
        )

    @override_settings(
        READING_AI_ENABLED=True,
        GEMINI_API_KEY="test-gemini-key",
        OPENROUTER_API_KEY="",
        GROQ_API_KEY="",
    )
    @patch(
        "reading.ai_services.generate_provider_text",
        return_value=json.dumps({"answer": "The passage is about clean water."}),
    )
    def test_reading_tutor_requests_and_accepts_answer_json(self, generate):
        from .ai_services import reading_tutor

        result = reading_tutor(
            self.user,
            self.attempt,
            "What is this passage mainly about?",
            passage_id=self.passage.pk,
        )

        self.assertEqual(
            result,
            (
                {
                    "question": "What is this passage mainly about?",
                    "answer": "The passage is about clean water.",
                },
                "gemini",
                False,
            ),
        )
        self.assertTrue(generate.call_args.kwargs["json_mode"])
        self.assertIn('"answer"', generate.call_args.args[1])

    @override_settings(
        READING_AI_ENABLED=True,
        GEMINI_API_KEY="test-gemini-key",
        OPENROUTER_API_KEY="",
        GROQ_API_KEY="",
    )
    @patch(
        "reading.ai_services.generate_provider_text",
        return_value=json.dumps(
            {
                "simple_english": "The passage discusses water.",
                "bengali": "অনুচ্ছেদটি পানি নিয়ে আলোচনা করে।",
                "main_idea": "Water is important.",
                "difficult_vocabulary": [],
                "important_phrases": [],
                "examples": [],
            }
        ),
    )
    def test_passage_explanation_is_validated_and_cached_per_user(self, generate):
        from .ai_services import explain_passage

        page = self.client.get(reverse("reading:attempt", args=(self.attempt.pk,)))
        self.assertTrue(page.context["reading_ai_allowed"])
        self.assertContains(page, "AI passage and vocabulary help")

        selected_text = "A short passage about rivers"
        first = explain_passage(
            self.user,
            self.attempt,
            self.passage.pk,
            selected_text,
        )
        second = explain_passage(
            self.user,
            self.attempt,
            self.passage.pk,
            selected_text,
        )

        self.assertEqual(first[0]["main_idea"], "Water is important.")
        self.assertEqual(first[1:], ("gemini", False))
        self.assertEqual(second[1:], ("gemini", True))
        generate.assert_called_once()
        self.assertEqual(
            ReadingAIInteraction.objects.filter(
                user=self.user,
                feature=ReadingAIFeature.PASSAGE_EXPLANATION,
            ).count(),
            1,
        )

    @override_settings(
        READING_AI_ENABLED=True,
        GEMINI_API_KEY="test-gemini-key",
        OPENROUTER_API_KEY="",
        GROQ_API_KEY="",
    )
    def test_active_full_test_blocks_ai_and_attempts_are_owner_scoped(self):
        full_attempt = ReadingAttempt.objects.create(
            user=self.user,
            test=self.test,
            scope=ReadingAttempt.Scope.FULL,
            duration_minutes=60,
            question_snapshot=self.snapshot,
        )
        page = self.client.get(reverse("reading:attempt", args=(full_attempt.pk,)))
        self.assertFalse(page.context["reading_ai_allowed"])
        self.assertNotContains(page, "AI passage and vocabulary help")

        response = self.client.post(
            reverse("reading:ai_tutor", args=(full_attempt.pk,)),
            data=json.dumps({"question": "What does this passage mean?"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)

        other_attempt = ReadingAttempt.objects.create(
            user=self.other_user,
            test=self.test,
            scope=ReadingAttempt.Scope.PASSAGE,
            duration_minutes=15,
            question_snapshot=self.snapshot,
        )
        response = self.client.post(
            reverse("reading:ai_tutor", args=(other_attempt.pk,)),
            data=json.dumps({"question": "Explain the passage."}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)

    @override_settings(
        READING_AI_ENABLED=True,
        GEMINI_API_KEY="test-gemini-key",
        OPENROUTER_API_KEY="",
        GROQ_API_KEY="",
    )
    @patch(
        "reading.ai_services.generate_provider_text",
        return_value=json.dumps(
            {
                "simple_english": "The passage discusses water.",
                "bengali": "অনুচ্ছেদটি পানি নিয়ে আলোচনা করে।",
                "main_idea": "Water is important.",
                "difficult_vocabulary": [],
                "important_phrases": [],
                "examples": [],
            }
        ),
    )
    def test_passage_explainer_rejects_text_not_from_the_attempt(self, generate):
        from .ai_services import ReadingAIError, explain_passage

        with self.assertRaises(ReadingAIError):
            explain_passage(
                self.user,
                self.attempt,
                self.passage.pk,
                "This sentence is not in the passage.",
            )
        generate.assert_not_called()

    @override_settings(
        READING_AI_ENABLED=True,
        GEMINI_API_KEY="test-gemini-key",
        OPENROUTER_API_KEY="",
        GROQ_API_KEY="",
    )
    @patch("reading.ai_services.generate_provider_text")
    def test_admin_question_generation_allows_large_validated_drafts(self, generate):
        from .ai_services import generate_question_drafts

        draft = {
            "question_type": ReadingQuestionType.SHORT_ANSWER,
            "question_text": "Which resource does the passage mention?",
            "correct_answers": ["rivers"],
            "explanation": "The passage says rivers provide water.",
            "options": [],
            "word_limit": 3,
            "allow_multiple_answers": False,
        }
        generate.return_value = json.dumps({"questions": [draft] * 10})

        questions, provider, cached = generate_question_drafts(
            self.user,
            self.passage,
            [ReadingQuestionType.SHORT_ANSWER],
            10,
        )

        self.assertEqual(len(questions["questions"]), 10)
        self.assertEqual((provider, cached), ("gemini", False))
        self.assertEqual(generate.call_args.kwargs["max_output_tokens"], 6000)


class ReadingVocabularyExamTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="vocabulary-exam-student",
            password="VocabularyExamPassword!314",
        )
        self.other_user = User.objects.create_user(
            username="other-vocabulary-student",
            password="OtherVocabularyPassword!314",
        )
        self.client.force_login(self.user)
        self.entries = [
            self.create_entry(word, f"{word} meaning in Bengali")
            for word in ("alpha", "brisk", "calm", "distant")
        ]

    def create_entry(self, word, meaning_bn, user=None):
        return SavedVocabulary.objects.create(
            user=user or self.user,
            word=word,
            normalized_word=word.casefold(),
            meaning_bn=meaning_bn,
            definition=f"A clear definition of {word}.",
            part_of_speech="adjective",
            example_sentence=f"This is an example of {word}.",
        )

    def test_exam_contains_every_saved_word_and_scores_submitted_answers(self):
        response = self.client.get(reverse("reading:vocabulary_quiz"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["question_count"], len(self.entries))
        quiz_data = self.client.session["reading_vocabulary_quiz"]
        self.assertEqual(
            {item["correct_id"] for item in quiz_data},
            {entry.pk for entry in self.entries},
        )

        response = self.client.post(
            reverse("reading:vocabulary_quiz"),
            {
                f"question-{index}": str(item["correct_id"])
                for index, item in enumerate(quiz_data)
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["submitted"])
        self.assertEqual(response.context["score"], 4)
        self.assertEqual(response.context["total"], 4)
        self.assertEqual(response.context["accuracy_percent"], 100)

    def test_exam_accepts_typed_answer_when_fewer_than_four_words_are_saved(self):
        SavedVocabulary.objects.filter(
            user=self.user,
        ).exclude(pk=self.entries[0].pk).delete()

        response = self.client.get(reverse("reading:vocabulary_quiz"))
        quiz_data = self.client.session["reading_vocabulary_quiz"]
        self.assertEqual(len(quiz_data), 1)
        self.assertEqual(quiz_data[0]["input_kind"], "text")

        response = self.client.post(
            reverse("reading:vocabulary_quiz"),
            {"question-0": "ALPHA!"},
        )

        self.assertEqual(response.context["score"], 1)
        self.assertEqual(response.context["unanswered_count"], 0)

    def test_exam_counts_skipped_answers_and_uses_only_the_current_users_words(self):
        foreign_entry = self.create_entry(
            "foreign",
            "অন্য ব্যবহারকারীর শব্দ",
            user=self.other_user,
        )
        response = self.client.get(reverse("reading:vocabulary_quiz"))
        quiz_data = self.client.session["reading_vocabulary_quiz"]
        answers = {
            f"question-{index}": str(item["correct_id"])
            for index, item in enumerate(quiz_data[:-1])
        }
        answers["question-0"] = str(foreign_entry.pk)

        response = self.client.post(reverse("reading:vocabulary_quiz"), answers)

        self.assertEqual(response.context["unanswered_count"], 1)
        self.assertEqual(response.context["score"], 2)
        self.assertEqual(response.context["incorrect_count"], 1)
