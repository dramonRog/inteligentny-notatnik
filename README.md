# Inteligentny notatnik lokalny

Lokalna aplikacja do tworzenia, przeglądania,
edycji, wyszukiwania i usuwania notatek. Dane są przechowywane w bazie SQLite, a opcjonalny
lokalny model językowy (Ollama) może na żądanie użytkownika wygenerować streszczenie notatki.

## Lokalny charakter i prywatność

Aplikacja działa w całości na komputerze użytkownika. Notatki są zapisywane w lokalnym pliku
SQLite i **nie są przesyłane do żadnych usług chmurowych**. Funkcje AI korzystają wyłącznie
z lokalnego serwera Ollama (`http://localhost:11434`). Podstawowe funkcje notatnika działają
także bez Ollamy.

## Wymagania

- Python 3.10 lub nowszy
- (etap 3) Ollama z pobranym modelem językowym

## Instalacja

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## Konfiguracja

Ustawienia są przechowywane poza kodem, w pliku `config.ini` w katalogu głównym projektu.
Aby zmienić ustawienia domyślne, skopiuj `config.example.ini` jako `config.ini`:

```ini
[database]
path = notatnik.db
```

Względne ścieżki są liczone od katalogu pliku konfiguracyjnego. Bez pliku `config.ini`
aplikacja używa bazy `notatnik.db` w katalogu głównym projektu. Plik `config.ini` i pliki
bazy są wykluczone z repozytorium (`.gitignore`).

## Uruchomienie demonstracji (etap 1)

Wszystkie polecenia uruchamiamy z katalogu głównego projektu:

```bash
python -m scripts.demo_crud               # baza z config.ini
python -m scripts.demo_crud --db demo.db  # wskazana baza
```

Skrypt automatycznie tworzy bazę i schemat, do pustej bazy dodaje trzy notatki przykładowe
(bez danych osobowych), a następnie na osobnej notatce wykonuje kolejno: dodanie, odczyt,
edycję, wyszukiwanie i usunięcie. Ponowne uruchomienie nie duplikuje danych przykładowych.

## Testy

```bash
pytest
```

Testy działają na tymczasowej bazie i sprawdzają automatyczne tworzenie bazy, operacje
CRUD, aktualizację dat oraz wyszukiwanie (w tym apostrofy i polskie znaki).

## Model danych

Tabela `notes`:

| Kolumna      | Typ     | Opis                                                         |
|--------------|---------|--------------------------------------------------------------|
| `id`         | INTEGER | klucz główny                                                 |
| `title`      | TEXT    | tytuł, nie może być pusty ani składać się z białych znaków   |
| `content`    | TEXT    | treść, nie może być pusta ani składać się z białych znaków   |
| `created_at` | TEXT    | data utworzenia, ISO 8601 w UTC                              |
| `updated_at` | TEXT    | data ostatniej modyfikacji, ISO 8601 w UTC, `>= created_at`  |

Indeks `idx_notes_updated_at` przyspiesza sortowanie listy według daty modyfikacji.
Wersja schematu jest zapisywana w `PRAGMA user_version`; przy starcie aplikacja wykonuje
brakujące migracje w jednej transakcji.

## Architektura

```
notatnik/
  config.py      wczytywanie config.ini
  models.py      dataclass Note
  database.py    połączenia, transakcje, inicjalizacja i migracje schematu
  repository.py  NoteRepository: CRUD i wyszukiwanie (jedyne miejsce z SQL dla notatek)
scripts/
  demo_crud.py   demonstracja CRUD i dane przykładowe
tests/           testy pytest
```

Zasady warstwy danych:

- wszystkie dane trafiają do SQL wyłącznie przez parametry `?` (bez składania zapytań f-stringiem),
- każda zmiana danych jest wykonywana w jawnej transakcji (COMMIT / ROLLBACK),
- każde połączenie jest zamykane po użyciu, także w razie wyjątku,
- walidacja danych (`NoteValidationError`) odbywa się przed zapytaniem, a ograniczenia `CHECK`
  w bazie stanowią drugą linię obrony,
- wyszukiwanie nie rozróżnia wielkości liter także dla polskich znaków (funkcja SQL
  `casefold` rejestrowana na połączeniu), a znaki `%` i `_` we frazie są traktowane dosłownie.

## Stan prac

- [x] Etap 1: model danych, inicjalizacja SQLite, repozytorium CRUD z testami
- [ ] Etap 2: GUI Tkinter, CRUD, wyszukiwanie i walidacja
- [ ] Etap 3: integracja z Ollama, praca w tle, odporność na awarie, dokumentacja

## Źródła i biblioteki

- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html): połączenia, transakcje, parametryzacja
- [pytest](https://docs.pytest.org/): testy automatyczne

## Wykorzystanie narzędzi AI

Przy realizacji projektu wykorzystano asystenta Gemini do:

- pisania testów jednostkowych (`tests/`),
- pisania dokumentacji (`README.md`).

## Autorzy

- Roman Buchynskyi
