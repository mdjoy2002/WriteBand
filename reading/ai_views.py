import json
import random

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .ai_services import (
    ReadingAIError,
    ReadingAIUnavailable,
    explain_answer,
    explain_passage,
    find_paraphrases,
    lookup_vocabulary,
    reading_tutor,
    weakness_analysis,
)
from .models import ReadingAttempt, SavedVocabulary
from .services import normalize_answer


def _request_data(request):
    if len(request.body) > 16000:
        raise ReadingAIError("The AI request is too large.")
    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ReadingAIError("Invalid request data.") from exc
    if not isinstance(payload, dict):
        raise ReadingAIError("Invalid request data.")
    return payload


def _provider_response(result, provider, cached):
    return JsonResponse(
        {
            "result": result,
            "provider": provider,
            "cached": cached,
        }
    )


def _feature_error(exc, status=400):
    return JsonResponse({"error": str(exc)}, status=status)


def _ai_is_enabled():
    return settings.READING_AI_ENABLED


def _owned_attempt(request, pk):
    return get_object_or_404(
        ReadingAttempt.objects.select_related("test"),
        pk=pk,
        user=request.user,
    )


def _can_use_attempt_ai(attempt):
    return attempt.scope != ReadingAttempt.Scope.FULL or attempt.submitted_at is not None


@login_required
@require_POST
def passage_explanation(request, pk):
    if not _ai_is_enabled():
        return _feature_error(ReadingAIError("Reading AI features are disabled."), 503)
    attempt = _owned_attempt(request, pk)
    if not _can_use_attempt_ai(attempt):
        return _feature_error(ReadingAIError("AI help is unavailable during an active exam."), 403)
    try:
        payload = _request_data(request)
        result, provider, cached = explain_passage(
            request.user,
            attempt,
            payload.get("passage_id"),
            payload.get("selected_text"),
        )
    except ReadingAIError as exc:
        return _feature_error(exc, 503 if isinstance(exc, ReadingAIUnavailable) else 400)
    return _provider_response(result, provider, cached)


@login_required
@require_POST
def vocabulary_lookup(request, pk):
    if not _ai_is_enabled():
        return _feature_error(ReadingAIError("Reading AI features are disabled."), 503)
    attempt = _owned_attempt(request, pk)
    if not _can_use_attempt_ai(attempt):
        return _feature_error(ReadingAIError("AI vocabulary help is unavailable during an active exam."), 403)
    try:
        payload = _request_data(request)
        result, provider, cached, saved, saved_id = lookup_vocabulary(
            request.user,
            attempt,
            payload.get("passage_id"),
            payload.get("word"),
            save=payload.get("save") is True,
        )
    except ReadingAIError as exc:
        return _feature_error(exc, 503 if isinstance(exc, ReadingAIUnavailable) else 400)
    response = _provider_response(result, provider, cached)
    response_data = json.loads(response.content)
    response_data.update({"saved": saved, "saved_id": saved_id})
    return JsonResponse(response_data)


@login_required
@require_POST
def answer_explanation(request, pk, question_id):
    if not _ai_is_enabled():
        return _feature_error(ReadingAIError("Reading AI features are disabled."), 503)
    attempt = _owned_attempt(request, pk)
    if not attempt.submitted_at:
        return _feature_error(ReadingAIError("Answer explanations are available after submission."), 403)
    try:
        result, provider, cached = explain_answer(request.user, attempt, question_id)
    except ReadingAIError as exc:
        return _feature_error(exc, 503 if isinstance(exc, ReadingAIUnavailable) else 400)
    return _provider_response(result, provider, cached)


@login_required
@require_POST
def paraphrase_analysis(request, pk, question_id):
    if not _ai_is_enabled():
        return _feature_error(ReadingAIError("Reading AI features are disabled."), 503)
    attempt = _owned_attempt(request, pk)
    if not attempt.submitted_at:
        return _feature_error(ReadingAIError("Paraphrase analysis is available after submission."), 403)
    try:
        result, provider, cached = find_paraphrases(request.user, attempt, question_id)
    except ReadingAIError as exc:
        return _feature_error(exc, 503 if isinstance(exc, ReadingAIUnavailable) else 400)
    return _provider_response(result, provider, cached)


@login_required
@require_POST
def tutor_message(request, pk):
    if not _ai_is_enabled():
        return _feature_error(ReadingAIError("Reading AI features are disabled."), 503)
    attempt = _owned_attempt(request, pk)
    if not _can_use_attempt_ai(attempt):
        return _feature_error(ReadingAIError("The Reading Tutor is unavailable during an active exam."), 403)
    try:
        payload = _request_data(request)
        result, provider, cached = reading_tutor(
            request.user,
            attempt,
            payload.get("question"),
            passage_id=payload.get("passage_id"),
        )
    except ReadingAIError as exc:
        return _feature_error(exc, 503 if isinstance(exc, ReadingAIUnavailable) else 400)
    return _provider_response(result, provider, cached)


@login_required
@require_POST
def analyze_weakness(request):
    if not _ai_is_enabled():
        return _feature_error(ReadingAIError("Reading AI features are disabled."), 503)
    try:
        performance, result, provider, cached = weakness_analysis(request.user)
    except ReadingAIError as exc:
        return _feature_error(exc, 503 if isinstance(exc, ReadingAIUnavailable) else 400)
    return JsonResponse(
        {
            "performance": performance,
            "analysis": result,
            "provider": provider,
            "cached": cached,
        }
    )


@login_required
def vocabulary_list(request):
    search = request.GET.get("q", "").strip()[:100]
    entries = SavedVocabulary.objects.filter(user=request.user)
    if search:
        entries = entries.filter(
            Q(word__icontains=search)
            | Q(meaning_bn__icontains=search)
            | Q(definition__icontains=search)
        )
    return render(
        request,
        "reading/vocabulary.html",
        {
            "entries": entries[:100],
            "search": search,
            "saved_count": SavedVocabulary.objects.filter(user=request.user).count(),
        },
    )


@login_required
@require_POST
def vocabulary_remove(request, pk):
    entry = get_object_or_404(SavedVocabulary, pk=pk, user=request.user)
    entry.delete()
    messages.success(request, f"Removed “{entry.word}” from your Reading vocabulary.")
    return redirect("reading:vocabulary")


@login_required
@require_http_methods(["GET", "POST"])
def vocabulary_quiz(request):
    if request.method == "POST":
        quiz_data = request.session.pop("reading_vocabulary_quiz", None)
        if not isinstance(quiz_data, list) or not quiz_data:
            return HttpResponseBadRequest("Your vocabulary quiz has expired. Start a new quiz.")
        results = []
        score = 0
        unanswered_count = 0
        entry_ids = {
            entry_id
            for item in quiz_data
            for entry_id in [item.get("correct_id"), *item.get("option_ids", [])]
            if isinstance(entry_id, int)
        }
        owned_entries = {
            entry.pk: entry
            for entry in SavedVocabulary.objects.filter(
                user=request.user,
                pk__in=entry_ids,
            )
        }
        for index, item in enumerate(quiz_data):
            correct_id = item.get("correct_id")
            option_ids = item.get("option_ids", [])
            correct_entry = owned_entries.get(correct_id)
            if item.get("input_kind") == "text":
                submitted_text = request.POST.get(f"question-{index}", "").strip()
                selected = submitted_text or "No answer"
                is_answered = bool(submitted_text)
                is_correct = bool(
                    is_answered
                    and correct_entry
                    and normalize_answer(submitted_text)
                    == normalize_answer(correct_entry.word)
                )
            else:
                submitted_id = request.POST.get(f"question-{index}", "")
                is_answered = bool(submitted_id)
                is_valid = (
                    submitted_id.isdigit()
                    and int(submitted_id) in option_ids
                    and int(submitted_id) in owned_entries
                )
                selected_entry = owned_entries.get(int(submitted_id)) if is_valid else None
                selected = (
                    selected_entry.word
                    if selected_entry
                    else ("No answer" if not is_answered else "Invalid option")
                )
                is_correct = bool(is_valid and int(submitted_id) == correct_id)
            score += int(is_correct)
            unanswered_count += int(not is_answered)
            results.append(
                {
                    "prompt_label": item.get("prompt_label", ""),
                    "prompt": item.get("prompt", ""),
                    "selected": selected,
                    "correct": correct_entry.word if correct_entry else "Saved word unavailable",
                    "is_correct": is_correct,
                    "is_answered": is_answered,
                }
            )
        total = len(quiz_data)
        return render(
            request,
            "reading/vocabulary_quiz.html",
            {
                "results": results,
                "score": score,
                "total": total,
                "incorrect_count": total - score - unanswered_count,
                "unanswered_count": unanswered_count,
                "accuracy_percent": round(score / total * 100),
                "submitted": True,
            },
        )

    entries = list(SavedVocabulary.objects.filter(user=request.user))
    can_start = bool(entries)
    questions = []
    if can_start:
        chosen = random.sample(entries, len(entries))
        use_multiple_choice = len(entries) >= 4
        quiz_data = []
        for entry in chosen:
            prompt_kind = random.choice(("meaning_bn", "definition"))
            prompt_label = (
                "বাংলা অর্থ থেকে শব্দ লিখুন/বাছুন"
                if prompt_kind == "meaning_bn"
                else "English definition থেকে শব্দ লিখুন/বাছুন"
            )
            prompt = getattr(entry, prompt_kind)
            options = []
            if use_multiple_choice:
                distractors = random.sample(
                    [item for item in entries if item.pk != entry.pk],
                    3,
                )
                options = distractors + [entry]
                random.shuffle(options)
            quiz_data.append(
                {
                    "prompt_label": prompt_label,
                    "prompt": prompt,
                    "correct_id": entry.pk,
                    "input_kind": "choice" if use_multiple_choice else "text",
                    "option_ids": [option.pk for option in options],
                }
            )
            questions.append(
                {
                    "prompt_label": prompt_label,
                    "prompt": prompt,
                    "input_kind": "choice" if use_multiple_choice else "text",
                    "options": options,
                }
            )
        request.session["reading_vocabulary_quiz"] = quiz_data
    else:
        request.session.pop("reading_vocabulary_quiz", None)
    return render(
        request,
        "reading/vocabulary_quiz.html",
        {
            "questions": questions,
            "can_start": can_start,
            "saved_count": len(entries),
            "question_count": len(questions),
            "submitted": False,
        },
    )
