"""Punkt wejścia aplikacji: konfiguracja, baza danych i główne okno."""

from __future__ import annotations

import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox

from notatnik.config import ConfigError, load_config
from notatnik.database import Database, SchemaVersionError
from notatnik.gui.main_window import MainWindow
from notatnik.repository import NoteRepository

APP_TITLE = "Inteligentny notatnik"


def main() -> int:
    _enable_dpi_awareness()
    root = tk.Tk()
    root.withdraw()
    try:
        repository, db_description = _open_repository()
    except (ConfigError, SchemaVersionError, sqlite3.Error, OSError) as error:
        messagebox.showerror(APP_TITLE, f"Nie można uruchomić aplikacji:\n\n{error}", parent=root)
        root.destroy()
        return 1

    window = MainWindow(root, repository, title=APP_TITLE)
    window.set_status(f"Baza danych: {db_description}")
    root.deiconify()
    root.mainloop()
    return 0


def _open_repository() -> tuple[NoteRepository, str]:
    config = load_config()
    database = Database(config.db_path)
    database.initialize()
    return NoteRepository(database), str(config.db_path)


def _enable_dpi_awareness() -> None:
    """Na Windows bez tego okno Tk na ekranach z skalowaniem jest rozmyte."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
