"""Simple checks for ai_helper.py schema validation, error handling, and fallback."""

import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

import ai_helper

TEST_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "status": {"type": "STRING"},
        "score": {"type": "INTEGER"},
        "highlights": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["status", "score", "highlights"],
}

SAMPLE_FALLBACK = {
    "status": "sample_demo",
    "score": 0,
    "highlights": ["This is a clearly labelled sample fallback."],
}


def _make_fake_google_modules(generate_content_fn):
    """Build lightweight fake google and google.genai modules for offline testing."""
    fake_types = SimpleNamespace(
        HttpOptions=lambda **kwargs: SimpleNamespace(**kwargs),
        GenerateContentConfig=lambda **kwargs: SimpleNamespace(**kwargs),
    )
    fake_client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content_fn)
    )
    fake_genai = ModuleType("google.genai")
    fake_genai.Client = lambda **kwargs: fake_client
    fake_genai.types = fake_types

    fake_google = ModuleType("google")
    fake_google.genai = fake_genai
    return {"google": fake_google, "google.genai": fake_genai}


def run_offline_checks() -> None:
    """Verify fallback and validation behavior without requiring a live API call."""
    # 1. Missing API key triggers sample fallback
    with patch.object(ai_helper, "_get_api_key", return_value=""):
        res = ai_helper.generate_structured_json(
            prompt="Return a status.",
            expected_schema=TEST_SCHEMA,
            sample_fallback=SAMPLE_FALLBACK,
        )
        assert res["ok"] is False
        assert res["source"] == "sample_fallback"
        assert res["data"] == SAMPLE_FALLBACK

    # 2. Invalid JSON triggers sample fallback
    fake_modules = _make_fake_google_modules(
        lambda **kwargs: SimpleNamespace(text="{not valid json")
    )
    with patch.object(ai_helper, "_get_api_key", return_value="fake-test-key"), patch.dict(
        sys.modules, fake_modules
    ):
        res = ai_helper.generate_structured_json(
            prompt="Return a status.",
            expected_schema=TEST_SCHEMA,
            sample_fallback=SAMPLE_FALLBACK,
        )
        assert res["ok"] is False
        assert "invalid JSON" in res["error"]

    # 3. Missing required key triggers sample fallback
    fake_modules = _make_fake_google_modules(
        lambda **kwargs: SimpleNamespace(text='{"status": "ok"}')
    )
    with patch.object(ai_helper, "_get_api_key", return_value="fake-test-key"), patch.dict(
        sys.modules, fake_modules
    ):
        res = ai_helper.generate_structured_json(
            prompt="Return a status.",
            expected_schema=TEST_SCHEMA,
            sample_fallback=SAMPLE_FALLBACK,
        )
        assert res["ok"] is False
        assert "Missing required key" in res["error"]

    # 4. Empty response triggers sample fallback
    fake_modules = _make_fake_google_modules(
        lambda **kwargs: SimpleNamespace(text="   ")
    )
    with patch.object(ai_helper, "_get_api_key", return_value="fake-test-key"), patch.dict(
        sys.modules, fake_modules
    ):
        res = ai_helper.generate_structured_json(
            prompt="Return a status.",
            expected_schema=TEST_SCHEMA,
            sample_fallback=SAMPLE_FALLBACK,
        )
        assert res["ok"] is False
        assert "empty response" in res["error"]

    # 5. API error scrubs secret key and triggers sample fallback
    def _raise_with_key(**kwargs):
        raise RuntimeError("Network error while using fake-test-key")

    fake_modules = _make_fake_google_modules(_raise_with_key)
    with patch.object(ai_helper, "_get_api_key", return_value="fake-test-key"), patch.dict(
        sys.modules, fake_modules
    ):
        res = ai_helper.generate_structured_json(
            prompt="Return a status.",
            expected_schema=TEST_SCHEMA,
            sample_fallback=SAMPLE_FALLBACK,
        )
        assert res["ok"] is False
        assert "fake-test-key" not in res["error"]
        assert "[REDACTED]" in res["error"]

    # 6. Valid JSON matching schema succeeds
    fake_modules = _make_fake_google_modules(
        lambda **kwargs: SimpleNamespace(
            text='{"status": "ready", "score": 100, "highlights": ["Structured JSON works"]}'
        )
    )
    with patch.object(ai_helper, "_get_api_key", return_value="fake-test-key"), patch.dict(
        sys.modules, fake_modules
    ):
        res = ai_helper.generate_structured_json(
            prompt="Return a status.",
            expected_schema=TEST_SCHEMA,
            sample_fallback=SAMPLE_FALLBACK,
        )
        assert res["ok"] is True
        assert res["source"] == "gemini"
        assert res["data"]["status"] == "ready"

    print("All offline AI helper checks passed!")


def run_optional_live_check() -> None:
    """Run a live Gemini call only if GEMINI_API_KEY is configured in .env."""
    if not ai_helper.is_api_key_configured():
        print("Live check skipped: GEMINI_API_KEY is not configured in .env.")
        return

    res = ai_helper.generate_structured_json(
        prompt="Return status 'ready', score 10, and one highlight confirming structured JSON works.",
        expected_schema=TEST_SCHEMA,
        sample_fallback=SAMPLE_FALLBACK,
    )
    print(f"Live check result -> ok={res['ok']}, source={res['source']}, data={res['data']}")


if __name__ == "__main__":
    run_offline_checks()
    run_optional_live_check()
