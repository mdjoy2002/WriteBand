from collections import Counter

from config.ai_providers import configured_providers
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (
    ReadingAttempt,
    ReadingAIFeature,
    ReadingAIInteraction,
    ReadingPassage,
    ReadingQuestionType,
    ReadingStudentAnswer,
    ReadingTest,
)
from .services import (
    build_question_snapshot,
    result_review,
    save_student_answer,
    submit_attempt,
)


def reading_ai_available():
    return settings.READING_AI_ENABLED and bool(configured_providers())


def _tutor_history(user, attempt):
    interactions = list(
        ReadingAIInteraction.objects.filter(
            user=user,
            attempt=attempt,
            feature=ReadingAIFeature.TUTOR,
        ).order_by("-created_at")[:6]
    )
    interactions.reverse()
    return [interaction.response for interaction in interactions]


@login_required
def index(request):
    test_type = request.GET.get("type", "")
    valid_types = {value for value, _ in ReadingTest.TestType.choices}
    if test_type and test_type not in valid_types:
        return HttpResponseBadRequest("Choose Academic or General Training Reading.")

    tests = (
        ReadingTest.objects.filter(is_published=True)
        .annotate(
            passage_count=Count("passages", distinct=True),
            question_count=Count("questions", distinct=True),
        )
        .prefetch_related("passages")
    )
    if test_type:
        tests = tests.filter(test_type=test_type)
    attempts = ReadingAttempt.objects.filter(user=request.user)
    completed_attempts = attempts.filter(submitted_at__isnull=False)
    summary = completed_attempts.aggregate(
        count=Count("pk"),
    )
    band_attempts = completed_attempts.exclude(estimated_band__isnull=True)
    bands = list(band_attempts.values_list("estimated_band", flat=True))
    average_band = sum(bands) / len(bands) if bands else None
    latest_band = bands[0] if bands else None

    question_type_stats = list(
        ReadingStudentAnswer.objects.filter(
            attempt__user=request.user,
            attempt__submitted_at__isnull=False,
        )
        .values("question__question_type")
        .annotate(
            answered=Count("pk"),
            incorrect=Count("pk", filter=Q(is_correct=False)),
        )
        .order_by("-incorrect", "-answered")[:5]
    )
    for item in question_type_stats:
        item["question_type_label"] = dict(ReadingQuestionType.choices).get(
            item["question__question_type"],
            item["question__question_type"],
        )

    return render(
        request,
        "reading/index.html",
        {
            "tests": tests,
            "selected_type": test_type,
            "test_types": ReadingTest.TestType.choices,
            "active_attempts": attempts.filter(submitted_at__isnull=True).select_related(
                "test"
            )[:5],
            "recent_attempts": completed_attempts.select_related("test")[:8],
            "full_band_history": completed_attempts.filter(
                scope=ReadingAttempt.Scope.FULL,
                estimated_band__isnull=False,
                test__test_format=ReadingTest.Format.FULL,
            ).select_related("test")[:8],
            "attempt_count": summary["count"],
            "average_band": average_band,
            "latest_band": latest_band,
            "question_type_stats": question_type_stats,
            "reading_ai_enabled": reading_ai_available(),
            "weakness_url": reverse("reading:ai_weakness"),
            "vocabulary_url": reverse("reading:vocabulary"),
        },
    )


@login_required
def test_detail(request, slug):
    test = get_object_or_404(
        ReadingTest.objects.prefetch_related("passages__questions"),
        slug=slug,
        is_published=True,
    )
    passage_data = []
    question_types = {}
    for passage in test.passages.all():
        questions = list(passage.questions.all())
        question_count = len(questions)
        if not question_count:
            continue
        passage_data.append({"passage": passage, "question_count": question_count})
        counts = Counter(question.question_type for question in questions)
        for value, count in counts.items():
            if count:
                question_types[value] = {
                    "value": value,
                    "label": dict(ReadingQuestionType.choices)[value],
                    "count": question_types.get(value, {}).get("count", 0) + count,
                }

    return render(
        request,
        "reading/test_detail.html",
        {
            "test": test,
            "passages": passage_data,
            "question_types": sorted(
                question_types.values(),
                key=lambda item: item["label"],
            ),
            "open_attempts": ReadingAttempt.objects.filter(
                user=request.user,
                test=test,
                submitted_at__isnull=True,
            ),
        },
    )


@login_required
@require_POST
def start_attempt(request, slug):
    test = get_object_or_404(ReadingTest, slug=slug, is_published=True)
    scope = request.POST.get("scope", ReadingAttempt.Scope.FULL)
    passage = None
    question_type = ""
    if scope == ReadingAttempt.Scope.FULL:
        if test.test_format != ReadingTest.Format.FULL:
            messages.error(request, "This is a practice test, not a full 40-question mock test.")
            return redirect("reading:test_detail", slug=test.slug)
    elif scope == ReadingAttempt.Scope.PASSAGE:
        passage = get_object_or_404(
            ReadingPassage,
            test=test,
            pk=request.POST.get("passage_id"),
        )
    elif scope == ReadingAttempt.Scope.QUESTION_TYPE:
        question_type = request.POST.get("question_type", "")
        if question_type not in dict(ReadingQuestionType.choices):
            return HttpResponseBadRequest("Choose a valid Reading question type.")
    else:
        return HttpResponseBadRequest("Choose a valid Reading practice mode.")

    snapshot = build_question_snapshot(
        test,
        scope=scope,
        passage=passage,
        question_type=question_type,
    )
    if not snapshot["questions"]:
        messages.error(request, "This selection does not have any available questions yet.")
        return redirect("reading:test_detail", slug=test.slug)

    attempt = ReadingAttempt.objects.create(
        user=request.user,
        test=test,
        scope=scope,
        selected_passage=passage,
        selected_question_type=question_type,
        duration_minutes=(
            ReadingTest.FULL_TEST_DURATION_MINUTES
            if scope == ReadingAttempt.Scope.FULL
            else test.duration_minutes
        ),
        question_snapshot=snapshot,
    )
    return redirect("reading:attempt", pk=attempt.pk)


@login_required
def attempt(request, pk):
    reading_attempt = get_object_or_404(
        ReadingAttempt.objects.select_related("test"),
        pk=pk,
        user=request.user,
    )
    if reading_attempt.submitted_at:
        return redirect("reading:result", pk=reading_attempt.pk)
    if timezone.now() >= reading_attempt.deadline_at:
        submitted = submit_attempt(reading_attempt, auto_submitted=True)
        return redirect("reading:result", pk=submitted.pk)

    questions = reading_attempt.question_snapshot["questions"]
    passages = reading_attempt.question_snapshot["passages"]
    answers = {
        str(answer.question_id): answer.answer
        for answer in reading_attempt.student_answers.all()
    }
    passage_by_id = {item["id"]: item for item in passages}
    safe_questions = []
    for question in questions:
        safe_question = {
            key: value
            for key, value in question.items()
            if key not in {"correct_answers", "explanation"}
        }
        safe_question["passage"] = passage_by_id.get(question["passage_id"], {})
        safe_question["answer"] = answers.get(str(question["id"]), [])
        safe_questions.append(safe_question)

    initial_question = next(
        (
            index
            for index, question in enumerate(safe_questions)
            if not question["answer"]
        ),
        0,
    )
    session_data = {
        "id": reading_attempt.pk,
        "test_title": reading_attempt.test.title,
        "test_type": reading_attempt.test.get_test_type_display(),
        "section_label": reading_attempt.test.section_label,
        "scope": reading_attempt.get_scope_display(),
        "deadline": reading_attempt.deadline_at.isoformat(),
        "duration_minutes": reading_attempt.duration_minutes,
    }
    return render(
        request,
        "reading/attempt.html",
        {
            "session": session_data,
            "questions": safe_questions,
            "passages": passages,
            "answers": answers,
            "initial_question": initial_question,
            "save_url": reverse("reading:save_answer", args=(reading_attempt.pk,)),
            "submit_url": reverse("reading:submit", args=(reading_attempt.pk,)),
            "history_url": reverse("reading:index"),
            "test_detail_url": reverse(
                "reading:test_detail",
                args=(reading_attempt.test.slug,),
            ),
            "reading_ai_enabled": reading_ai_available(),
            "reading_ai_allowed": (
                reading_attempt.scope != ReadingAttempt.Scope.FULL
                and reading_ai_available()
            ),
            "passage_explanation_url": reverse(
                "reading:ai_passage_explanation",
                args=(reading_attempt.pk,),
            ),
            "vocabulary_lookup_url": reverse(
                "reading:ai_vocabulary_lookup",
                args=(reading_attempt.pk,),
            ),
            "tutor_url": reverse("reading:ai_tutor", args=(reading_attempt.pk,)),
            "vocabulary_url": reverse("reading:vocabulary"),
            "tutor_history": _tutor_history(request.user, reading_attempt),
        },
    )


@login_required
@require_POST
def save_answer(request, pk):
    with transaction.atomic():
        reading_attempt = get_object_or_404(
            ReadingAttempt.objects.select_for_update(),
            pk=pk,
            user=request.user,
        )
        if reading_attempt.submitted_at:
            return JsonResponse({"status": "submitted"}, status=409)
        if timezone.now() >= reading_attempt.deadline_at:
            submit_attempt(reading_attempt, auto_submitted=True)
            return JsonResponse({"status": "expired"}, status=409)
        status = save_student_answer(
            reading_attempt,
            request.POST.get("question_id", ""),
            request.POST.getlist("answer"),
        )
        if status != "saved":
            return JsonResponse({"status": status}, status=400)
    return JsonResponse({"status": "saved"})


@login_required
@require_POST
def submit(request, pk):
    reading_attempt = get_object_or_404(
        ReadingAttempt.objects.select_related("test"),
        pk=pk,
        user=request.user,
    )
    try:
        reading_attempt = submit_attempt(
            reading_attempt,
            post_data=request.POST,
            auto_submitted=request.POST.get("auto_submitted") == "1",
        )
    except ValidationError:
        messages.error(request, "One or more answers were invalid. Review them and submit again.")
        return redirect("reading:attempt", pk=reading_attempt.pk)
    return redirect("reading:result", pk=reading_attempt.pk)


@login_required
def result(request, pk):
    reading_attempt = get_object_or_404(
        ReadingAttempt.objects.select_related("test"),
        pk=pk,
        user=request.user,
        submitted_at__isnull=False,
    )
    review = result_review(reading_attempt)
    for item in review:
        item["ai_explanation_url"] = reverse(
            "reading:ai_answer_explanation",
            args=(reading_attempt.pk, item["id"]),
        )
        item["ai_paraphrase_url"] = reverse(
            "reading:ai_paraphrase",
            args=(reading_attempt.pk, item["id"]),
        )
    passage_stats = {}
    type_stats = {}
    for item in review:
        passage_id = item["passage"].get("id")
        passage_stat = passage_stats.setdefault(
            passage_id,
            {
                "title": item["passage"].get("title", ""),
                "number": item["passage"].get("number", 0),
                "total": 0,
                "correct": 0,
            },
        )
        passage_stat["total"] += 1
        passage_stat["correct"] += int(item["is_correct"])

        type_stat = type_stats.setdefault(
            item["question_type"],
            {
                "label": item["question_type_label"],
                "total": 0,
                "correct": 0,
            },
        )
        type_stat["total"] += 1
        type_stat["correct"] += int(item["is_correct"])

    elapsed_minutes, elapsed_seconds = divmod(reading_attempt.time_taken_seconds, 60)
    return render(
        request,
        "reading/result.html",
        {
            "attempt": reading_attempt,
            "review": review,
            "incorrect_review": [item for item in review if item["answered"] and not item["is_correct"]],
            "passage_stats": sorted(
                passage_stats.values(),
                key=lambda item: item["number"],
            ),
            "question_type_stats": sorted(
                type_stats.values(),
                key=lambda item: item["label"],
            ),
            "time_taken_minutes": elapsed_minutes,
            "time_taken_seconds": elapsed_seconds,
            "reading_ai_enabled": reading_ai_available(),
            "tutor_url": reverse("reading:ai_tutor", args=(reading_attempt.pk,)),
            "tutor_history": _tutor_history(request.user, reading_attempt),
        },
    )


@login_required
def history(request):
    attempts = ReadingAttempt.objects.filter(user=request.user).select_related("test")
    return render(
        request,
        "reading/history.html",
        {
            "active_attempts": attempts.filter(submitted_at__isnull=True),
            "completed_attempts": attempts.filter(submitted_at__isnull=False),
        },
    )


@staff_member_required
def admin_preview(request, pk):
    test = get_object_or_404(
        ReadingTest.objects.prefetch_related("passages__questions__options"),
        pk=pk,
    )
    snapshot = build_question_snapshot(
        test,
        scope=ReadingAttempt.Scope.FULL,
    )
    questions = [
        {
            key: value
            for key, value in question.items()
            if key not in {"correct_answers", "explanation"}
        }
        for question in snapshot["questions"]
    ]
    return render(
        request,
        "reading/preview.html",
        {
            "test": test,
            "passages": snapshot["passages"],
            "questions": questions,
        },
    )

