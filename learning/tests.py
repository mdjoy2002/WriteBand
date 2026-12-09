from datetime import timedelta
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from evaluation.models import WritingEvaluation
from practice.models import WritingPrompt, WritingResponse

from .models import (
    BengaliDictionaryEntry,
    DailyChallengeCompletion,
    DailyStudyGoal,
    FavoriteQuestion,
    GrammarAttempt,
    GrammarQuestion,
    GrammarTopic,
    StudyActivity,
    UserAchievement,
    VocabularyEntry,
)
from .services import get_daily_prompt, get_streak_summary


class LearningFeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="learning-writer",
            password="LearningPassword!314",
        )
        cls.other_user = User.objects.create_user(
            username="other-learning-writer",
            password="OtherLearningPassword!314",
        )
        cls.prompt = WritingPrompt.objects.get(slug="city-commuting-line-graph")
        cls.grammar_question = GrammarQuestion.objects.filter(is_active=True).first()

    def setUp(self):
        self.client.force_login(self.user)

    def test_study_hub_sets_and_updates_daily_activity_goal(self):
        response = self.client.get(reverse("learning:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TODAY'S WRITING CHALLENGE")
        self.assertContains(response, "Badges earned")
        self.assertEqual(DailyStudyGoal.objects.get(user=self.user).target_activities, 1)

        response = self.client.post(
            reverse("learning:index"),
            {"target_activities": "3"},
        )

        self.assertRedirects(response, reverse("learning:index"))
        self.assertEqual(DailyStudyGoal.objects.get(user=self.user).target_activities, 3)

    def test_favorite_questions_are_private_and_can_be_toggled(self):
        toggle_url = reverse(
            "learning:toggle_favorite",
            args=(self.prompt.slug,),
        )
        response = self.client.post(toggle_url)

        self.assertRedirects(
            response,
            reverse("practice:prompt_detail", args=(self.prompt.slug,)),
        )
        self.assertTrue(
            FavoriteQuestion.objects.filter(user=self.user, prompt=self.prompt).exists()
        )

        other_prompt = WritingPrompt.objects.exclude(pk=self.prompt.pk).first()
        FavoriteQuestion.objects.create(user=self.other_user, prompt=other_prompt)
        response = self.client.get(reverse("learning:favorites"))
        self.assertContains(response, self.prompt.title)
        self.assertNotContains(response, other_prompt.title)

        self.client.post(toggle_url)
        self.assertFalse(
            FavoriteQuestion.objects.filter(user=self.user, prompt=self.prompt).exists()
        )

    def test_vocabulary_can_be_saved_from_a_model_answer_and_marked_learned(self):
        query = urlencode(
            {
                "word": "substantially",
                "meaning": "by a large amount",
                "example": "The figure increased substantially.",
                "source": self.prompt.slug,
            }
        )
        response = self.client.get(f"{reverse('learning:vocabulary')}?{query}")
        self.assertContains(response, 'value="substantially"')
        self.assertContains(response, self.prompt.title)

        response = self.client.post(
            reverse("learning:vocabulary"),
            {
                "word": "substantially",
                "meaning": "by a large amount",
                "example": "The figure increased substantially.",
                "source_prompt": self.prompt.slug,
            },
        )
        self.assertRedirects(response, reverse("learning:vocabulary"))
        entry = VocabularyEntry.objects.get(user=self.user)
        self.assertEqual(entry.source_prompt, self.prompt)
        self.assertEqual(
            StudyActivity.objects.filter(user=self.user, activity_type="vocabulary").count(),
            1,
        )

        self.client.post(
            reverse("learning:toggle_vocabulary_learned", args=(entry.pk,))
        )
        entry.refresh_from_db()
        self.assertTrue(entry.is_learned)

    def test_vocabulary_rejects_case_insensitive_duplicates(self):
        VocabularyEntry.objects.create(
            user=self.user,
            word="coherent",
            meaning="clear and logically connected",
        )

        response = self.client.post(
            reverse("learning:vocabulary"),
            {"word": "Coherent", "meaning": "another definition", "example": ""},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already in your vocabulary list")
        self.assertEqual(VocabularyEntry.objects.filter(user=self.user).count(), 1)

    def test_dictionary_searches_english_and_bengali_and_requires_login(self):
        entry = BengaliDictionaryEntry.objects.create(
            english_word="coherent",
            bengali_meaning="সুসংগত ও স্পষ্ট",
        )
        dictionary_url = reverse("learning:dictionary")

        response = self.client.get(dictionary_url, {"q": "coher"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, entry.english_word)
        self.assertContains(response, entry.bengali_meaning)
        self.assertContains(response, "Save word")

        response = self.client.get(dictionary_url, {"q": "সুসংগত"})
        self.assertContains(response, entry.english_word)

        self.client.logout()
        response = self.client.get(dictionary_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={dictionary_url}",
        )

    def test_dictionary_search_shows_shobdo_definitions_examples_and_origin(self):
        BengaliDictionaryEntry.objects.create(
            source=BengaliDictionaryEntry.Source.SHOBDO,
            english_word="test",
            bengali_meaning="পরীক্ষা",
            pronunciation="porikkha",
            part_of_speech="noun",
            definitions="যাচাই বা মূল্যায়ন",
            examples=["আজ পরীক্ষা আছে।"],
            etymology_source="সংস্কৃত",
            etymology_derivation="পরি + ঈক্ষা",
        )

        response = self.client.get(
            reverse("learning:dictionary"),
            {"q": "মূল্যায়ন"},
        )

        self.assertContains(response, "ProjectShobdo")
        self.assertContains(response, "পরীক্ষা")
        self.assertContains(response, "আজ পরীক্ষা আছে।")
        self.assertContains(response, "সংস্কৃত")

    def test_dictionary_import_command_skips_empty_translations_and_is_repeatable(self):
        with TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "dictionary.csv"
            source.write_text(
                "bright,উজ্জ্বল,,\n"
                "blank,,,\n"
                "bright,প্রাণবন্ত,,\n",
                encoding="utf-8",
            )

            first_output = StringIO()
            call_command(
                "import_bengali_dictionary",
                file=source,
                stdout=first_output,
            )
            second_output = StringIO()
            call_command(
                "import_bengali_dictionary",
                file=source,
                stdout=second_output,
            )

        self.assertEqual(BengaliDictionaryEntry.objects.count(), 2)
        self.assertIn("skipped 1", first_output.getvalue())
        self.assertIn("dictionary now contains 2 entries", second_output.getvalue())

    def test_shobdo_import_preserves_bengali_dictionary_metadata(self):
        records = [
            {
                "word": "পরীক্ষা",
                "pronunciation": "porikkha",
                "part_of_speech": "বিশেষ্য",
                "meanings": ["যাচাই বা মূল্যায়ন"],
                "english_translation": "test",
                "examples": ["আজ পরীক্ষা আছে।"],
                "etymology": {
                    "source_language": "সংস্কৃত",
                    "derivation": "পরি + ঈক্ষা",
                },
            },
            {
                "word": "অভিধান",
                "pronunciation": "obhidhan",
                "part_of_speech": "বিশেষ্য",
                "meanings": ["শব্দের অর্থের সংগ্রহ"],
                "english_translation": "",
                "examples": [],
                "etymology": None,
            },
            {},
        ]
        with TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "shobdo.json"
            source.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
            output = StringIO()
            call_command(
                "import_shobdo_dictionary",
                file=source,
                stdout=output,
            )

        self.assertEqual(
            BengaliDictionaryEntry.objects.filter(
                source=BengaliDictionaryEntry.Source.SHOBDO
            ).count(),
            2,
        )
        entry = BengaliDictionaryEntry.objects.get(
            source=BengaliDictionaryEntry.Source.SHOBDO,
            bengali_meaning="পরীক্ষা",
        )
        self.assertEqual(entry.english_word, "test")
        self.assertEqual(entry.definitions, "যাচাই বা মূল্যায়ন")
        self.assertEqual(entry.examples, ["আজ পরীক্ষা আছে।"])
        self.assertEqual(entry.etymology_source, "সংস্কৃত")
        self.assertIn("skipped 1", output.getvalue())

    def test_dictionary_practice_offers_both_translation_directions(self):
        response = self.client.get(reverse("learning:vocabulary_practice"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "English to Bangla")
        self.assertContains(response, "Bangla to English")

    def test_dictionary_practice_checks_both_directions_and_records_activity(self):
        entry = BengaliDictionaryEntry.objects.create(
            english_word="coherent",
            bengali_meaning="সুসংগত ও স্পষ্ট",
        )
        practice_url = reverse("learning:vocabulary_practice")
        answers = (
            ("english_to_bengali", entry.bengali_meaning, entry.english_word),
            ("bengali_to_english", "COHERENT", entry.bengali_meaning),
        )

        for direction, answer, prompt in answers:
            with self.subTest(direction=direction):
                response = self.client.get(
                    practice_url,
                    {"direction": direction, "entry": entry.pk},
                )
                self.assertContains(response, prompt)
                self.assertContains(response, 'name="answer"')

                response = self.client.post(
                    practice_url,
                    {
                        "direction": direction,
                        "entry": entry.pk,
                        "answer": answer,
                    },
                )
                self.assertEqual(response.status_code, 302)
                self.assertIn(f"direction={direction}", response.url)
                feedback = self.client.get(response.url)
                self.assertContains(feedback, "Correct!")

        self.assertEqual(
            StudyActivity.objects.filter(
                user=self.user,
                activity_type="vocabulary",
            ).count(),
            2,
        )

    def test_dictionary_practice_shows_expected_answer_when_incorrect(self):
        entry = BengaliDictionaryEntry.objects.create(
            english_word="coherent",
            bengali_meaning="সুসংগত",
        )

        response = self.client.post(
            reverse("learning:vocabulary_practice"),
            {
                "direction": "english_to_bengali",
                "entry": entry.pk,
                "answer": "ভুল উত্তর",
            },
        )

        feedback = self.client.get(response.url)
        self.assertContains(feedback, "Not quite.")
        self.assertContains(feedback, entry.bengali_meaning)

    def test_dictionary_practice_accepts_alternative_translations_and_small_typos(self):
        english_to_bengali_entry = BengaliDictionaryEntry.objects.create(
            english_word="beautiful",
            bengali_meaning="সুন্দর, মনোরম",
        )
        response = self.client.post(
            reverse("learning:vocabulary_practice"),
            {
                "direction": "english_to_bengali",
                "entry": english_to_bengali_entry.pk,
                "answer": "মনোরম।",
            },
        )
        self.assertContains(self.client.get(response.url), "Correct!")

        bengali_to_english_entry = BengaliDictionaryEntry.objects.create(
            english_word="coherent",
            bengali_meaning="সুসংগত ও স্পষ্ট",
        )
        response = self.client.post(
            reverse("learning:vocabulary_practice"),
            {
                "direction": "bengali_to_english",
                "entry": bengali_to_english_entry.pk,
                "answer": "cohernt",
            },
        )
        self.assertContains(self.client.get(response.url), "Correct!")

    def test_dictionary_practice_accepts_another_entry_with_the_same_translation(self):
        entry = BengaliDictionaryEntry.objects.create(
            english_word="bright",
            bengali_meaning="উজ্জ্বল",
        )
        BengaliDictionaryEntry.objects.create(
            english_word="shining",
            bengali_meaning="উজ্জ্বল",
        )

        response = self.client.post(
            reverse("learning:vocabulary_practice"),
            {
                "direction": "bengali_to_english",
                "entry": entry.pk,
                "answer": "shining",
            },
        )

        self.assertContains(self.client.get(response.url), "Correct!")

    def test_dictionary_practice_does_not_accept_a_nearby_but_different_word(self):
        entry = BengaliDictionaryEntry.objects.create(
            english_word="house",
            bengali_meaning="ঘর",
        )
        BengaliDictionaryEntry.objects.create(
            english_word="horse",
            bengali_meaning="ঘোড়া",
        )

        response = self.client.post(
            reverse("learning:vocabulary_practice"),
            {
                "direction": "bengali_to_english",
                "entry": entry.pk,
                "answer": "horse",
            },
        )

        self.assertContains(self.client.get(response.url), "Not quite.")

    def test_random_vocabulary_practice_only_uses_common_beginner_words(self):
        easy_entry = BengaliDictionaryEntry.objects.create(
            english_word="apple",
            bengali_meaning="আপেল",
        )
        BengaliDictionaryEntry.objects.create(
            english_word="serendipity",
            bengali_meaning="অপ্রত্যাশিত সৌভাগ্য",
        )

        response = self.client.get(
            reverse("learning:vocabulary_practice"),
            {"direction": "english_to_bengali"},
        )

        self.assertContains(response, easy_entry.english_word)
        self.assertNotContains(response, "serendipity")

    def test_dictionary_practice_accepts_long_shobdo_english_translation(self):
        long_translation = "very-long translation " * 14 + "end"
        entry = BengaliDictionaryEntry.objects.create(
            source=BengaliDictionaryEntry.Source.SHOBDO,
            english_word=long_translation,
            bengali_meaning="দীর্ঘ অর্থ",
        )

        response = self.client.post(
            reverse("learning:vocabulary_practice"),
            {
                "direction": "bengali_to_english",
                "entry": entry.pk,
                "answer": long_translation,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(response.url), "Correct!")

    def test_vocabulary_test_uses_selected_count_and_mixed_directions(self):
        easy_words = ("apple", "book", "water", "house")
        BengaliDictionaryEntry.objects.bulk_create(
            [
                BengaliDictionaryEntry(
                    english_word=word,
                    bengali_meaning=f"অর্থ-{index}",
                )
                for index, word in enumerate(easy_words, start=1)
            ]
        )
        BengaliDictionaryEntry.objects.create(
            english_word="serendipity",
            bengali_meaning="অপ্রত্যাশিত সৌভাগ্য",
        )
        test_url = reverse("learning:vocabulary_test")

        response = self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "mixed",
                "question_count": "3",
            },
        )

        self.assertRedirects(response, test_url)
        quiz = self.client.session["vocabulary_test"]
        self.assertEqual(len(quiz["entry_ids"]), 3)
        self.assertEqual(len(set(quiz["entry_ids"])), 3)
        self.assertNotIn(
            BengaliDictionaryEntry.objects.get(english_word="serendipity").pk,
            quiz["entry_ids"],
        )
        self.assertEqual(len(quiz["question_directions"]), 3)
        self.assertEqual(
            set(quiz["question_directions"]),
            {"english_to_bengali", "bengali_to_english"},
        )
        self.assertContains(self.client.get(test_url), "QUESTION 1 OF 3")

    def test_vocabulary_test_scores_answers_and_shows_review_at_the_end(self):
        easy_words = ("apple", "book", "water")
        entries = [
            BengaliDictionaryEntry.objects.create(
                english_word=word,
                bengali_meaning=f"অর্থ-{index}",
            )
            for index, word in enumerate(easy_words, start=1)
        ]
        test_url = reverse("learning:vocabulary_test")
        self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "mixed",
                "question_count": "3",
            },
        )
        quiz = self.client.session["vocabulary_test"]

        for index, (entry_id, direction) in enumerate(
            zip(quiz["entry_ids"], quiz["question_directions"])
        ):
            entry = BengaliDictionaryEntry.objects.get(pk=entry_id)
            correct_answer = (
                entry.bengali_meaning
                if direction == "english_to_bengali"
                else entry.english_word
            )
            response = self.client.post(
                test_url,
                {
                    "action": "answer",
                    "direction": direction,
                    "entry": entry.pk,
                    "answer": correct_answer if index < 2 else "wrong answer",
                },
            )
            self.assertEqual(response.status_code, 302)

        self.assertEqual(len(entries), 3)
        self.assertEqual(
            StudyActivity.objects.filter(
                user=self.user,
                activity_type="vocabulary",
            ).count(),
            1,
        )
        results = self.client.get(test_url)
        self.assertContains(results, "Your score: 2 / 3")
        self.assertContains(results, "TEST COMPLETE")
        self.assertContains(results, "Correct answer:")

    def test_vocabulary_test_accepts_small_typos_but_keeps_wrong_answers_incorrect(self):
        BengaliDictionaryEntry.objects.create(
            english_word="water",
            bengali_meaning="জল",
        )
        BengaliDictionaryEntry.objects.create(
            english_word="apple",
            bengali_meaning="আপেল",
        )
        test_url = reverse("learning:vocabulary_test")
        self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "bengali_to_english",
                "question_count": "2",
            },
        )
        quiz = self.client.session["vocabulary_test"]

        for entry_id in quiz["entry_ids"]:
            entry = BengaliDictionaryEntry.objects.get(pk=entry_id)
            answer = "watre" if entry.english_word == "water" else "xylophone"
            self.client.post(
                test_url,
                {
                    "action": "answer",
                    "direction": "bengali_to_english",
                    "entry": entry.pk,
                    "answer": answer,
                },
            )

        results = self.client.get(test_url)
        self.assertContains(results, "Your score: 1 / 2")
        self.assertContains(results, "Correct answer:")

    def test_vocabulary_test_requires_login_and_rejects_counts_over_limit(self):
        test_url = reverse("learning:vocabulary_test")
        self.client.logout()

        response = self.client.get(test_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={test_url}",
        )

        self.client.force_login(self.user)
        response = self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "mixed",
                "question_count": "101",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ensure this value is less than or equal to 100")

    def test_own_vocabulary_test_uses_only_the_signed_in_users_saved_words(self):
        own_entries = [
            VocabularyEntry.objects.create(
                user=self.user,
                word="serendipity",
                meaning="অপ্রত্যাশিত সৌভাগ্য",
            ),
            VocabularyEntry.objects.create(
                user=self.user,
                word="resilient",
                meaning="দৃঢ়",
            ),
        ]
        other_entry = VocabularyEntry.objects.create(
            user=self.other_user,
            word="meticulous",
            meaning="খুঁতখুঁতে",
        )
        BengaliDictionaryEntry.objects.create(
            english_word="shared",
            bengali_meaning="সাধারণ",
        )
        test_url = reverse("learning:own_vocabulary_test")

        response = self.client.get(test_url)
        self.assertContains(response, "Own Vocabulary Test")
        self.assertContains(response, "2 saved words available.")

        response = self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "mixed",
                "question_count": "2",
            },
        )

        self.assertRedirects(response, test_url)
        quiz = self.client.session["own_vocabulary_test"]
        self.assertCountEqual(
            quiz["entry_ids"],
            [entry.pk for entry in own_entries],
        )
        self.assertNotIn(other_entry.pk, quiz["entry_ids"])
        self.assertEqual(BengaliDictionaryEntry.objects.count(), 1)

    def test_own_vocabulary_test_scores_answers_and_shows_review(self):
        entries = [
            VocabularyEntry.objects.create(
                user=self.user,
                word="delightful",
                meaning="আনন্দদায়ক; চমৎকার",
            ),
            VocabularyEntry.objects.create(
                user=self.user,
                word="abundant",
                meaning="প্রচুর",
            ),
        ]
        test_url = reverse("learning:own_vocabulary_test")

        self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "english_to_bengali",
                "question_count": "2",
            },
        )
        quiz = self.client.session["own_vocabulary_test"]

        for index, entry_id in enumerate(quiz["entry_ids"]):
            entry = VocabularyEntry.objects.get(pk=entry_id, user=self.user)
            response = self.client.post(
                test_url,
                {
                    "action": "answer",
                    "question_index": index,
                    "direction": "english_to_bengali",
                    "entry": entry.pk,
                    "answer": (
                        "চমৎকার!"
                        if entry.word == "delightful"
                        else "wrong answer"
                    ),
                },
            )
            self.assertEqual(response.status_code, 302)

        self.assertEqual(len(entries), 2)
        self.assertEqual(
            StudyActivity.objects.filter(
                user=self.user,
                activity_type="vocabulary",
            ).count(),
            1,
        )
        results = self.client.get(test_url)
        self.assertContains(results, "Your score: 1 / 2")
        self.assertContains(results, "TEST COMPLETE")
        self.assertContains(results, "delightful")
        self.assertContains(results, "Correct answer:")

    def test_own_vocabulary_test_rejects_foreign_or_stale_answers(self):
        own_entry = VocabularyEntry.objects.create(
            user=self.user,
            word="tranquil",
            meaning="শান্ত",
        )
        other_entry = VocabularyEntry.objects.create(
            user=self.other_user,
            word="meticulous",
            meaning="খুঁতখুঁতে",
        )
        test_url = reverse("learning:own_vocabulary_test")

        self.client.logout()
        response = self.client.get(test_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={test_url}",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "english_to_bengali",
                "question_count": "2",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose no more than 1 saved word.")

        self.client.post(
            test_url,
            {
                "action": "start",
                "direction": "english_to_bengali",
                "question_count": "1",
            },
        )
        quiz = self.client.session["own_vocabulary_test"]
        answer_data = {
            "action": "answer",
            "question_index": 1,
            "direction": "english_to_bengali",
            "entry": own_entry.pk,
            "answer": own_entry.meaning,
        }
        response = self.client.post(test_url, answer_data)
        self.assertContains(response, "This question changed.")
        self.assertEqual(self.client.session["own_vocabulary_test"]["answers"], [])

        answer_data["question_index"] = 0
        answer_data["entry"] = other_entry.pk
        response = self.client.post(test_url, answer_data)
        self.assertContains(response, "This question changed.")
        self.assertEqual(self.client.session["own_vocabulary_test"]["answers"], [])

    def test_grammar_answer_is_saved_and_feedback_is_shown(self):
        response = self.client.get(
            f"{reverse('learning:grammar')}?question={self.grammar_question.pk}"
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.grammar_question.question_text)

        response = self.client.post(
            reverse("learning:grammar"),
            {
                "question_id": self.grammar_question.pk,
                "answer": self.grammar_question.correct_answer,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            f"{reverse('learning:grammar')}?question={self.grammar_question.pk}",
        )
        attempt = GrammarAttempt.objects.get(user=self.user)
        self.assertTrue(attempt.is_correct)
        self.assertContains(
            self.client.get(response.url),
            "Correct!",
        )
        self.assertTrue(
            StudyActivity.objects.filter(
                user=self.user,
                activity_type="grammar",
            ).exists()
        )

    def test_grammar_guide_shows_rules_examples_and_requires_login(self):
        guide_url = reverse("learning:grammar_guide")

        response = self.client.get(guide_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Subject-verb agreement")
        self.assertContains(response, "The list of proposed changes is on the noticeboard.")
        self.assertContains(response, "Common mistake:")

        self.client.logout()
        response = self.client.get(guide_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={guide_url}",
        )

    def test_grammar_test_uses_selected_topics_and_shows_final_review(self):
        selected_topics = list(
            GrammarTopic.objects.filter(slug__in=("articles", "conditionals"))
        )
        test_url = reverse("learning:grammar_test")

        response = self.client.post(
            test_url,
            {
                "action": "start",
                "topics": [str(topic.pk) for topic in selected_topics],
                "question_count": "3",
            },
        )

        self.assertRedirects(response, test_url)
        quiz = self.client.session["grammar_test"]
        self.assertEqual(len(quiz["question_ids"]), 3)
        self.assertEqual(len(set(quiz["question_ids"])), 3)
        questions = list(
            GrammarQuestion.objects.filter(pk__in=quiz["question_ids"])
        )
        self.assertEqual(
            {question.topic for question in questions},
            set(selected_topics),
        )

        for index, question_id in enumerate(quiz["question_ids"]):
            question = GrammarQuestion.objects.get(pk=question_id)
            answer = question.correct_answer
            if index == 2:
                answer = next(
                    option
                    for option in question.options
                    if option != question.correct_answer
                )
            response = self.client.post(
                test_url,
                {
                    "action": "answer",
                    "question_id": str(question.pk),
                    "answer": answer,
                },
            )
            self.assertRedirects(response, test_url)

        self.assertEqual(GrammarAttempt.objects.filter(user=self.user).count(), 3)
        self.assertEqual(
            StudyActivity.objects.filter(
                user=self.user,
                activity_type="grammar",
            ).count(),
            1,
        )
        response = self.client.get(test_url)
        self.assertContains(response, "Your score: 2 / 3")
        self.assertContains(response, "TEST COMPLETE")
        self.assertContains(response, "Correct answer:")

    def test_grammar_test_requires_login_and_limits_count_to_selected_topics(self):
        test_url = reverse("learning:grammar_test")
        self.client.logout()
        response = self.client.get(test_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={test_url}",
        )

        self.client.force_login(self.user)
        topic = GrammarTopic.objects.get(slug="articles")
        available_count = GrammarQuestion.objects.filter(
            topic=topic,
            is_active=True,
        ).count()
        response = self.client.post(
            test_url,
            {
                "action": "start",
                "topics": [str(topic.pk)],
                "question_count": str(available_count + 1),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f"Only {available_count} active exercises are available",
        )
        self.assertNotIn("grammar_test", self.client.session)

    def test_tenth_favorite_awards_prompt_curator_badge(self):
        prompts = list(WritingPrompt.objects.filter(is_active=True)[:10])
        self.assertEqual(len(prompts), 10)
        FavoriteQuestion.objects.bulk_create(
            [
                FavoriteQuestion(user=self.user, prompt=prompt)
                for prompt in prompts[:-1]
            ]
        )

        self.client.post(
            reverse("learning:toggle_favorite", args=(prompts[-1].slug,))
        )

        self.assertTrue(
            UserAchievement.objects.filter(
                user=self.user,
                badge_code="ten_favorites",
            ).exists()
        )

    def test_daily_challenge_saves_existing_submission_and_completion(self):
        prompt = get_daily_prompt()
        response = self.client.get(reverse("learning:daily_challenge"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, prompt.title)

        response = self.client.post(
            reverse("learning:daily_challenge"),
            {"response_text": "A complete response for today's writing practice."},
        )

        self.assertRedirects(response, reverse("learning:daily_challenge"))
        self.assertTrue(
            WritingResponse.objects.filter(user=self.user, prompt=prompt).exists()
        )
        self.assertTrue(
            DailyChallengeCompletion.objects.filter(
                user=self.user,
                prompt=prompt,
            ).exists()
        )
        self.assertEqual(
            StudyActivity.objects.filter(user=self.user, activity_type="challenge").count(),
            1,
        )

    def test_streak_counts_consecutive_active_days(self):
        today = timezone.localdate()
        for days_ago in (0, 1, 2, 5):
            StudyActivity.objects.create(
                user=self.user,
                activity_type="writing",
                activity_date=today - timedelta(days=days_ago),
            )

        summary = get_streak_summary(self.user, today=today)

        self.assertEqual(summary, {"current": 3, "best": 3, "active_dates": 4})

    def test_grammar_milestone_is_awarded_automatically(self):
        for _ in range(10):
            self.client.post(
                reverse("learning:grammar"),
                {
                    "question_id": self.grammar_question.pk,
                    "answer": self.grammar_question.correct_answer,
                },
            )

        self.assertEqual(GrammarAttempt.objects.filter(user=self.user).count(), 10)
        self.assertTrue(
            UserAchievement.objects.filter(
                user=self.user,
                badge_code="ten_grammar",
            ).exists()
        )

    def test_weakness_practice_uses_the_lowest_evaluation_criterion(self):
        WritingEvaluation.objects.create(
            user=self.user,
            prompt=self.prompt,
            overall_band=6.5,
            report={
                "criteria": [
                    {"key": "task_achievement_response", "band": 7.0},
                    {"key": "coherence_cohesion", "band": 6.5},
                    {"key": "lexical_resource", "band": 6.0},
                    {"key": "grammatical_range_accuracy", "band": 5.5},
                ]
            },
        )

        response = self.client.get(reverse("learning:weakness_practice"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Focus on Grammatical Range &amp; Accuracy")
        self.assertContains(response, "Practice grammar")
        self.assertContains(response, "Writing Task 1")
