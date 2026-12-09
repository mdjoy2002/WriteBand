import json

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from config.ai_providers import configured_providers
from practice.models import WritingPrompt, WritingResponse

from .ai_tutor import PROVIDER_LABELS, TutorError, answer_student
from .forms import TutorMessageForm
from .models import TutorConversation, TutorTurn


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


def _session_context(request):
    context = request.session.get("tutor_context", {})
    return context if isinstance(context, dict) else {}


def _conversation_turns(conversation):
    if conversation is None:
        return []
    return list(
        conversation.turns.values(
            "question",
            "answer",
            "provider_label",
        )
    )


def _active_conversation(request):
    conversation_id = request.session.get("tutor_conversation_id")
    if not conversation_id:
        return None
    conversation = TutorConversation.objects.filter(
        pk=conversation_id,
        user=request.user,
    ).first()
    if conversation is None or conversation.context != _session_context(request):
        request.session.pop("tutor_conversation_id", None)
        return None
    return conversation


def _ensure_active_conversation(request):
    conversation = _active_conversation(request)
    if conversation is not None:
        return conversation

    legacy_turns = session_history(request.session)
    if not legacy_turns:
        return None

    context = _session_context(request)
    conversation = TutorConversation.objects.create(
        user=request.user,
        title=legacy_turns[0]["question"][:200],
        context=context,
    )
    TutorTurn.objects.bulk_create(
        [
            TutorTurn(
                conversation=conversation,
                question=turn["question"],
                answer=turn["answer"],
                provider_label=turn["provider_label"],
            )
            for turn in legacy_turns
        ]
    )
    request.session["tutor_conversation_id"] = conversation.pk
    return conversation


def _save_turn(request, conversation, context, turn):
    with transaction.atomic():
        if conversation is None:
            conversation = TutorConversation.objects.create(
                user=request.user,
                title=turn["question"][:200],
                context=context,
            )
        TutorTurn.objects.create(
            conversation=conversation,
            question=turn["question"],
            answer=turn["answer"],
            provider_label=turn["provider_label"],
        )
        conversation.save(update_fields=["updated_at"])
    request.session["tutor_conversation_id"] = conversation.pk
    return conversation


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
        conversation = _ensure_active_conversation(request)
        return JsonResponse(
            {
                "authenticated": True,
                "configured": bool(configured_providers()),
                "turns": (
                    _conversation_turns(conversation)
                    if conversation
                    else session_history(request.session)
                ),
            }
        )

    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid request data."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"error": "Invalid request data."}, status=400)

    if payload.get("action") == "clear":
        _ensure_active_conversation(request)
        request.session["tutor_messages"] = []
        request.session.pop("tutor_conversation_id", None)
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

    conversation = _ensure_active_conversation(request)
    history = (
        _conversation_turns(conversation)
        if conversation
        else session_history(request.session)
    )
    context = _session_context(request)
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
    conversation = _save_turn(request, conversation, context, turn)
    request.session["tutor_messages"] = (history + [turn])[-MAX_CHAT_TURNS:]
    return JsonResponse(
        {
            "turn": turn,
            "turns": _conversation_turns(conversation),
        }
    )


@login_required
def index(request):
    conversation = _ensure_active_conversation(request)
    if request.method == "GET" and request.GET.get("conversation"):
        conversation = get_object_or_404(
            TutorConversation,
            pk=request.GET["conversation"],
            user=request.user,
        )
        request.session["tutor_context"] = conversation.context
        request.session["tutor_conversation_id"] = conversation.pk
        request.session["tutor_messages"] = _conversation_turns(conversation)[
            -MAX_CHAT_TURNS:
        ]
    elif request.method == "GET" and request.GET.get("new"):
        request.session["tutor_messages"] = []
        request.session.pop("tutor_conversation_id", None)
        conversation = None
    elif request.method == "GET" and request.GET.get("prompt"):
        prompt = get_object_or_404(
            WritingPrompt,
            slug=request.GET["prompt"],
            is_active=True,
        )
        context = _prompt_context(request, prompt)
        if context != _session_context(request):
            request.session["tutor_messages"] = []
            request.session.pop("tutor_conversation_id", None)
            conversation = None
        request.session["tutor_context"] = context

    form = TutorMessageForm(request.POST if request.method == "POST" else None)
    error = None
    if request.method == "POST":
        if request.POST.get("action") == "clear":
            request.session["tutor_messages"] = []
            request.session.pop("tutor_conversation_id", None)
            return redirect("chatbot:index")
        if form.is_valid():
            conversation = _active_conversation(request)
            history = (
                _conversation_turns(conversation)
                if conversation
                else session_history(request.session)
            )
            context = _session_context(request)
            try:
                answer, provider = answer_student(
                    form.cleaned_data["message"],
                    context,
                    history[-MAX_CONTEXT_HISTORY:],
                )
            except TutorError as exc:
                error = str(exc)
            else:
                turn = {
                    "question": form.cleaned_data["message"],
                    "answer": answer,
                    "provider_label": PROVIDER_LABELS[provider],
                }
                conversation = _save_turn(request, conversation, context, turn)
                request.session["tutor_messages"] = (history + [turn])[
                    -MAX_CHAT_TURNS:
                ]
                return redirect("chatbot:index")

    conversation = _active_conversation(request)
    context = _session_context(request)
    providers = configured_providers()
    return render(
        request,
        "chatbot/index.html",
        {
            "form": form,
            "error": error,
            "context": context,
            "turns": (
                _conversation_turns(conversation)
                if conversation
                else session_history(request.session)
            ),
            "conversations": TutorConversation.objects.filter(
                user=request.user
            ).order_by("-updated_at", "-pk")[:12],
            "active_conversation_id": (
                conversation.pk if conversation else None
            ),
            "is_configured": bool(providers),
            "configured_providers": [
                PROVIDER_LABELS[provider] for provider in providers
            ],
        },
    )
