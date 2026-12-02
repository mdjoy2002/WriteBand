import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from config.ai_providers import configured_providers
from practice.models import WritingPrompt, WritingResponse

from .ai_tutor import PROVIDER_LABELS, TutorError, answer_student
from .forms import TutorMessageForm


MAX_CHAT_TURNS = 8
MAX_CONTEXT_HISTORY = 2


def session_history(session):
    stored_history = session.get("tutor_messages", [])
    if not isinstance(stored_history, list):
        return []
    return [
        {
            "question": turn["question"],
            "answer": turn["answer"],
            "provider_label": (
                turn.get("provider_label", "")
                if isinstance(turn.get("provider_label", ""), str)
                else ""
            ),
        }
        for turn in stored_history
        if isinstance(turn, dict)
        and isinstance(turn.get("question"), str)
        and isinstance(turn.get("answer"), str)
    ][-MAX_CHAT_TURNS:]


def _prompt_context(request, prompt):
    saved_response = WritingResponse.objects.filter(
        user=request.user,
        prompt=prompt,
    ).first()
    return {
        "prompt_slug": prompt.slug,
        "prompt_title": prompt.title,
        "task_type": prompt.get_category_display(),
        "prompt": prompt.prompt_text,
        "supporting_information": prompt.supporting_info,
        "student_response": saved_response.response_text if saved_response else "",
        "evaluation_report": None,
        "model_answer": prompt.model_answer,
    }


@require_http_methods(["GET", "POST"])
def widget_api(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {
                "authenticated": False,
                "login_url": reverse("accounts:login"),
            },
            status=401,
        )

    if request.method == "GET":
        return JsonResponse(
            {
                "authenticated": True,
                "configured": bool(configured_providers()),
                "turns": session_history(request.session),
            }
        )

    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid request data."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"error": "Invalid request data."}, status=400)

    if payload.get("action") == "clear":
        request.session["tutor_messages"] = []
        return JsonResponse({"turns": []})

    message = payload.get("message")
    if not isinstance(message, str):
        return JsonResponse(
            {"error": "Enter a question before sending."},
            status=400,
        )

    form = TutorMessageForm({"message": message})
    if not form.is_valid():
        errors = [
            str(error)
            for field_errors in form.errors.values()
            for error in field_errors
        ]
        return JsonResponse({"error": " ".join(errors)}, status=400)

    history = session_history(request.session)
    context = request.session.get("tutor_context", {})
    if not isinstance(context, dict):
        context = {}
    try:
        answer, provider = answer_student(
            form.cleaned_data["message"],
            context,
            history[-MAX_CONTEXT_HISTORY:],
        )
    except TutorError as exc:
        return JsonResponse({"error": str(exc)}, status=502)

    turn = {
        "question": form.cleaned_data["message"],
        "answer": answer,
        "provider_label": PROVIDER_LABELS[provider],
    }
    request.session["tutor_messages"] = (history + [turn])[-MAX_CHAT_TURNS:]
    return JsonResponse(
        {
            "turn": turn,
            "turns": request.session["tutor_messages"],
        }
    )


@login_required
def index(request):
    if request.method == "GET" and request.GET.get("prompt"):
        prompt = get_object_or_404(
            WritingPrompt,
            slug=request.GET["prompt"],
            is_active=True,
        )
        context = _prompt_context(request, prompt)
        if context != request.session.get("tutor_context"):
            request.session["tutor_messages"] = []
        request.session["tutor_context"] = context

    form = TutorMessageForm(request.POST if request.method == "POST" else None)
    error = None
    if request.method == "POST":
        if request.POST.get("action") == "clear":
            request.session["tutor_messages"] = []
            return redirect("chatbot:index")
        if form.is_valid():
            history = session_history(request.session)
            context = request.session.get("tutor_context", {})
            if not isinstance(context, dict):
                context = {}
            try:
                answer, provider = answer_student(
                    form.cleaned_data["message"],
                    context,
                    history[-MAX_CONTEXT_HISTORY:],
                )
            except TutorError as exc:
                error = str(exc)
            else:
                request.session["tutor_messages"] = (
                    history
                    + [
                        {
                            "question": form.cleaned_data["message"],
                            "answer": answer,
                            "provider_label": PROVIDER_LABELS[provider],
                        }
                    ]
                )[-MAX_CHAT_TURNS:]
                return redirect("chatbot:index")

    context = request.session.get("tutor_context", {})
    if not isinstance(context, dict):
        context = {}
    providers = configured_providers()
    return render(
        request,
        "chatbot/index.html",
        {
            "form": form,
            "error": error,
            "context": context,
            "turns": session_history(request.session),
            "is_configured": bool(providers),
            "configured_providers": [
                PROVIDER_LABELS[provider] for provider in providers
            ],
        },
    )
