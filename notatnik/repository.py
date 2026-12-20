"""Repozytorium notatek: jedyne miejsce w aplikacji, które wykonuje SQL na tabeli notes."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from datetime import datetime, timezone

from notatnik.database import Database
from notatnik.models import Note

MAX_TITLE_LENGTH = 200

Clock = Callable[[], datetime]

_SELECT_NOTE = "SELECT id, title, content, created_at, updated_at FROM notes"


class NoteNotFoundError(LookupError):
    """Notatka o podanym identyfikatorze nie istnieje."""

    def __init__(self, note_id: int) -> None:
        super().__init__(f"Notatka o id={note_id} nie istnieje.")
        self.note_id = note_id


class NoteValidationError(ValueError):
    """Dane notatki nie spełniają reguł walidacji; field wskazuje błędne pole (title/content)."""

    def __init__(self, message: str, field: str) -> None:
        super().__init__(message)
        self.field = field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class NoteRepository:
    def __init__(self, database: Database, clock: Clock = utc_now) -> None:
        self._database = database
        self._clock = clock

    def add(self, title: str, content: str) -> Note:
        clean_title, clean_content = _validate(title, content)
        now = self._timestamp()
        with self._database.transaction() as connection:
            cursor = connection.execute(
                "INSERT INTO notes (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (clean_title, clean_content, now, now),
            )
            note_id = int(cursor.lastrowid)
        return Note(id=note_id, title=clean_title, content=clean_content, created_at=now, updated_at=now)

    def get(self, note_id: int) -> Note:
        with self._database.connect() as connection:
            row = connection.execute(f"{_SELECT_NOTE} WHERE id = ?", (note_id,)).fetchone()
        if row is None:
            raise NoteNotFoundError(note_id)
        return _row_to_note(row)

    def list_all(self) -> list[Note]:
        with self._database.connect() as connection:
            rows = connection.execute(f"{_SELECT_NOTE} ORDER BY updated_at DESC, id DESC").fetchall()
        return [_row_to_note(row) for row in rows]

    def search(self, phrase: str) -> list[Note]:
        """Zwraca notatki, których tytuł lub treść zawiera frazę (bez względu na wielkość liter).

        Pusta fraza zwraca wszystkie notatki. Używamy instr() zamiast LIKE, więc znaki
        % i _ we frazie są traktowane dosłownie i nie wymagają escapowania.
        """
        needle = phrase.strip().casefold()
        if not needle:
            return self.list_all()
        with self._database.connect() as connection:
            rows = connection.execute(
                f"""{_SELECT_NOTE}
                WHERE instr(casefold(title), ?) > 0 OR instr(casefold(content), ?) > 0
                ORDER BY updated_at DESC, id DESC""",
                (needle, needle),
            ).fetchall()
        return [_row_to_note(row) for row in rows]

    def update(self, note_id: int, title: str, content: str) -> Note:
        clean_title, clean_content = _validate(title, content)
        now = self._timestamp()
        with self._database.transaction() as connection:
            # max(...) chroni przed cofnięciem zegara systemowego: updated_at nigdy < created_at.
            cursor = connection.execute(
                "UPDATE notes SET title = ?, content = ?, updated_at = max(?, created_at) WHERE id = ?",
                (clean_title, clean_content, now, note_id),
            )
            if cursor.rowcount == 0:
                raise NoteNotFoundError(note_id)
            row = connection.execute(f"{_SELECT_NOTE} WHERE id = ?", (note_id,)).fetchone()
        return _row_to_note(row)

    def delete(self, note_id: int) -> None:
        with self._database.transaction() as connection:
            cursor = connection.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            if cursor.rowcount == 0:
                raise NoteNotFoundError(note_id)

    def _timestamp(self) -> str:
        return self._clock().astimezone(timezone.utc).isoformat(timespec="microseconds")


def _validate(title: str, content: str) -> tuple[str, str]:
    clean_title = title.strip()
    if not clean_title:
        raise NoteValidationError("Tytuł notatki nie może być pusty.", field="title")
    if len(clean_title) > MAX_TITLE_LENGTH:
        raise NoteValidationError(f"Tytuł może mieć najwyżej {MAX_TITLE_LENGTH} znaków.", field="title")
    if not content.strip():
        raise NoteValidationError("Treść notatki nie może być pusta.", field="content")
    return clean_title, content


def _row_to_note(row: sqlite3.Row) -> Note:
    return Note(
        id=int(row["id"]),
        title=row["title"],
        content=row["content"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
