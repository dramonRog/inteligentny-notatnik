# Inteligentny notatnik lokalny

Projekt 3 z przedmiotu **Programowanie V**: lokalna aplikacja do tworzenia, przeglądania,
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

## Instalacja (środowisko deweloperskie)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## Struktura projektu

```
notatnik/   kod aplikacji
scripts/    skrypty pomocnicze (demonstracja, dane przykładowe)
tests/      testy automatyczne (pytest)
```

## Stan prac

- [ ] Etap 1: model danych, inicjalizacja SQLite, repozytorium CRUD z testami
- [ ] Etap 2: GUI Tkinter, CRUD, wyszukiwanie i walidacja
- [ ] Etap 3: integracja z Ollama, praca w tle, odporność na awarie, dokumentacja

## Autorzy

- Roman — TODO: pełne imię i nazwisko
