"""Połączenia z SQLite, transakcje i automatyczna inicjalizacja/migracja schematu."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

# Białe znaki, które nie mogą stanowić całej treści pola (spacja, tab, LF, CR).
_BLANK = "' ' || char(9) || char(10) || char(13)"

# Każdy element to jedna migracja (lista instrukcji SQL). Indeks + 1 = numer wersji schematu.
# Nowe zmiany schematu dopisujemy wyłącznie na końcu, nigdy nie modyfikujemy istniejących.
MIGRATIONS: tuple[tuple[str, ...], ...] = (
    (
        f"""
        CREATE TABLE notes (
            id         INTEGER PRIMARY KEY,
            title      TEXT NOT NULL CHECK (length(trim(title, {_BLANK})) > 0),
            content    TEXT NOT NULL CHECK (length(trim(content, {_BLANK})) > 0),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            CHECK (updated_at >= created_at)
        )
        """,
        "CREATE INDEX idx_notes_updated_at ON notes (updated_at DESC)",
    ),
)

SCHEMA_VERSION = len(MIGRATIONS)


def _casefold(value: object) -> str | None:
    """Funkcja SQL casefold(): porównania bez wielkości liter, także dla polskich znaków."""
    return value.casefold() if isinstance(value, str) else None


class SchemaVersionError(Exception):
    """Baza ma nowszą wersję schematu niż obsługiwana przez aplikację."""


class Database:
    """Zarządza połączeniami z plikiem SQLite; każde połączenie jest zawsze zamykane."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Otwiera połączenie w trybie autocommit; transakcje są jawne (patrz transaction())."""
        connection = sqlite3.connect(self.db_path, isolation_level=None)
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            # Wbudowane LOWER()/LIKE w SQLite ignorują wielkość liter tylko dla ASCII (np. nie dla "Ż").
            connection.create_function("casefold", 1, _casefold, deterministic=True)
            yield connection
        finally:
            connection.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Wykonuje blok w jednej transakcji: COMMIT przy sukcesie, ROLLBACK przy wyjątku."""
        with self.connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                yield connection
            except BaseException:
                connection.execute("ROLLBACK")
                raise
            connection.execute("COMMIT")

    def initialize(self) -> None:
        """Tworzy plik bazy i doprowadza schemat do aktualnej wersji (idempotentnie)."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self.transaction() as connection:
            current_version = int(connection.execute("PRAGMA user_version").fetchone()[0])
            if current_version > SCHEMA_VERSION:
                raise SchemaVersionError(
                    f"Baza {self.db_path} ma schemat w wersji {current_version}, "
                    f"a aplikacja obsługuje najwyżej wersję {SCHEMA_VERSION}."
                )
            for version in range(current_version + 1, SCHEMA_VERSION + 1):
                for statement in MIGRATIONS[version - 1]:
                    connection.execute(statement)
                # PRAGMA nie przyjmuje parametrów; version to liczba całkowita z kodu, nie dane użytkownika.
                connection.execute(f"PRAGMA user_version = {version:d}")

    def schema_version(self) -> int:
        with self.connect() as connection:
            return int(connection.execute("PRAGMA user_version").fetchone()[0])
