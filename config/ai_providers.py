"""Shared text-generation client for configured AI providers."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings

from .gemini import GeminiError, generate_gemini_text


PROVIDER_ORDER = ("gemini", "openrouter", "groq")
PROVIDERS = {
    "gemini": {
        "label": "Gemini",
        "api_key_setting": "GEMINI_API_KEY",
        "model_setting": "GEMINI_MODEL",
    },
    "groq": {
        "label": "Groq",
        "api_key_setting": "GROQ_API_KEY",
        "model_setting": "GROQ_MODEL",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "token_limit_field": "max_completion_tokens",
    },
    "openrouter": {
        "label": "OpenRouter",
        "api_key_setting": "OPENROUTER_API_KEY",
        "model_setting": "OPENROUTER_MODEL",
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "token_limit_field": "max_tokens",
    },
}


class AIProviderError(Exception):
    """Raised when a configured AI provider cannot return an answer."""


def configured_providers():
    return tuple(
        provider
        for provider in PROVIDER_ORDER
        if getattr(settings, PROVIDERS[provider]["api_key_setting"]).strip()
    )


def _error_message(provider, status_code):
    label = PROVIDERS[provider]["label"]
    if status_code in {401, 403}:
        return f"{label} rejected its API key. Check its key in .env."
    if status_code == 402:
        return f"{label} requires an available balance or payment method."
    if status_code == 429:
        return f"{label} rate limit or quota was reached."
    if status_code >= 500:
        return f"{label} is temporarily unavailable (HTTP {status_code})."
    return f"{label} returned an HTTP {status_code} error."


def _extract_completion_text(response_data, provider):
    label = PROVIDERS[provider]["label"]
    if not isinstance(response_data, dict):
        raise AIProviderError(f"{label} returned an invalid response.")
    choices = response_data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise AIProviderError(f"{label} returned no answer.")
    choice = choices[0]
    message = choice.get("message") if isinstance(choice, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list):
        text = "".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and isinstance(part.get("text"), str)
        )
    else:
        text = content if isinstance(content, str) else ""
    if not text.strip():
        raise AIProviderError(f"{label} returned an empty answer.")
    return text.strip()


def generate_provider_text(
    provider,
    system_instruction,
    user_content,
    *,
    max_output_tokens=1200,
    timeout_seconds=90,
    response_schema=None,
    json_mode=False,
):
    provider_config = PROVIDERS.get(provider)
    if provider_config is None:
        raise AIProviderError("The selected AI provider is not supported.")

    label = provider_config["label"]
    api_key = getattr(settings, provider_config["api_key_setting"]).strip()
    if not api_key:
        raise AIProviderError(f"{label} is not configured. Add its API key to .env.")
    model = getattr(settings, provider_config["model_setting"]).strip()
    if not model:
        raise AIProviderError(f"{label} is not configured with a model in .env.")

    if provider == "gemini":
        try:
            return generate_gemini_text(
                system_instruction,
                user_content,
                response_schema=response_schema,
                json_mode=json_mode,
                max_output_tokens=max_output_tokens,
                timeout_seconds=timeout_seconds,
            )
        except GeminiError as exc:
            raise AIProviderError(str(exc)) from exc

    request_data = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_content},
        ],
        provider_config["token_limit_field"]: max_output_tokens,
    }
    if json_mode:
        request_data["response_format"] = {"type": "json_object"}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if provider == "openrouter":
        headers.update(
            {
                "HTTP-Referer": settings.OPENROUTER_HTTP_REFERER,
                "X-Title": settings.OPENROUTER_APP_NAME,
            }
        )

    request = Request(
        provider_config["url"],
        data=json.dumps(request_data).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise AIProviderError(_error_message(provider, exc.code)) from exc
    except TimeoutError as exc:
        raise AIProviderError(
            f"{label} did not respond within {timeout_seconds} seconds."
        ) from exc
    except URLError as exc:
        raise AIProviderError(
            f"Could not connect to {label}. Check your internet connection."
        ) from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AIProviderError(f"{label} returned an unreadable response.") from exc
    return _extract_completion_text(response_data, provider)
