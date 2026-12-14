"""Modele danych aplikacji."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Note:
    """Notatka zapisana w bazie. Daty są w formacie ISO 8601 (UTC)."""

    id: int
    title: str
    content: str
    created_at: str
    updated_at: str
