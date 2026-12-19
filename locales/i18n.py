"""Simple JSON-backed i18n helper for user-facing strings."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_LOCALES_DIR = Path(__file__).resolve().parent
_CURRENT_LOCALE = "en"


def get_locale() -> str:
    """Return the active locale code."""
    return _CURRENT_LOCALE


def set_locale(locale: str) -> None:
    """Set the active locale code."""
    global _CURRENT_LOCALE
    _CURRENT_LOCALE = locale or "en"


@lru_cache(maxsize=8)
def _load_messages(locale: str) -> dict[str, str]:
    path = _LOCALES_DIR / locale / "messages.json"
    if not path.exists():
        path = _LOCALES_DIR / "en" / "messages.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return {str(k): str(v) for k, v in data.items()}


def t(key: str, locale: str | None = None, **kwargs: Any) -> str:
    """Translate a message key into the active (or specified) locale."""
    active = locale or _CURRENT_LOCALE
    messages = _load_messages(active)
    if key not in messages and active != "en":
        messages = _load_messages("en")
    template = messages.get(key, key)
    if kwargs:
        try:
            return template.format(**kwargs)
        except KeyError:
            return template
    return template
