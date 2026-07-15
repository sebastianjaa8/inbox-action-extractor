"""Deterministic output formatting: ActionItem list -> Markdown / CSV.

No LLM calls happen here. Everything in this module is pure and unit-testable.
"""

import csv
import io
from typing import Iterable, List

from .models import ActionItem

_DASH = "n/a"  # placeholder for an unstated owner/deadline


def to_markdown(items: Iterable[ActionItem]) -> str:
    items = list(items)
    if not items:
        return "No action items found.\n"

    lines = [
        "| # | Action | Owner | Deadline |",
        "|---|--------|-------|----------|",
    ]
    for i, item in enumerate(items, start=1):
        owner = item.owner or _DASH
        deadline = item.deadline or _DASH
        description = item.description.replace("|", "\\|")
        lines.append(f"| {i} | {description} | {owner} | {deadline} |")
    lines.append("")
    return "\n".join(lines)


def to_csv(items: Iterable[ActionItem]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["description", "owner", "deadline"])
    for item in items:
        writer.writerow([item.description, item.owner or "", item.deadline or ""])
    return buffer.getvalue()


def write_outputs(items: List[ActionItem], markdown_path: str, csv_path: str) -> None:
    with open(markdown_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(items))
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        f.write(to_csv(items))
