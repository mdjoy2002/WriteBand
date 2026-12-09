from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, render

from config.ai_providers import configured_providers
from learning.models import ActivityType
from learning.services import record_study_activity
from practice.models import WritingPrompt, WritingResponse

from .ai_service import EvaluationError, evaluate_writing
from .forms import WritingEvaluationForm
from .models import WritingEvaluation


@login_required
def index(request):
    initial = {}
    if request.method == "GET" and request.GET.get("prompt"):
        prompt = get_object_or_404(
            WritingPrompt,
            slug=request.GET["prompt"],
            is_active=True,
        )
        initial["prompt"] = prompt
        saved_response = WritingResponse.objects.filter(
            user=request.user,
            prompt=prompt,
        ).first()
        if saved_response:
            initial["response_text"] = saved_response.response_text

    form = WritingEvaluationForm(
        request.POST if request.method == "POST" else None,
        initial=initial,
    )
    report = None
    report_prompt = None
    error = None
    if request.method == "POST" and form.is_valid():
        report_prompt = form.cleaned_data["prompt"]
        response_text = form.cleaned_data["response_text"]
        try:
            report = evaluate_writing(report_prompt, response_text)
        except EvaluationError as exc:
            error = str(exc)
        else:
            with transaction.atomic():
                WritingEvaluation.objects.create(
                    user=request.user,
                    prompt=report_prompt,
                    overall_band=report["overall_estimated_band"],
                    report=report,
                )
                record_study_activity(request.user, ActivityType.EVALUATION)
            request.session["tutor_context"] = {
                "prompt_slug": report_prompt.slug,
                "prompt_title": report_prompt.title,
                "task_type": report_prompt.get_category_display(),
                "prompt": report_prompt.prompt_text,
                "supporting_information": report_prompt.supporting_info,
                "student_response": response_text,
                "evaluation_report": report,
                "model_answer": report_prompt.model_answer,
            }
            request.session["tutor_messages"] = []

    return render(
        request,
        "evaluation/index.html",
        {
            "form": form,
            "report": report,
            "report_prompt": report_prompt,
            "error": error,
            "is_configured": bool(configured_providers()),
        },
    )
