"""Formatowanie danych do wyświetlenia w interfejsie."""

from __future__ import annotations

from datetime import datetime


def format_timestamp(iso_timestamp: str) -> str:
    """Zamienia datę ISO 8601 (UTC) z bazy na czas lokalny, np. 2026-12-20 17:30."""
    try:
        moment = datetime.fromisoformat(iso_timestamp)
    except ValueError:
        return iso_timestamp
    return moment.astimezone().strftime("%Y-%m-%d %H:%M")
