import pytest

from inbox_action_extractor.llm import build_prompt, parse_response, resolve_provider


def test_build_prompt_includes_thread_text():
    prompt = build_prompt("Can you send the report by Friday?")
    assert "Can you send the report by Friday?" in prompt


def test_parse_response_valid_json_array():
    raw = '[{"description": "Send report", "owner": "Alice", "deadline": "Friday"}]'
    items = parse_response(raw)
    assert len(items) == 1
    assert items[0].description == "Send report"
    assert items[0].owner == "Alice"
    assert items[0].deadline == "Friday"


def test_parse_response_handles_null_owner_and_deadline():
    raw = '[{"description": "Follow up", "owner": null, "deadline": null}]'
    items = parse_response(raw)
    assert items[0].owner is None
    assert items[0].deadline is None


def test_parse_response_strips_markdown_code_fence():
    raw = '```json\n[{"description": "Send report", "owner": null, "deadline": null}]\n```'
    items = parse_response(raw)
    assert len(items) == 1
    assert items[0].description == "Send report"


def test_parse_response_empty_array():
    assert parse_response("[]") == []


def test_parse_response_rejects_non_json():
    with pytest.raises(ValueError):
        parse_response("sorry, I cannot do that")


def test_parse_response_rejects_json_object_not_list():
    with pytest.raises(ValueError):
        parse_response('{"description": "not a list"}')


def test_resolve_provider_prefers_explicit_arg(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert resolve_provider("openai") == "openai"


def test_resolve_provider_uses_env_var(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    assert resolve_provider() == "openai"


def test_resolve_provider_auto_picks_anthropic_over_openai(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    monkeypatch.setenv("OPENAI_API_KEY", "y")
    assert resolve_provider() == "anthropic"


def test_resolve_provider_raises_when_nothing_configured(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        resolve_provider()
