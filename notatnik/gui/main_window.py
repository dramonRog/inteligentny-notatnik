"""Główne okno: lista notatek po lewej, formularz po prawej, pasek stanu na dole."""

from __future__ import annotations

import sqlite3
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from notatnik.gui.formatting import format_timestamp
from notatnik.models import Note
from notatnik.repository import NoteNotFoundError, NoteRepository, NoteValidationError

PADDING = 8
EMPTY_LIST_HINT = "Brak notatek.\nKliknij „Nowa”, aby dodać pierwszą."


class MainWindow:
    def __init__(self, root: tk.Tk, repository: NoteRepository, title: str) -> None:
        self.root = root
        self.repository = repository
        self.current_note: Note | None = None
        self._status_text = tk.StringVar()
        self._list_header = tk.StringVar(value="Notatki")
        self._details_text = tk.StringVar()

        root.title(title)
        root.geometry("960x620")
        root.minsize(680, 420)

        self._build_layout()
        self._bind_shortcuts()
        self.refresh_list()

    # --- API okna ---------------------------------------------------------------

    def set_status(self, message: str) -> None:
        self._status_text.set(message)

    def refresh_list(self, select_id: int | None = None) -> None:
        """Wczytuje notatki z bazy na nowo; opcjonalnie zaznacza wskazaną notatkę."""
        try:
            notes = self.repository.list_all()
        except sqlite3.Error as error:
            self._show_error("Nie można wczytać listy notatek.", error)
            return

        self.notes_tree.delete(*self.notes_tree.get_children())
        for note in notes:
            self.notes_tree.insert(
                "", tk.END, iid=str(note.id), values=(note.title, format_timestamp(note.updated_at))
            )
        self._list_header.set(f"Notatki ({len(notes)})")
        self._toggle_empty_hint(is_empty=not notes)

        if select_id is not None and self.notes_tree.exists(str(select_id)):
            self.notes_tree.selection_set(str(select_id))
            self.notes_tree.see(str(select_id))

    # --- budowa interfejsu -----------------------------------------------------

    def _build_layout(self) -> None:
        panes = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        panes.pack(fill=tk.BOTH, expand=True, padx=PADDING, pady=(PADDING, 0))

        self.list_frame = ttk.Frame(panes, padding=PADDING)
        self.form_frame = ttk.Frame(panes, padding=PADDING)
        panes.add(self.list_frame, weight=1)
        panes.add(self.form_frame, weight=2)

        self._build_list_area()
        self._build_form()

        status_bar = ttk.Label(
            self.root, textvariable=self._status_text, anchor=tk.W, relief=tk.SUNKEN, padding=(PADDING, 2)
        )
        status_bar.pack(fill=tk.X, side=tk.BOTTOM, padx=PADDING, pady=PADDING)

    def _build_list_area(self) -> None:
        frame = self.list_frame
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        ttk.Label(frame, textvariable=self._list_header, font=("TkDefaultFont", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 4)
        )

        self.notes_tree = ttk.Treeview(frame, columns=("title", "updated"), show="headings", selectmode="browse")
        self.notes_tree.heading("title", text="Tytuł", anchor=tk.W)
        self.notes_tree.heading("updated", text="Zmieniono", anchor=tk.W)
        self.notes_tree.column("title", width=200, minwidth=120, stretch=True)
        date_width = tkfont.nametofont("TkDefaultFont").measure("2026-12-20 17:30") + 2 * PADDING
        self.notes_tree.column("updated", width=date_width, minwidth=date_width, stretch=False)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.notes_tree.yview)
        self.notes_tree.configure(yscrollcommand=scrollbar.set)
        self.notes_tree.grid(row=1, column=0, sticky=tk.NSEW)
        scrollbar.grid(row=1, column=1, sticky=tk.NS)
        self.notes_tree.bind("<<TreeviewSelect>>", self._on_note_selected)

        style = ttk.Style(self.root)
        list_background = style.lookup("Treeview", "fieldbackground") or "white"
        style.configure("EmptyHint.TLabel", foreground="gray", background=list_background)
        self._empty_hint = ttk.Label(frame, text=EMPTY_LIST_HINT, style="EmptyHint.TLabel", justify=tk.CENTER)

    def _build_form(self) -> None:
        frame = self.form_frame
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(3, weight=1)

        ttk.Label(frame, text="Tytuł").grid(row=0, column=0, sticky=tk.W)
        self.title_entry = ttk.Entry(frame)
        self.title_entry.grid(row=1, column=0, sticky=tk.EW, pady=(2, PADDING))

        ttk.Label(frame, text="Treść").grid(row=2, column=0, sticky=tk.W)
        content_frame = ttk.Frame(frame)
        content_frame.grid(row=3, column=0, sticky=tk.NSEW, pady=(2, 0))
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(0, weight=1)

        self.content_text = tk.Text(content_frame, wrap=tk.WORD, undo=True, width=50, height=10)
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=scrollbar.set)
        self.content_text.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar.grid(row=0, column=1, sticky=tk.NS)

        ttk.Label(frame, textvariable=self._details_text, foreground="gray").grid(
            row=4, column=0, sticky=tk.W, pady=(4, 0)
        )

        buttons = ttk.Frame(frame)
        buttons.grid(row=5, column=0, sticky=tk.EW, pady=(PADDING, 0))
        ttk.Button(buttons, text="Nowa (Ctrl+N)", command=self.new_note).pack(side=tk.LEFT)
        ttk.Button(buttons, text="Zapisz (Ctrl+S)", command=self.save_note).pack(side=tk.RIGHT)

    def _bind_shortcuts(self) -> None:
        for sequence in ("<Control-n>", "<Control-N>"):
            self.root.bind(sequence, lambda _event: self._run_shortcut(self.new_note))
        for sequence in ("<Control-s>", "<Control-S>"):
            self.root.bind(sequence, lambda _event: self._run_shortcut(self.save_note))

    def _run_shortcut(self, action) -> str:
        action()
        return "break"

    # --- akcje użytkownika ------------------------------------------------------

    def new_note(self) -> None:
        """Czyści formularz, aby wpisać nową notatkę."""
        self.notes_tree.selection_remove(*self.notes_tree.selection())
        self._clear_form()
        self._details_text.set("Nowa notatka (jeszcze niezapisana)")
        self.title_entry.focus_set()

    def save_note(self) -> None:
        """Dodaje nową notatkę albo zapisuje zmiany w otwartej."""
        title = self.title_entry.get()
        content = self.content_text.get("1.0", "end-1c")
        try:
            if self.current_note is None:
                saved = self.repository.add(title, content)
                message = f"Dodano notatkę „{saved.title}”."
            else:
                saved = self.repository.update(self.current_note.id, title, content)
                message = f"Zapisano zmiany w notatce „{saved.title}”."
        except NoteValidationError as error:
            messagebox.showwarning("Nie można zapisać", str(error), parent=self.root)
            self._focus_field(error.field)
            return
        except NoteNotFoundError:
            messagebox.showwarning("Notatka", "Ta notatka została usunięta. Lista zostanie odświeżona.", parent=self.root)
            self.refresh_list()
            self._clear_form()
            return
        except sqlite3.Error as error:
            self._show_error("Nie można zapisać notatki.", error)
            return

        self.refresh_list(select_id=saved.id)
        self._show_note(saved)
        self.set_status(message)

    # --- obsługa zdarzeń -------------------------------------------------------

    def _on_note_selected(self, _event: tk.Event) -> None:
        note_id = self._selected_note_id()
        if note_id is None:
            return
        try:
            note = self.repository.get(note_id)
        except NoteNotFoundError:
            messagebox.showwarning("Notatka", "Ta notatka już nie istnieje. Lista zostanie odświeżona.")
            self.refresh_list()
            self._clear_form()
            return
        except sqlite3.Error as error:
            self._show_error("Nie można wczytać notatki.", error)
            return
        self._show_note(note)

    # --- pomocnicze ------------------------------------------------------------

    def _selected_note_id(self) -> int | None:
        selection = self.notes_tree.selection()
        return int(selection[0]) if selection else None

    def _show_note(self, note: Note) -> None:
        self.current_note = note
        self._set_form(note.title, note.content)
        self._details_text.set(
            f"Utworzono: {format_timestamp(note.created_at)}   ·   Zmieniono: {format_timestamp(note.updated_at)}"
        )

    def _clear_form(self) -> None:
        self.current_note = None
        self._set_form("", "")
        self._details_text.set("")

    def _set_form(self, title: str, content: str) -> None:
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title)
        self.content_text.delete("1.0", tk.END)
        self.content_text.insert("1.0", content)
        self.content_text.edit_reset()

    def _focus_field(self, field: str) -> None:
        widget = self.title_entry if field == "title" else self.content_text
        widget.focus_set()

    def _toggle_empty_hint(self, is_empty: bool) -> None:
        if is_empty:
            self._empty_hint.place(in_=self.notes_tree, relx=0.5, rely=0.3, anchor=tk.CENTER)
        else:
            self._empty_hint.place_forget()

    def _show_error(self, message: str, error: Exception) -> None:
        messagebox.showerror("Błąd", f"{message}\n\n{error}", parent=self.root)
