"""Shared Google Gemini API client."""

import json
import math
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from django.conf import settings


class GeminiError(Exception):
    """Base error for Gemini requests."""


class GeminiConfigurationError(GeminiError):
    """Raised when Gemini is not configured correctly."""


class GeminiServiceError(GeminiError):
    """Raised when Gemini cannot return a usable response."""


def _error_detail(error):
    try:
        response_data = json.loads(error.read().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return ""

    error_data = (
        response_data.get("error") if isinstance(response_data, dict) else None
    )
    detail = error_data.get("message") if isinstance(error_data, dict) else None
    if not isinstance(detail, str):
        return ""
    return " ".join(detail.split())[:400]


def _read_response(request, timeout_seconds):
    for attempt in range(2):
        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code == 503 and attempt == 0:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                try:
                    retry_seconds = float(retry_after)
                    delay = (
                        min(retry_seconds, 5)
                        if math.isfinite(retry_seconds) and retry_seconds > 0
                        else 1
                    )
                except (TypeError, ValueError):
                    delay = 1
                time.sleep(delay)
                continue
            if exc.code in {401, 403}:
                message = "Gemini rejected the API key. Check GEMINI_API_KEY in .env."
            elif exc.code == 429:
                message = "Gemini's request limit or quota was reached. Please try later."
            elif exc.code == 503:
                message = (
                    "Gemini is temporarily unavailable (503). Wait a minute and try again."
                )
            else:
                message = (
                    f"Gemini returned an HTTP {exc.code} error. Please try again."
                )
            detail = _error_detail(exc)
            if detail:
                message = f"{message} Details: {detail}"
            raise GeminiServiceError(message) from exc
        except TimeoutError as exc:
            raise GeminiServiceError(
                f"Gemini did not respond within {timeout_seconds} seconds. "
                "Check your internet connection and try again."
            ) from exc
        except URLError as exc:
            raise GeminiServiceError(
                "Could not connect to Gemini. Check your internet connection and try again."
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise GeminiServiceError(
                "Gemini returned an unreadable response. Please try again."
            ) from exc
    raise GeminiServiceError("Gemini could not complete the request. Please try again.")


def _extract_text(response_data):
    if not isinstance(response_data, dict):
        raise GeminiServiceError("Gemini returned an invalid response.")
    candidates = response_data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise GeminiServiceError("Gemini did not return a response. Please try again.")

    candidate = candidates[0]
    if not isinstance(candidate, dict):
        raise GeminiServiceError("Gemini returned an invalid response.")
    if candidate.get("finishReason") in {"MAX_TOKENS", "SAFETY", "RECITATION"}:
        raise GeminiServiceError(
            "Gemini could not produce a complete response. Please try again."
        )

    content = candidate.get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    if not isinstance(parts, list):
        raise GeminiServiceError("Gemini returned an empty response.")
    text = "".join(
        part["text"]
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    )
    if not text:
        raise GeminiServiceError("Gemini returned an empty response.")
    return text


def generate_gemini_text(
    system_instruction,
    user_content,
    *,
    response_schema=None,
    json_mode=False,
    max_output_tokens=2048,
    timeout_seconds=45,
):
    api_key = settings.GEMINI_API_KEY.strip()
    if not api_key:
        raise GeminiConfigurationError(
            "Gemini is not configured. Add GEMINI_API_KEY to your local .env file "
            "and restart Django."
        )

    model = settings.GEMINI_MODEL.strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]+", model):
        raise GeminiConfigurationError(
            "GEMINI_MODEL must contain only letters, numbers, dots, underscores, "
            "or hyphens."
        )

    generation_config = {"maxOutputTokens": max_output_tokens}
    if json_mode or response_schema is not None:
        generation_config["responseMimeType"] = "application/json"
    if response_schema is not None:
        generation_config["responseSchema"] = response_schema
    request_data = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": user_content}]}],
        "generationConfig": generation_config,
    }
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{quote(model, safe='._-')}:generateContent"
    )
    request = Request(
        url,
        data=json.dumps(request_data).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )
    return _extract_text(_read_response(request, timeout_seconds))
