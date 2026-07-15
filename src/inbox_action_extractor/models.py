"""Data model for a single extracted action item."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ActionItem:
    description: str
    owner: Optional[str] = None
    deadline: Optional[str] = None

    @staticmethod
    def from_dict(raw: dict) -> "ActionItem":
        """Build an ActionItem from a loosely-typed dict (e.g. parsed LLM JSON)."""
        description = str(raw.get("description", "")).strip()
        owner = raw.get("owner") or None
        deadline = raw.get("deadline") or None
        if owner is not None:
            owner = str(owner).strip() or None
        if deadline is not None:
            deadline = str(deadline).strip() or None
        return ActionItem(description=description, owner=owner, deadline=deadline)
