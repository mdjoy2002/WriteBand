import random

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from learning.models import ActivityType, FavoriteQuestion
from learning.services import record_study_activity

from .forms import WritingResponseForm
from .models import (
    TASK_GROUPS,
    WritingExamAttempt,
    WritingPracticeSubmission,
    WritingPrompt,
    WritingResponse,
)


@login_required
def index(request):
    prompts = list(WritingPrompt.objects.filter(is_active=True))
    prompts_by_category = {}
    for prompt in prompts:
        prompts_by_category.setdefault(prompt.category, []).append(prompt)

    groups = []
    for key, title, description, categories in TASK_GROUPS:
        groups.append(
            {
                "key": key,
                "title": title,
                "description": description,
                "categories": [
                    {
                        "slug": category,
                        "title": label,
                        "prompts": prompts_by_category.get(category, []),
                    }
                    for category, label in categories
                ],
            }
        )

    return render(request, "practice/index.html", {"groups": groups})


@login_required
def prompt_detail(request, slug):
    prompt = get_object_or_404(WritingPrompt, slug=slug, is_active=True)
    saved_response = None
    if request.user.is_authenticated:
        saved_response = WritingResponse.objects.filter(
            user=request.user,
            prompt=prompt,
        ).first()

    form = WritingResponseForm(
        request.POST or None,
        instance=saved_response,
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            response = form.save(commit=False)
            response.user = request.user
            response.prompt = prompt
            response.save()
            if response.response_text.strip():
                WritingPracticeSubmission.objects.create(
                    user=request.user,
                    prompt=prompt,
                    response_text=response.response_text,
                )
            record_study_activity(request.user, ActivityType.WRITING)
        messages.success(request, "Your writing has been saved.")
        return redirect("practice:prompt_detail", slug=prompt.slug)

    return render(
        request,
        "practice/prompt_detail.html",
        {
            "prompt": prompt,
            "form": form,
            "saved_response": saved_response,
            "is_favorite": (
                request.user.is_authenticated
                and FavoriteQuestion.objects.filter(
                    user=request.user,
                    prompt=prompt,
                ).exists()
            ),
            "min_words": 250 if prompt.category.startswith("task_") else 150,
        },
    )


@login_required
def model_answer(request, slug):
    prompt = get_object_or_404(WritingPrompt, slug=slug, is_active=True)
    is_favorite = (
        request.user.is_authenticated
        and FavoriteQuestion.objects.filter(user=request.user, prompt=prompt).exists()
    )
    return render(
        request,
        "practice/model_answer.html",
        {"prompt": prompt, "is_favorite": is_favorite},
    )


@login_required
def exam_index(request):
    attempts = WritingExamAttempt.objects.filter(user=request.user)[:5]
    return render(request, "practice/exam_index.html", {"attempts": attempts})


@login_required
@require_POST
def start_exam(request):
    task1_categories = [
        category
        for group_key, _, _, categories in TASK_GROUPS
        if group_key in ("academic_task_1", "general_task_1")
        for category, _ in categories
    ]
    task1_prompts = list(
        WritingPrompt.objects.filter(is_active=True, category__in=task1_categories)
    )
    task2_prompts = list(
        WritingPrompt.objects.filter(is_active=True, category__startswith="task_2_")
    )
    if not task1_prompts or not task2_prompts:
        messages.error(request, "A Task 1 and Task 2 prompt are required before an exam can start.")
        return redirect("practice:exam_index")

    attempt = WritingExamAttempt.objects.create(
        user=request.user,
        task1_prompt=random.choice(task1_prompts),
        task2_prompt=random.choice(task2_prompts),
    )
    return redirect("practice:exam_session", pk=attempt.pk)


def _auto_submit(attempt):
    attempt.submitted_at = attempt.deadline_at
    attempt.auto_submitted = True
    with transaction.atomic():
        attempt.save(
            update_fields=[
                "task1_response",
                "task2_response",
                "submitted_at",
                "auto_submitted",
                "updated_at",
            ]
        )
        record_study_activity(attempt.user, ActivityType.EXAM)


@login_required
def exam_session(request, pk):
    attempt = get_object_or_404(WritingExamAttempt, pk=pk, user=request.user)
    if attempt.submitted_at:
        return redirect("practice:exam_attempt_detail", pk=attempt.pk)
    if timezone.now() >= attempt.deadline_at:
        _auto_submit(attempt)
        return redirect("practice:exam_attempt_detail", pk=attempt.pk)
    return render(request, "practice/exam_session.html", {"attempt": attempt})


@login_required
@require_POST
def exam_autosave(request, pk):
    with transaction.atomic():
        attempt = get_object_or_404(
            WritingExamAttempt.objects.select_for_update(),
            pk=pk,
            user=request.user,
        )
        if attempt.submitted_at:
            return JsonResponse({"status": "submitted"}, status=409)

        attempt.task1_response = request.POST.get("task1_response", "")
        attempt.task2_response = request.POST.get("task2_response", "")
        if timezone.now() >= attempt.deadline_at:
            _auto_submit(attempt)
            return JsonResponse({"status": "submitted"}, status=409)

        attempt.save(update_fields=["task1_response", "task2_response", "updated_at"])
    return JsonResponse({"status": "saved", "saved_at": attempt.updated_at.isoformat()})


@login_required
@require_POST
def exam_submit(request, pk):
    with transaction.atomic():
        attempt = get_object_or_404(
            WritingExamAttempt.objects.select_for_update(),
            pk=pk,
            user=request.user,
        )
        if not attempt.submitted_at:
            attempt.task1_response = request.POST.get("task1_response", "")
            attempt.task2_response = request.POST.get("task2_response", "")
            time_expired = timezone.now() >= attempt.deadline_at
            attempt.auto_submitted = time_expired or request.POST.get("auto_submitted") == "1"
            attempt.submitted_at = attempt.deadline_at if time_expired else timezone.now()
            attempt.save(
                update_fields=[
                    "task1_response",
                    "task2_response",
                    "auto_submitted",
                    "submitted_at",
                    "updated_at",
                ]
            )
            record_study_activity(attempt.user, ActivityType.EXAM)
    return redirect("practice:exam_attempt_detail", pk=attempt.pk)


@login_required
def exam_history(request):
    attempts = WritingExamAttempt.objects.filter(user=request.user).select_related(
        "task1_prompt",
        "task2_prompt",
    )
    return render(request, "practice/exam_history.html", {"attempts": attempts})


@login_required
def exam_attempt_detail(request, pk):
    attempt = get_object_or_404(
        WritingExamAttempt.objects.select_related("task1_prompt", "task2_prompt"),
        pk=pk,
        user=request.user,
        submitted_at__isnull=False,
    )
    return render(request, "practice/exam_attempt_detail.html", {"attempt": attempt})
