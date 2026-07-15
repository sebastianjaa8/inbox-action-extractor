"""Deterministic input parsing: turn a file path or raw string into plain thread text.

No LLM calls happen here. Everything in this module is pure and unit-testable.
"""

from email import message_from_string
from email.message import Message
from pathlib import Path


def load_text(source: str) -> str:
    """Load thread text from a file path (.eml or .txt) or return the string as-is
    if it isn't a path to an existing file (e.g. text piped/pasted directly)."""
    path = Path(source)
    if path.is_file():
        raw = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix.lower() == ".eml":
            return _extract_eml_body(raw)
        return raw
    return source


def _extract_eml_body(raw: str) -> str:
    """Pull the plain-text body out of a raw .eml message, including basic headers
    (From/To/Subject/Date) that give the LLM useful context."""
    msg: Message = message_from_string(raw)

    header_lines = []
    for header in ("From", "To", "Subject", "Date"):
        value = msg.get(header)
        if value:
            header_lines.append(f"{header}: {value}")

    body = _get_plain_body(msg)
    parts = header_lines + ([""] if header_lines else []) + [body]
    return "\n".join(parts).strip()


def _get_plain_body(msg: Message) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and not part.get_filename():
                payload = part.get_payload(decode=True)
                if payload is not None:
                    charset = part.get_content_charset() or "utf-8"
                    return payload.decode(charset, errors="replace")
        return ""
    payload = msg.get_payload(decode=True)
    if payload is None:
        return msg.get_payload() or ""
    charset = msg.get_content_charset() or "utf-8"
    return payload.decode(charset, errors="replace")
