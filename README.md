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

- Python 3.10 lub nowszy z modułem Tkinter (na Windows instalowany razem z Pythonem;
  na Linuksie np. pakiet `python3-tk`)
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

## Uruchomienie aplikacji

```bash
python -m notatnik
```

Okno zawiera listę notatek (po lewej), formularz edycji (po prawej) i pasek stanu z
komunikatami o ostatniej operacji. Przy pierwszym uruchomieniu baza tworzy się automatycznie.

| Działanie | Jak |
|---|---|
| Nowa notatka | przycisk „Nowa” lub Ctrl+N |
| Otwarcie notatki | kliknięcie na liście |
| Zapis (dodanie lub edycja) | przycisk „Zapisz” lub Ctrl+S |
| Odrzucenie zmian | przycisk „Anuluj zmiany” (z potwierdzeniem) |
| Usunięcie | przycisk „Usuń” lub klawisz Delete na liście (z potwierdzeniem) |
| Wyszukiwanie | pole „Szukaj” lub Ctrl+F; Esc albo ✕ czyści frazę |

Przy przejściu do innej notatki, tworzeniu nowej lub zamykaniu okna z niezapisanymi zmianami
aplikacja pyta, czy je zapisać (Tak / Nie / Anuluj).

## Skrypt demonstracyjny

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

### Testy manualne GUI

| Przypadek | Kroki | Oczekiwany rezultat |
|---|---|---|
| Restart aplikacji | dodaj notatkę, zamknij okno, uruchom ponownie | notatka jest na liście |
| Apostrof i polskie znaki | zapisz notatkę „O'Reilly – zażółć gęślą jaźń”, wyszukaj „ZAŻÓŁĆ” | zapis bez błędu, notatka znaleziona |
| Pusta notatka | „Nowa”, od razu „Zapisz” | komunikat „Tytuł notatki nie może być pusty.”, kursor w polu tytułu |
| Brak treści | wpisz tylko tytuł, „Zapisz” | komunikat „Treść notatki nie może być pusta.”, kursor w polu treści |
| Edycja | zmień tytuł otwartej notatki, „Zapisz” | lista odświeżona, notatka na górze, nowa data zmiany |
| Anulowanie zmian | zmień treść, „Anuluj zmiany”, potwierdź | przywrócona zapisana wersja |
| Zmiana notatki z niezapisanymi zmianami | zmień treść, kliknij inną notatkę, wybierz „Anuluj” | formularz i zaznaczenie bez zmian |
| Usunięcie | „Usuń”, wybierz „Nie”, potem „Usuń” i „Tak” | po „Nie” nic się nie zmienia; po „Tak” notatka znika, formularz pusty |
| Wyszukiwanie | wpisz fragment treści, potem Esc | lista zawężona, po Esc pełna lista |
| Zamknięcie z niezapisanymi zmianami | zmień treść, zamknij okno, wybierz „Anuluj” | okno pozostaje otwarte |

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
  __main__.py    uruchomienie: python -m notatnik
  app.py         start aplikacji: konfiguracja, baza, główne okno, błędy startu
  config.py      wczytywanie config.ini
  models.py      dataclass Note
  database.py    połączenia, transakcje, inicjalizacja i migracje schematu
  repository.py  NoteRepository: CRUD i wyszukiwanie (jedyne miejsce z SQL dla notatek)
  gui/
    main_window.py  główne okno: lista, formularz, wyszukiwanie, potwierdzenia
    formatting.py   formatowanie dat do czasu lokalnego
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

Zasady interfejsu:

- GUI nie zawiera SQL: wszystkie operacje wykonuje przez `NoteRepository`,
- po każdej zmianie lista jest wczytywana z bazy na nowo, z zachowaniem bieżącego wyszukiwania,
- błędy walidacji i bazy są pokazywane w oknach komunikatów, a aplikacja działa dalej,
- usunięcie i odrzucenie zmian wymagają potwierdzenia.

## Stan prac

- [x] Etap 1: model danych, inicjalizacja SQLite, repozytorium CRUD z testami
- [x] Etap 2: GUI Tkinter, CRUD, wyszukiwanie i walidacja
- [ ] Etap 3: integracja z Ollama, praca w tle, odporność na awarie, dokumentacja

## Źródła i biblioteki

- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html): połączenia, transakcje, parametryzacja
- [pytest](https://docs.pytest.org/): testy automatyczne
- [Tkinter](https://docs.python.org/3/library/tkinter.html) i [ttk](https://docs.python.org/3/library/tkinter.ttk.html): interfejs graficzny

## Wykorzystanie narzędzi AI

Przy realizacji projektu wykorzystano asystenta Gemini do:

- pisania testów jednostkowych (`tests/`),
- pisania dokumentacji (`README.md`).

## Autorzy

- Roman Buchynskyi
