"""LLM boundary: prompt building and response parsing are deterministic and
unit-tested. The actual network call (call_llm) is the one impure edge and is
mocked in tests, never hit for real.

Provider is swappable: set LLM_PROVIDER=anthropic|openai, or let it auto-pick
based on whichever API key is present in the environment.
"""

import json
import os
from typing import List, Optional

from .models import ActionItem

SYSTEM_PROMPT = (
    "You extract action items from email or chat threads. Read the text and "
    "return ONLY a JSON array (no prose, no markdown fences). Each element is "
    "an object with keys: description (string, required), owner (string or "
    "null if no one is clearly assigned), deadline (string or null if none is "
    "stated, keep the wording used in the text). Skip anything that is not a "
    "concrete action someone needs to take. Return [] if there are none."
)


def build_prompt(thread_text: str) -> str:
    """Build the user-turn prompt sent to the model. Pure function, no I/O."""
    return f"Thread:\n\n{thread_text.strip()}\n\nReturn the JSON array now."


def parse_response(raw_response: str) -> List[ActionItem]:
    """Parse a raw LLM text response into ActionItems. Tolerant of markdown
    code fences some models wrap JSON in. Raises ValueError on unparseable input."""
    text = raw_response.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"LLM response was not valid JSON: {exc}") from exc

    if not isinstance(data, list):
        raise ValueError("LLM response JSON was not a list")

    return [ActionItem.from_dict(entry) for entry in data if isinstance(entry, dict)]


def resolve_provider(explicit: Optional[str] = None) -> str:
    """Decide which provider to use: explicit arg > LLM_PROVIDER env var >
    auto-pick from whichever API key is present. Raises RuntimeError if none
    can be determined."""
    if explicit:
        return explicit
    env_provider = os.environ.get("LLM_PROVIDER")
    if env_provider:
        return env_provider
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    raise RuntimeError(
        "No LLM provider configured. Set ANTHROPIC_API_KEY or OPENAI_API_KEY "
        "in your environment, or set LLM_PROVIDER explicitly."
    )


def call_llm(thread_text: str, provider: Optional[str] = None) -> str:
    """Call the resolved provider and return its raw text response. This is the
    one impure function in the module; tests stub it out."""
    resolved = resolve_provider(provider)
    prompt = build_prompt(thread_text)

    if resolved == "anthropic":
        return _call_anthropic(prompt)
    if resolved == "openai":
        return _call_openai(prompt)
    raise RuntimeError(f"Unknown LLM provider: {resolved!r} (expected 'anthropic' or 'openai')")


def _call_anthropic(prompt: str) -> str:
    import anthropic  # imported lazily so the package is only required at call time

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=os.environ.get("ANTHROPIC_MODEL", "claude-3-5-haiku-latest"),
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(block.text for block in response.content if hasattr(block, "text"))


def extract_action_items(thread_text: str, provider: Optional[str] = None) -> List[ActionItem]:
    """Full extraction: call the LLM, then parse its response into ActionItems."""
    raw_response = call_llm(thread_text, provider)
    return parse_response(raw_response)


def _call_openai(prompt: str) -> str:
    from openai import OpenAI  # imported lazily so the package is only required at call time

    client = OpenAI()
    response = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content or ""
