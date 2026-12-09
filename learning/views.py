import random
import re
import unicodedata

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import (
    Avg,
    Case,
    Count,
    IntegerField,
    Prefetch,
    Q,
    Value,
    When,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from evaluation.models import WritingEvaluation
from practice.forms import WritingResponseForm
from practice.models import WritingPrompt, WritingResponse

from .forms import (
    DICTIONARY_PRACTICE_DIRECTIONS,
    DailyStudyGoalForm,
    DictionaryPracticeAnswerForm,
    DictionaryTestSetupForm,
    GrammarTestSetupForm,
    OwnVocabularyAnswerForm,
    VocabularyEntryForm,
)
from .models import (
    ActivityType,
    BengaliDictionaryEntry,
    DailyChallengeCompletion,
    DailyStudyGoal,
    FavoriteQuestion,
    GrammarAttempt,
    GrammarQuestion,
    GrammarRule,
    GrammarTopic,
    StudyActivity,
    VocabularyEntry,
)
from .services import (
    BADGE_DETAILS,
    award_achievements,
    award_achievements,
    badge_status,
    get_daily_prompt,
    get_streak_summary,
    record_study_activity,
)


@login_required
def index(request):
    today = timezone.localdate()
    goal, _ = DailyStudyGoal.objects.get_or_create(
        user=request.user,
        goal_date=today,
    )
    if request.method == "POST":
        goal_form = DailyStudyGoalForm(request.POST)
        if goal_form.is_valid():
            goal.target_activities = goal_form.cleaned_data["target_activities"]
            goal.save(update_fields=("target_activities",))
            messages.success(request, "Your daily study goal has been updated.")
            return redirect("learning:index")
    else:
        goal_form = DailyStudyGoalForm(
            initial={"target_activities": goal.target_activities}
        )

    daily_prompt = get_daily_prompt(today)
    challenge_complete = (
        daily_prompt is not None
        and DailyChallengeCompletion.objects.filter(
            user=request.user,
            challenge_date=today,
        ).exists()
    )
    activity_count = StudyActivity.objects.filter(
        user=request.user,
        activity_date=today,
    ).count()
    grammar_summary = GrammarAttempt.objects.filter(user=request.user).aggregate(
        total=Count("pk"),
        correct=Count("pk", filter=Q(is_correct=True)),
    )
    achievements = badge_status(request.user)

    return render(
        request,
        "learning/index.html",
        {
            "today": today,
            "daily_goal": goal,
            "goal_form": goal_form,
            "activity_count": activity_count,
            "goal_progress": min(
                100,
                round(activity_count * 100 / goal.target_activities),
            ),
            "streak": get_streak_summary(request.user, today=today),
            "daily_prompt": daily_prompt,
            "challenge_complete": challenge_complete,
            "favorite_count": FavoriteQuestion.objects.filter(
                user=request.user
            ).count(),
            "vocabulary_count": VocabularyEntry.objects.filter(
                user=request.user
            ).count(),
            "grammar_total": grammar_summary["total"],
            "grammar_correct": grammar_summary["correct"],
            "achievements": achievements,
            "earned_achievements": [
                achievement for achievement in achievements if achievement["earned"]
            ][:4],
            "badge_total": len(BADGE_DETAILS),
        },
    )


@login_required
def favorites(request):
    favorite_questions = FavoriteQuestion.objects.filter(
        user=request.user
    ).select_related("prompt")
    return render(
        request,
        "learning/favorites.html",
        {"favorite_questions": favorite_questions},
    )


@login_required
@require_POST
def toggle_favorite(request, slug):
    prompt = get_object_or_404(WritingPrompt, slug=slug, is_active=True)
    favorite, created = FavoriteQuestion.objects.get_or_create(
        user=request.user,
        prompt=prompt,
    )
    if created:
        award_achievements(request.user)
        messages.success(request, "Question added to your favorites.")
    else:
        favorite.delete()
        messages.success(request, "Question removed from your favorites.")
    return redirect("practice:prompt_detail", slug=slug)


@login_required
def vocabulary(request):
    source_slug = (
        request.POST.get("source_prompt", "")
        if request.method == "POST"
        else request.GET.get("source", "")
    )
    source_prompt = None
    if source_slug:
        source_prompt = get_object_or_404(
            WritingPrompt,
            slug=source_slug,
            is_active=True,
        )

    initial = {}
    if request.method == "GET":
        initial = {
            "word": request.GET.get("word", "")[:100],
            "meaning": request.GET.get("meaning", "")[:300],
            "example": request.GET.get("example", "")[:500],
        }
    form = VocabularyEntryForm(
        request.POST if request.method == "POST" else None,
        user=request.user,
        initial=initial,
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.source_prompt = source_prompt
            entry.save()
            record_study_activity(request.user, ActivityType.VOCABULARY)
        messages.success(request, "Word added to your vocabulary builder.")
        return redirect("learning:vocabulary")

    entries = VocabularyEntry.objects.filter(user=request.user).select_related(
        "source_prompt"
    )
    return render(
        request,
        "learning/vocabulary.html",
        {"form": form, "entries": entries, "source_prompt": source_prompt},
    )


@login_required
def dictionary(request):
    query = request.GET.get("q", "").strip()[:100]
    entries = BengaliDictionaryEntry.objects.all()
    if query:
        entries = entries.filter(
            Q(english_word__icontains=query)
            | Q(bengali_meaning__icontains=query)
            | Q(definitions__icontains=query)
        )
    entries = entries.annotate(
        missing_english=Case(
            When(english_word="", then=Value(1)),
            default=Value(0),
            output_field=IntegerField(),
        )
    ).order_by("missing_english", "english_word", "bengali_meaning")
    page = Paginator(entries, 50).get_page(request.GET.get("page"))
    return render(
        request,
        "learning/dictionary.html",
        {
            "page": page,
            "query": query,
            "dictionary_count": BengaliDictionaryEntry.objects.count(),
        },
    )


EASY_ENGLISH_WORDS = (
    "apple", "big", "black", "book", "bread", "bus", "car", "cat", "child",
    "city", "clean", "coffee", "cold", "come", "country", "day", "dog", "eat",
    "easy", "family", "fast", "father", "food", "friend", "good", "go", "green",
    "happy", "hard", "help", "home", "hot", "house", "learn", "love", "make",
    "milk", "money", "moon", "morning", "mother", "name", "new", "night", "no",
    "old", "open", "play", "read", "red", "rice", "road", "school", "see",
    "small", "slow", "speak", "start", "stop", "sun", "take", "teach", "tea",
    "time", "today", "tomorrow", "tree", "walk", "water", "white", "work",
    "write", "wrong", "yes",
)

DICTIONARY_ANSWER_SEPARATORS = re.compile(r"[,;|/]+")


def _easy_dictionary_entries():
    return BengaliDictionaryEntry.objects.filter(
        source=BengaliDictionaryEntry.Source.BENGALI_DICTIONARY,
        english_word__in=EASY_ENGLISH_WORDS,
    ).order_by()


def _random_dictionary_entry():
    entries = list(_easy_dictionary_entries())
    return random.choice(entries) if entries else None


def _normalize_dictionary_answer(answer):
    normalized = unicodedata.normalize("NFKC", answer).casefold()
    normalized = "".join(
        character
        if character.isalnum() or unicodedata.category(character).startswith("M")
        else " "
        for character in normalized
    )
    return " ".join(normalized.split())


def _saved_vocabulary_answer_matches(answer, expected_answer):
    submitted = _normalize_dictionary_answer(answer)
    if not submitted:
        return False

    candidates = set()
    for candidate in DICTIONARY_ANSWER_SEPARATORS.split(expected_answer):
        normalized = _normalize_dictionary_answer(candidate)
        if normalized:
            candidates.add(normalized)
    return submitted in candidates


def _one_edit_apart(first, second):
    if abs(len(first) - len(second)) > 1:
        return False

    if len(first) == len(second):
        mismatches = [
            index
            for index, (first_char, second_char) in enumerate(zip(first, second))
            if first_char != second_char
        ]
        if len(mismatches) == 1:
            return True
        return (
            len(mismatches) == 2
            and mismatches[1] == mismatches[0] + 1
            and first[mismatches[0]] == second[mismatches[1]]
            and first[mismatches[1]] == second[mismatches[0]]
        )

    shorter, longer = sorted((first, second), key=len)
    short_index = 0
    long_index = 0
    edits = 0
    while short_index < len(shorter) and long_index < len(longer):
        if shorter[short_index] == longer[long_index]:
            short_index += 1
            long_index += 1
            continue
        edits += 1
        if edits > 1:
            return False
        long_index += 1
    return True


def _dictionary_answer_matches(answer, expected_answers, entry, direction):
    submitted = _normalize_dictionary_answer(answer)
    if not submitted:
        return False

    candidates = set()
    for expected in expected_answers:
        for candidate in DICTIONARY_ANSWER_SEPARATORS.split(expected):
            normalized_candidate = _normalize_dictionary_answer(candidate)
            if normalized_candidate:
                candidates.add(normalized_candidate)
    if submitted in candidates:
        return True

    submitted_words = submitted.split()
    has_close_match = False
    for candidate in candidates:
        candidate_words = candidate.split()
        if len(submitted_words) != len(candidate_words):
            continue
        changed_words = 0
        for submitted_word, candidate_word in zip(
            submitted_words,
            candidate_words,
        ):
            if submitted_word == candidate_word:
                continue
            if (
                min(len(submitted_word), len(candidate_word)) < 5
                or not _one_edit_apart(submitted_word, candidate_word)
            ):
                break
            changed_words += 1
            if changed_words > 1:
                break
        else:
            if changed_words == 1:
                has_close_match = True
                break

    if not has_close_match:
        return False

    answer_field = (
        "english_word"
        if direction == "bengali_to_english"
        else "bengali_meaning"
    )
    return not (
        BengaliDictionaryEntry.objects.filter(
            source=entry.source,
            **{f"{answer_field}__iexact": answer},
        )
        .exclude(pk=entry.pk)
        .exists()
    )


def _dictionary_answer_alternatives(entry, direction):
    if direction == "english_to_bengali":
        alternatives = BengaliDictionaryEntry.objects.filter(
            source=entry.source,
            english_word=entry.english_word,
        ).values_list("bengali_meaning", flat=True)
    else:
        alternatives = BengaliDictionaryEntry.objects.filter(
            source=entry.source,
            bengali_meaning=entry.bengali_meaning,
            english_word__gt="",
        ).values_list("english_word", flat=True)
    expected_answer = (
        entry.bengali_meaning
        if direction == "english_to_bengali"
        else entry.english_word
    )
    return [expected_answer, *alternatives]


@login_required
def vocabulary_practice(request):
    direction = request.GET.get("direction", "")
    entry = None
    feedback = None

    if request.method == "POST":
        form = DictionaryPracticeAnswerForm(request.POST)
        if form.is_valid():
            direction = form.cleaned_data["direction"]
            entry = form.cleaned_data["entry"]
            expected_answer = (
                entry.bengali_meaning
                if direction == "english_to_bengali"
                else entry.english_word
            )
            is_correct = _dictionary_answer_matches(
                form.cleaned_data["answer"],
                _dictionary_answer_alternatives(entry, direction),
                entry,
                direction,
            )
            record_study_activity(request.user, ActivityType.VOCABULARY)
            request.session["dictionary_practice_feedback"] = {
                "direction": direction,
                "entry_id": entry.pk,
                "is_correct": is_correct,
                "expected_answer": expected_answer,
            }
            return redirect(
                f"{reverse('learning:vocabulary_practice')}"
                f"?direction={direction}&entry={entry.pk}"
            )
        direction = request.POST.get("direction", "")
        entry = form.cleaned_data.get("entry")
    elif direction in dict(DICTIONARY_PRACTICE_DIRECTIONS):
        entry_id = request.GET.get("entry")
        entry = (
            get_object_or_404(BengaliDictionaryEntry, pk=entry_id)
            if entry_id
            else _random_dictionary_entry()
        )
        stored_feedback = request.session.pop(
            "dictionary_practice_feedback",
            None,
        )
        if (
            stored_feedback
            and stored_feedback.get("direction") == direction
            and entry is not None
            and stored_feedback.get("entry_id") == entry.pk
        ):
            feedback = stored_feedback
        form = DictionaryPracticeAnswerForm(
            initial={"direction": direction, "entry": entry}
        )
    else:
        direction = ""
        form = None

    return render(
        request,
        "learning/vocabulary_practice.html",
        {
            "direction": direction,
            "directions": DICTIONARY_PRACTICE_DIRECTIONS,
            "entry": entry,
            "form": form,
            "feedback": feedback,
        },
    )


def _render_vocabulary_test(request, setup_form=None, answer_form=None):
    quiz = request.session.get("vocabulary_test")
    if not isinstance(quiz, dict):
        quiz = None

    if quiz is None:
        return render(
            request,
            "learning/vocabulary_test.html",
            {
                "setup_form": setup_form or DictionaryTestSetupForm(),
                "quiz": None,
                "easy_word_count": _easy_dictionary_entries().count(),
            },
        )

    answers = quiz["answers"]
    question_count = len(quiz["entry_ids"])
    current_index = len(answers)
    completed = current_index >= question_count
    score = sum(answer["is_correct"] for answer in answers)
    current_entry = None
    current_direction = None
    if not completed:
        current_entry = get_object_or_404(
            BengaliDictionaryEntry,
            pk=quiz["entry_ids"][current_index],
        )
        current_direction = quiz["question_directions"][current_index]
        if answer_form is None:
            answer_form = DictionaryPracticeAnswerForm(
                initial={
                    "direction": current_direction,
                    "entry": current_entry,
                }
            )

    return render(
        request,
        "learning/vocabulary_test.html",
        {
            "quiz": quiz,
            "completed": completed,
            "score": score,
            "question_count": question_count,
            "current_index": current_index,
            "progress_percent": round(current_index * 100 / question_count),
            "current_entry": current_entry,
            "current_direction": current_direction,
            "answer_form": answer_form,
            "last_feedback": answers[-1] if answers and not completed else None,
            "review_rows": answers if completed else [],
            "setup_form": setup_form,
        },
    )


@login_required
def vocabulary_test(request):
    if request.method != "POST":
        return _render_vocabulary_test(request)

    action = request.POST.get("action")
    if action == "restart":
        request.session.pop("vocabulary_test", None)
        return redirect("learning:vocabulary_test")

    if action == "start":
        setup_form = DictionaryTestSetupForm(request.POST)
        if setup_form.is_valid():
            question_count = setup_form.cleaned_data["question_count"]
            available_ids = list(
                _easy_dictionary_entries()
                .order_by()
                .values_list("pk", flat=True)
            )
            available_count = len(available_ids)
            if not available_count:
                setup_form.add_error(
                    None,
                    "There are no easy words available to test yet.",
                )
            elif question_count > available_count:
                setup_form.add_error(
                    "question_count",
                    f"Choose no more than {available_count} exercises.",
                )
            else:
                direction = setup_form.cleaned_data["direction"]
                entry_ids = random.sample(available_ids, question_count)
                if direction == "mixed":
                    direction_codes = [
                        direction_code
                        for direction_code, _ in DICTIONARY_PRACTICE_DIRECTIONS
                    ]
                    question_directions = [
                        direction_codes[index % len(direction_codes)]
                        for index in range(len(entry_ids))
                    ]
                    random.shuffle(question_directions)
                else:
                    question_directions = [direction] * len(entry_ids)
                request.session["vocabulary_test"] = {
                    "direction": direction,
                    "entry_ids": entry_ids,
                    "question_directions": question_directions,
                    "answers": [],
                }
                return redirect("learning:vocabulary_test")
        return _render_vocabulary_test(request, setup_form=setup_form)

    quiz = request.session.get("vocabulary_test")
    if action != "answer" or not isinstance(quiz, dict):
        return redirect("learning:vocabulary_test")

    answers = quiz["answers"]
    if len(answers) >= len(quiz["entry_ids"]):
        return redirect("learning:vocabulary_test")

    current_index = len(answers)
    expected_entry_id = quiz["entry_ids"][current_index]
    expected_direction = quiz["question_directions"][current_index]
    answer_form = DictionaryPracticeAnswerForm(request.POST)
    if answer_form.is_valid():
        entry = answer_form.cleaned_data["entry"]
        direction = answer_form.cleaned_data["direction"]
        if entry.pk != expected_entry_id or direction != expected_direction:
            answer_form.add_error(
                None,
                "This question changed. Please answer the question shown.",
            )
        else:
            prompt = (
                entry.english_word
                if direction == "english_to_bengali"
                else entry.bengali_meaning
            )
            expected_answer = (
                entry.bengali_meaning
                if direction == "english_to_bengali"
                else entry.english_word
            )
            submitted_answer = answer_form.cleaned_data["answer"]
            is_correct = _dictionary_answer_matches(
                submitted_answer,
                _dictionary_answer_alternatives(entry, direction),
                entry,
                direction,
            )
            answers.append(
                {
                    "direction": direction,
                    "prompt": prompt,
                    "submitted_answer": submitted_answer,
                    "expected_answer": expected_answer,
                    "is_correct": is_correct,
                }
            )
            quiz["answers"] = answers
            request.session["vocabulary_test"] = quiz
            if len(answers) == len(quiz["entry_ids"]):
                record_study_activity(request.user, ActivityType.VOCABULARY)
            return redirect("learning:vocabulary_test")

    return _render_vocabulary_test(
        request,
        answer_form=answer_form,
    )


def _valid_own_vocabulary_quiz(quiz):
    if not isinstance(quiz, dict):
        return False

    entry_ids = quiz.get("entry_ids")
    question_directions = quiz.get("question_directions")
    answers = quiz.get("answers")
    valid_directions = {
        direction
        for direction, _ in DICTIONARY_PRACTICE_DIRECTIONS
    }
    return (
        isinstance(entry_ids, list)
        and 0 < len(entry_ids) <= 100
        and all(type(entry_id) is int for entry_id in entry_ids)
        and isinstance(question_directions, list)
        and len(question_directions) == len(entry_ids)
        and all(direction in valid_directions for direction in question_directions)
        and isinstance(answers, list)
        and len(answers) <= len(entry_ids)
        and all(
            isinstance(answer, dict)
            and isinstance(answer.get("is_correct"), bool)
            for answer in answers
        )
    )


def _render_own_vocabulary_test(
    request,
    setup_form=None,
    answer_form=None,
):
    quiz = request.session.get("own_vocabulary_test")
    if quiz is not None and not _valid_own_vocabulary_quiz(quiz):
        request.session.pop("own_vocabulary_test", None)
        messages.error(request, "Your test could not be loaded. Please start again.")
        return redirect("learning:own_vocabulary_test")

    own_word_count = VocabularyEntry.objects.filter(user=request.user).count()
    if quiz is None:
        return render(
            request,
            "learning/vocabulary_test.html",
            {
                "setup_form": setup_form or DictionaryTestSetupForm(
                    initial={"question_count": max(1, min(10, own_word_count))}
                ),
                "quiz": None,
                "own_vocabulary_test": True,
                "own_word_count": own_word_count,
            },
        )

    answers = quiz["answers"]
    question_count = len(quiz["entry_ids"])
    current_index = len(answers)
    completed = current_index >= question_count
    score = sum(answer["is_correct"] for answer in answers)
    current_entry = None
    current_direction = None
    if not completed:
        current_entry = VocabularyEntry.objects.filter(
            pk=quiz["entry_ids"][current_index],
            user=request.user,
        ).first()
        if current_entry is None:
            request.session.pop("own_vocabulary_test", None)
            messages.error(
                request,
                "A saved word in this test is no longer available. Please start again.",
            )
            return redirect("learning:own_vocabulary_test")

        current_direction = quiz["question_directions"][current_index]
        if answer_form is None:
            answer_form = OwnVocabularyAnswerForm(
                initial={
                    "question_index": current_index,
                    "direction": current_direction,
                    "entry": current_entry.pk,
                }
            )

    return render(
        request,
        "learning/vocabulary_test.html",
        {
            "quiz": quiz,
            "completed": completed,
            "score": score,
            "question_count": question_count,
            "current_index": current_index,
            "progress_percent": round(current_index * 100 / question_count),
            "current_entry": current_entry,
            "current_direction": current_direction,
            "answer_form": answer_form,
            "last_feedback": answers[-1] if answers and not completed else None,
            "review_rows": answers if completed else [],
            "own_vocabulary_test": True,
            "own_word_count": own_word_count,
        },
    )


@login_required
def own_vocabulary_test(request):
    if request.method != "POST":
        return _render_own_vocabulary_test(request)

    action = request.POST.get("action")
    if action == "restart":
        request.session.pop("own_vocabulary_test", None)
        return redirect("learning:own_vocabulary_test")

    if action == "start":
        setup_form = DictionaryTestSetupForm(request.POST)
        if setup_form.is_valid():
            question_count = setup_form.cleaned_data["question_count"]
            available_ids = list(
                VocabularyEntry.objects.filter(user=request.user)
                .order_by()
                .values_list("pk", flat=True)
            )
            available_count = len(available_ids)
            if not available_count:
                setup_form.add_error(
                    None,
                    "Save vocabulary words before starting your own test.",
                )
            elif question_count > available_count:
                setup_form.add_error(
                    "question_count",
                    (
                        f"Choose no more than {available_count} saved word"
                        f"{'s' if available_count != 1 else ''}."
                    ),
                )
            else:
                direction = setup_form.cleaned_data["direction"]
                entry_ids = random.sample(available_ids, question_count)
                if direction == "mixed":
                    direction_codes = [
                        direction_code
                        for direction_code, _ in DICTIONARY_PRACTICE_DIRECTIONS
                    ]
                    question_directions = [
                        direction_codes[index % len(direction_codes)]
                        for index in range(len(entry_ids))
                    ]
                    random.shuffle(question_directions)
                else:
                    question_directions = [direction] * len(entry_ids)
                request.session["own_vocabulary_test"] = {
                    "direction": direction,
                    "entry_ids": entry_ids,
                    "question_directions": question_directions,
                    "answers": [],
                }
                return redirect("learning:own_vocabulary_test")
        return _render_own_vocabulary_test(request, setup_form=setup_form)

    quiz = request.session.get("own_vocabulary_test")
    if action != "answer" or not _valid_own_vocabulary_quiz(quiz):
        return redirect("learning:own_vocabulary_test")

    answers = quiz["answers"]
    if len(answers) >= len(quiz["entry_ids"]):
        return redirect("learning:own_vocabulary_test")

    current_index = len(answers)
    expected_entry_id = quiz["entry_ids"][current_index]
    expected_direction = quiz["question_directions"][current_index]
    entry = VocabularyEntry.objects.filter(
        pk=expected_entry_id,
        user=request.user,
    ).first()
    if entry is None:
        request.session.pop("own_vocabulary_test", None)
        messages.error(
            request,
            "A saved word in this test is no longer available. Please start again.",
        )
        return redirect("learning:own_vocabulary_test")

    answer_form = OwnVocabularyAnswerForm(request.POST)
    if answer_form.is_valid():
        direction = answer_form.cleaned_data["direction"]
        if (
            answer_form.cleaned_data["question_index"] != current_index
            or answer_form.cleaned_data["entry"] != expected_entry_id
            or direction != expected_direction
        ):
            answer_form.add_error(
                None,
                "This question changed. Please answer the question shown.",
            )
        else:
            prompt = (
                entry.word
                if direction == "english_to_bengali"
                else entry.meaning
            )
            expected_answer = (
                entry.meaning
                if direction == "english_to_bengali"
                else entry.word
            )
            submitted_answer = answer_form.cleaned_data["answer"]
            answers.append(
                {
                    "direction": direction,
                    "prompt": prompt,
                    "submitted_answer": submitted_answer,
                    "expected_answer": expected_answer,
                    "is_correct": _saved_vocabulary_answer_matches(
                        submitted_answer,
                        expected_answer,
                    ),
                }
            )
            quiz["answers"] = answers
            request.session["own_vocabulary_test"] = quiz
            if len(answers) == len(quiz["entry_ids"]):
                record_study_activity(request.user, ActivityType.VOCABULARY)
            return redirect("learning:own_vocabulary_test")

    return _render_own_vocabulary_test(
        request,
        answer_form=answer_form,
    )


@login_required
@require_POST
def toggle_vocabulary_learned(request, pk):
    entry = get_object_or_404(VocabularyEntry, pk=pk, user=request.user)
    entry.is_learned = not entry.is_learned
    entry.save(update_fields=("is_learned", "updated_at"))
    if entry.is_learned:
        record_study_activity(request.user, ActivityType.VOCABULARY)
        messages.success(request, "Marked as learned.")
    else:
        messages.success(request, "Word moved back to your study list.")
    return redirect("learning:vocabulary")


@login_required
@require_POST
def delete_vocabulary(request, pk):
    entry = get_object_or_404(VocabularyEntry, pk=pk, user=request.user)
    entry.delete()
    messages.success(request, "Vocabulary entry deleted.")
    return redirect("learning:vocabulary")


@login_required
def grammar(request):
    questions = list(GrammarQuestion.objects.filter(is_active=True))
    if not questions:
        return render(
            request,
            "learning/grammar.html",
            {"question": None, "attempt_count": 0, "correct_count": 0},
        )

    question_id = request.GET.get("question")
    if question_id:
        question = get_object_or_404(
            GrammarQuestion,
            pk=question_id,
            is_active=True,
        )
    else:
        question = random.choice(questions)

    answer_error = None
    if request.method == "POST":
        question = get_object_or_404(
            GrammarQuestion,
            pk=request.POST.get("question_id"),
            is_active=True,
        )
        selected_answer = request.POST.get("answer", "")
        if selected_answer not in question.options:
            answer_error = "Choose one of the listed answers."
        else:
            attempt = GrammarAttempt.objects.create(
                user=request.user,
                question=question,
                selected_answer=selected_answer,
                is_correct=selected_answer == question.correct_answer,
            )
            record_study_activity(request.user, ActivityType.GRAMMAR)
            request.session["grammar_feedback"] = {
                "question_id": question.pk,
                "is_correct": attempt.is_correct,
                "explanation": question.explanation,
                "correct_answer": question.correct_answer,
            }
            return redirect(
                f"{reverse('learning:grammar')}?question={question.pk}"
            )

    stored_feedback = request.session.pop("grammar_feedback", None)
    feedback = (
        stored_feedback
        if stored_feedback
        and stored_feedback.get("question_id") == question.pk
        else None
    )
    next_question = questions[(questions.index(question) + 1) % len(questions)]
    attempt_summary = GrammarAttempt.objects.filter(user=request.user).aggregate(
        total=Count("pk"),
        correct=Count("pk", filter=Q(is_correct=True)),
    )
    return render(
        request,
        "learning/grammar.html",
        {
            "question": question,
            "feedback": feedback,
            "answer_error": answer_error,
            "next_question": next_question,
            "attempt_count": attempt_summary["total"],
            "correct_count": attempt_summary["correct"],
        },
    )


@login_required
def grammar_guide(request):
    topics = (
        GrammarTopic.objects.filter(is_active=True)
        .annotate(
            active_question_count=Count(
                "questions",
                filter=Q(questions__is_active=True),
            )
        )
        .prefetch_related(
            Prefetch(
                "rules",
                queryset=GrammarRule.objects.filter(is_active=True),
            ),
        )
    )
    return render(
        request,
        "learning/grammar_guide.html",
        {"topics": topics},
    )


@login_required
def grammar_test(request):
    session_key = "grammar_test"
    quiz = request.session.get(session_key)
    if not isinstance(quiz, dict):
        quiz = None

    setup_form = GrammarTestSetupForm()
    answer_error = None

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "start":
            request.session.pop(session_key, None)
            quiz = None
            setup_form = GrammarTestSetupForm(request.POST)
            if setup_form.is_valid():
                topic_question_ids = {
                    topic.pk: list(
                        GrammarQuestion.objects.filter(
                            is_active=True,
                            topic=topic,
                        ).values_list("pk", flat=True)
                    )
                    for topic in setup_form.cleaned_data["topics"]
                }
                available_topic_ids = [
                    topic_id
                    for topic_id, question_ids in topic_question_ids.items()
                    if question_ids
                ]
                question_count = setup_form.cleaned_data["question_count"]
                chosen_topic_ids = random.sample(
                    available_topic_ids,
                    min(question_count, len(available_topic_ids)),
                )
                chosen_ids = [
                    random.choice(topic_question_ids[topic_id])
                    for topic_id in chosen_topic_ids
                ]
                remaining_ids = [
                    question_id
                    for question_ids in topic_question_ids.values()
                    for question_id in question_ids
                    if question_id not in chosen_ids
                ]
                chosen_ids.extend(
                    random.sample(
                        remaining_ids,
                        question_count - len(chosen_ids),
                    )
                )
                random.shuffle(chosen_ids)
                quiz = {"question_ids": chosen_ids, "answers": []}
                request.session[session_key] = quiz
                return redirect("learning:grammar_test")
        elif action == "answer":
            if (
                quiz is None
                or not isinstance(quiz.get("question_ids"), list)
                or not isinstance(quiz.get("answers"), list)
                or len(quiz["answers"]) >= len(quiz["question_ids"])
            ):
                messages.error(request, "Your grammar test is no longer active.")
                request.session.pop(session_key, None)
                return redirect("learning:grammar_test")

            current_index = len(quiz["answers"])
            question_id = quiz["question_ids"][current_index]
            question = GrammarQuestion.objects.filter(
                pk=question_id,
                is_active=True,
                topic__is_active=True,
            ).first()
            if question is None:
                messages.error(
                    request,
                    "This exercise is no longer available. Please start a new test.",
                )
                request.session.pop(session_key, None)
                return redirect("learning:grammar_test")

            selected_answer = request.POST.get("answer", "")
            if (
                request.POST.get("question_id") != str(question.pk)
                or selected_answer not in question.options
            ):
                answer_error = "Choose one of the listed answers."
            else:
                attempt = GrammarAttempt.objects.create(
                    user=request.user,
                    question=question,
                    selected_answer=selected_answer,
                    is_correct=selected_answer == question.correct_answer,
                )
                quiz["answers"].append(
                    {
                        "question_id": question.pk,
                        "selected_answer": selected_answer,
                        "is_correct": attempt.is_correct,
                    }
                )
                request.session[session_key] = quiz
                award_achievements(request.user)
                if len(quiz["answers"]) == len(quiz["question_ids"]):
                    record_study_activity(request.user, ActivityType.GRAMMAR)
                return redirect("learning:grammar_test")
        elif action == "restart":
            request.session.pop(session_key, None)
            return redirect("learning:grammar_test")

    if quiz is None:
        topics = (
            GrammarTopic.objects.filter(is_active=True)
            .annotate(
                active_question_count=Count(
                    "questions",
                    filter=Q(questions__is_active=True),
                )
            )
            .order_by("sort_order", "name")
        )
        return render(
            request,
            "learning/grammar_test.html",
            {
                "quiz": None,
                "setup_form": setup_form,
                "topics": topics,
            },
        )

    question_ids = quiz.get("question_ids", [])
    answers = quiz.get("answers", [])
    question_count = len(question_ids)
    current_index = len(answers)
    completed = current_index >= question_count
    score = sum(answer["is_correct"] for answer in answers)
    current_question = None
    review_rows = []

    if completed:
        question_map = {
            question.pk: question
            for question in GrammarQuestion.objects.filter(pk__in=question_ids)
            .select_related("topic")
        }
        for answer in answers:
            question = question_map.get(answer["question_id"])
            if question:
                review_rows.append(
                    {
                        "question": question,
                        "selected_answer": answer["selected_answer"],
                        "is_correct": answer["is_correct"],
                    }
                )
    else:
        current_question = GrammarQuestion.objects.filter(
            pk=question_ids[current_index],
            is_active=True,
            topic__is_active=True,
        ).select_related("topic").first()
        if current_question is None:
            messages.error(
                request,
                "This exercise is no longer available. Please start a new test.",
            )
            request.session.pop(session_key, None)
            return redirect("learning:grammar_test")

    return render(
        request,
        "learning/grammar_test.html",
        {
            "quiz": quiz,
            "completed": completed,
            "score": score,
            "question_count": question_count,
            "current_index": current_index,
            "current_question": current_question,
            "answer_error": answer_error,
            "review_rows": review_rows,
            "progress_percent": round(current_index * 100 / question_count),
        },
    )


@login_required
def daily_challenge(request):
    today = timezone.localdate()
    prompt = get_daily_prompt(today)
    completion = DailyChallengeCompletion.objects.filter(
        user=request.user,
        challenge_date=today,
    ).first()
    form = None
    if prompt is not None and completion is None:
        saved_response = WritingResponse.objects.filter(
            user=request.user,
            prompt=prompt,
        ).first()
        form = WritingResponseForm(
            request.POST if request.method == "POST" else None,
            instance=saved_response,
        )
        if request.method == "POST" and form.is_valid():
            with transaction.atomic():
                response = form.save(commit=False)
                response.user = request.user
                response.prompt = prompt
                response.save()
                completion, created = DailyChallengeCompletion.objects.get_or_create(
                    user=request.user,
                    challenge_date=today,
                    defaults={"prompt": prompt},
                )
                if created:
                    record_study_activity(request.user, ActivityType.CHALLENGE)
            messages.success(request, "Today's writing challenge is complete.")
            return redirect("learning:daily_challenge")

    return render(
        request,
        "learning/daily_challenge.html",
        {
            "prompt": prompt,
            "completion": completion,
            "form": form,
            "today": today,
            "min_words": (
                250 if prompt and prompt.category.startswith("task_2_") else 150
            ),
        },
    )


@login_required
def weakness_practice(request):
    evaluations = WritingEvaluation.objects.filter(user=request.user).select_related(
        "prompt"
    )
    scores = {}
    for evaluation in evaluations:
        criteria = evaluation.report.get("criteria", [])
        if not isinstance(criteria, list):
            continue
        for criterion in criteria:
            if not isinstance(criterion, dict):
                continue
            key = criterion.get("key")
            band = criterion.get("band")
            if (
                isinstance(key, str)
                and isinstance(band, (int, float))
                and not isinstance(band, bool)
            ):
                scores.setdefault(key, []).append(float(band))

    weakest = min(
        (
            (key, sum(bands) / len(bands))
            for key, bands in scores.items()
            if bands
        ),
        key=lambda item: item[1],
        default=None,
    )
    task1_average = evaluations.exclude(
        prompt__category__startswith="task_2_"
    ).aggregate(average=Avg("overall_band"))["average"]
    task2_average = evaluations.filter(
        prompt__category__startswith="task_2_"
    ).aggregate(average=Avg("overall_band"))["average"]

    focus_task = None
    if task1_average is not None and task2_average is not None:
        focus_task = "task_2_" if task2_average < task1_average else "task_1"
    elif task2_average is not None:
        focus_task = "task_2_"
    elif task1_average is not None:
        focus_task = "task_1"

    if focus_task == "task_2_":
        prompts = WritingPrompt.objects.filter(
            is_active=True,
            category__startswith="task_2_",
        )
        task_label = "Writing Task 2"
    elif focus_task == "task_1":
        prompts = WritingPrompt.objects.filter(
            is_active=True,
        ).exclude(category__startswith="task_2_")
        task_label = "Writing Task 1"
    else:
        prompts = WritingPrompt.objects.filter(is_active=True)
        task_label = "all writing tasks"

    focus_tool = None
    title = "Build your writing skills"
    reason = "Complete an evaluation to tailor practice to your lowest-scoring criterion."
    if weakest:
        key, average = weakest
        labels = {
            "task_achievement_response": "Task Achievement / Task Response",
            "coherence_cohesion": "Coherence & Cohesion",
            "lexical_resource": "Lexical Resource",
            "grammatical_range_accuracy": "Grammatical Range & Accuracy",
        }
        title = f"Focus on {labels.get(key, 'your weakest criterion')}"
        reason = f"This criterion has your lowest average estimated band ({average:.1f})."
        if key == "grammatical_range_accuracy":
            focus_tool = {
                "label": "Practice grammar",
                "url": reverse("learning:grammar"),
            }
        elif key == "lexical_resource":
            focus_tool = {
                "label": "Review your vocabulary",
                "url": reverse("learning:vocabulary"),
            }

    return render(
        request,
        "learning/weakness_practice.html",
        {
            "title": title,
            "reason": reason,
            "task_label": task_label,
            "prompts": prompts.order_by("category", "title")[:8],
            "focus_tool": focus_tool,
            "has_evaluations": evaluations.exists(),
        },
    )
