"""Demonstracja etapu 1: tworzy bazę, dodaje dane przykładowe i wykonuje pełny CRUD.

Uruchomienie z katalogu głównego projektu:
    python -m scripts.demo_crud               # baza wskazana w config.ini (domyślnie notatnik.db)
    python -m scripts.demo_crud --db demo.db  # inna baza
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from notatnik.config import load_config
from notatnik.database import Database
from notatnik.models import Note
from notatnik.repository import NoteRepository

SAMPLE_NOTES: tuple[tuple[str, str], ...] = (
    (
        "Zakupy na weekend",
        "Mleko, chleb, jajka, pomidory.\nNie zapomnieć o kawie i żółtym serze.",
    ),
    (
        "Spotkanie projektowe – Programowanie V",
        "Lab. 10: model danych i repozytorium.\nLab. 11: GUI w Tkinterze.\n"
        "Lab. 12: integracja z Ollamą i testy awarii.",
    ),
    (
        "Cytat dnia",
        "\"Simple is better than complex.\" – The Zen of Python.\n"
        "Notatka z apostrofem: it's O'Reilly's book.",
    ),
)


def seed_if_empty(repository: NoteRepository) -> int:
    """Dodaje notatki przykładowe tylko do pustej bazy; zwraca liczbę dodanych notatek."""
    if repository.list_all():
        return 0
    for title, content in SAMPLE_NOTES:
        repository.add(title, content)
    return len(SAMPLE_NOTES)


def describe(note: Note) -> str:
    return f"[{note.id}] {note.title} (utworzono {note.created_at}, zmieniono {note.updated_at})"


def run_demo(repository: NoteRepository) -> None:
    print("1. CREATE – nowa notatka:")
    note = repository.add("Notatka demonstracyjna", "Zażółć gęślą jaźń – test polskich znaków.")
    print("  ", describe(note))

    print("2. READ – odczyt po id:")
    print("  ", describe(repository.get(note.id)))

    print("3. UPDATE – zmiana tytułu i treści:")
    updated = repository.update(note.id, "Notatka demonstracyjna (edytowana)", "Treść po edycji.")
    print("  ", describe(updated))

    print("4. SEARCH – fraza „ŻÓŁTYM”:")
    for found in repository.search("ŻÓŁTYM"):
        print("  ", describe(found))

    print("5. DELETE – usunięcie notatki demonstracyjnej:")
    repository.delete(note.id)
    print(f"   Usunięto notatkę o id={note.id}.")

    print("Stan końcowy bazy:")
    for remaining in repository.list_all():
        print("  ", describe(remaining))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Demonstracja CRUD na bazie SQLite notatnika.")
    parser.add_argument("--db", type=Path, help="ścieżka do pliku bazy (domyślnie z config.ini)")
    args = parser.parse_args(argv)

    db_path = args.db if args.db is not None else load_config().db_path
    database = Database(db_path)
    database.initialize()
    repository = NoteRepository(database)

    print(f"Baza danych: {db_path.resolve()} (schemat w wersji {database.schema_version()})")
    added = seed_if_empty(repository)
    print(f"Dodano notatek przykładowych: {added}\n")
    run_demo(repository)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
