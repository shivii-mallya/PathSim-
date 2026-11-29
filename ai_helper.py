"""Reusable Gemini structured JSON helper with schema validation and sample fallback."""

from __future__ import annotations

import copy
import json
import os
from typing import Any

from dotenv import load_dotenv

DEFAULT_MODEL = "gemini-2.5-flash"
PLACEHOLDER_API_KEYS = {
    "",
    "your_gemini_api_key_here",
    "your-api-key-here",
    "replace_me",
}


def _get_api_key() -> str:
    """Load environment variables from .env and return the Gemini API key."""
    load_dotenv()
    return os.getenv("GEMINI_API_KEY", "").strip()


def is_api_key_configured() -> bool:
    """Return True if a non-placeholder GEMINI_API_KEY is available."""
    api_key = _get_api_key()
    return api_key not in PLACEHOLDER_API_KEYS


def _sanitize_error_message(message: str, api_key: str) -> str:
    """Ensure secret API keys are never exposed in error messages."""
    if api_key and api_key in message:
        return message.replace(api_key, "[REDACTED]")
    return message


def _validate_against_schema(data: Any, schema: dict[str, Any], path: str = "root") -> tuple[bool, str | None]:
    """Validate parsed JSON data against a simple JSON/OpenAPI-style schema dict."""
    if not isinstance(schema, dict):
        return False, f"Invalid schema definition at '{path}'."

    expected_type = str(schema.get("type", "")).upper()

    if expected_type == "OBJECT":
        if not isinstance(data, dict):
            return False, f"Expected object at '{path}', got {type(data).__name__}."

        required_keys = schema.get("required", [])
        for key in required_keys:
            if key not in data or data[key] is None:
                return False, f"Missing required key '{key}' at '{path}'."

        properties = schema.get("properties", {})
        for key, prop_schema in properties.items():
            if key in data:
                is_valid, error = _validate_against_schema(
                    data[key],
                    prop_schema,
                    path=f"{path}.{key}",
                )
                if not is_valid:
                    return False, error

        return True, None

    if expected_type == "ARRAY":
        if not isinstance(data, list):
            return False, f"Expected array at '{path}', got {type(data).__name__}."

        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(data):
                is_valid, error = _validate_against_schema(
                    item,
                    item_schema,
                    path=f"{path}[{index}]",
                )
                if not is_valid:
                    return False, error

        return True, None

    if expected_type == "STRING":
        if not isinstance(data, str):
            return False, f"Expected string at '{path}', got {type(data).__name__}."
        return True, None

    if expected_type == "INTEGER":
        if not isinstance(data, int) or isinstance(data, bool):
            return False, f"Expected integer at '{path}', got {type(data).__name__}."
        return True, None

    if expected_type == "NUMBER":
        if not isinstance(data, (int, float)) or isinstance(data, bool):
            return False, f"Expected number at '{path}', got {type(data).__name__}."
        return True, None

    if expected_type == "BOOLEAN":
        if not isinstance(data, bool):
            return False, f"Expected boolean at '{path}', got {type(data).__name__}."
        return True, None

    return True, None


def _build_default_fallback(schema: dict[str, Any]) -> Any:
    """Build a minimal clearly labelled fallback value when no custom fallback is given."""
    expected_type = str(schema.get("type", "OBJECT")).upper()

    if expected_type == "OBJECT":
        result: dict[str, Any] = {}
        properties = schema.get("properties", {})
        for key, prop_schema in properties.items():
            result[key] = _build_default_fallback(prop_schema)
        return result
    if expected_type == "ARRAY":
        item_schema = schema.get("items", {"type": "STRING"})
        return [_build_default_fallback(item_schema)]
    if expected_type == "STRING":
        return "Sample placeholder value (fallback demo)"
    if expected_type == "INTEGER":
        return 0
    if expected_type == "NUMBER":
        return 0.0
    if expected_type == "BOOLEAN":
        return False
    return None


def _make_fallback_result(
    sample_fallback: Any,
    expected_schema: dict[str, Any],
    error_message: str,
) -> dict[str, Any]:
    """Build a standardized, clearly labelled sample fallback response."""
    fallback_data = (
        copy.deepcopy(sample_fallback)
        if sample_fallback is not None
        else _build_default_fallback(expected_schema)
    )
    return {
        "ok": False,
        "source": "sample_fallback",
        "label": "Sample / Demo Fallback (Not AI-generated)",
        "data": fallback_data,
        "error": error_message,
    }


def generate_structured_json(
    prompt: str,
    expected_schema: dict[str, Any],
    sample_fallback: Any = None,
    model: str | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """Call Gemini with structured JSON output, validate the result, or return a sample fallback.

    Args:
        prompt: Instruction sent to Gemini.
        expected_schema: OpenAPI/JSON-schema-style dict describing the required JSON output.
        sample_fallback: Sample data returned if the API call or validation fails.
        model: Optional Gemini model override (defaults to GEMINI_MODEL in .env or gemini-2.5-flash).
        timeout_seconds: Request timeout in seconds.

    Returns:
        A dictionary with keys:
        - ok (bool): True when Gemini returned valid schema-compliant JSON.
        - source (str): "gemini" or "sample_fallback".
        - label (str): Human-readable badge indicating AI vs sample fallback.
        - data (Any): Parsed JSON matching expected_schema (or sample fallback data).
        - error (str | None): Plain-English reason when fallback is used.
    """
    if not prompt or not prompt.strip():
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            "Prompt was empty. Showing sample fallback output.",
        )

    api_key = _get_api_key()
    if api_key in PLACEHOLDER_API_KEYS:
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            "GEMINI_API_KEY is missing or still set to a placeholder in .env. Showing sample fallback output.",
        )

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            "google-genai package is not installed. Showing sample fallback output.",
        )

    chosen_model = model or os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    timeout_ms = max(1, int(timeout_seconds)) * 1000

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=timeout_ms),
        )
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=expected_schema,
            temperature=0.2,
        )
        response = client.models.generate_content(
            model=chosen_model,
            contents=prompt,
            config=config,
        )
    except Exception as exc:
        safe_error = _sanitize_error_message(str(exc), api_key)
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            f"Gemini API request failed: {safe_error}. Showing sample fallback output.",
        )

    raw_text = getattr(response, "text", None)
    if not raw_text or not raw_text.strip():
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            "Gemini returned an empty response. Showing sample fallback output.",
        )

    try:
        parsed_data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            f"Gemini returned invalid JSON ({exc.msg}). Showing sample fallback output.",
        )

    is_valid, validation_error = _validate_against_schema(parsed_data, expected_schema)
    if not is_valid:
        return _make_fallback_result(
            sample_fallback,
            expected_schema,
            f"Response failed schema validation: {validation_error} Showing sample fallback output.",
        )

    return {
        "ok": True,
        "source": "gemini",
        "label": "AI-generated (Gemini)",
        "data": parsed_data,
        "error": None,
    }
