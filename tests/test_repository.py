from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from notatnik.database import Database
from notatnik.repository import NoteNotFoundError, NoteRepository


class FakeClock:
    def __init__(self) -> None:
        self.now = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def repository(tmp_path: Path, clock: FakeClock) -> NoteRepository:
    database = Database(tmp_path / "test.db")
    database.initialize()
    return NoteRepository(database, clock=clock)


def test_database_is_created_automatically(tmp_path: Path) -> None:
    db_path = tmp_path / "nowa.db"

    Database(db_path).initialize()

    assert db_path.is_file()


def test_create_and_read(repository: NoteRepository) -> None:
    note = repository.add("It's O'Reilly – zażółć", "x'); DROP TABLE notes; --")

    assert repository.get(note.id) == note
    assert repository.list_all() == [note]


def test_update_changes_data_and_updated_at(repository: NoteRepository, clock: FakeClock) -> None:
    note = repository.add("Tytuł", "Treść")
    clock.now += timedelta(minutes=5)

    updated = repository.update(note.id, "Nowy tytuł", "Nowa treść")

    assert repository.get(note.id) == updated
    assert updated.title == "Nowy tytuł"
    assert updated.created_at == note.created_at
    assert updated.updated_at > note.updated_at


def test_delete(repository: NoteRepository) -> None:
    note = repository.add("Do usunięcia", "Treść")

    repository.delete(note.id)

    with pytest.raises(NoteNotFoundError):
        repository.get(note.id)


def test_search_by_title_or_content(repository: NoteRepository) -> None:
    by_title = repository.add("ŻÓŁTA kartka", "a")
    by_content = repository.add("Inna", "żółty ser")
    repository.add("Bez związku", "b")

    assert {note.id for note in repository.search("żółt")} == {by_title.id, by_content.id}
