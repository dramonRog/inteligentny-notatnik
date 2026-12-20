"""Główne okno: lista notatek po lewej, formularz po prawej, pasek stanu na dole."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from notatnik.repository import NoteRepository

PADDING = 8


class MainWindow:
    def __init__(self, root: tk.Tk, repository: NoteRepository, title: str) -> None:
        self.root = root
        self.repository = repository
        self._status_text = tk.StringVar()

        root.title(title)
        root.geometry("960x620")
        root.minsize(680, 420)

        self._build_layout()

    def set_status(self, message: str) -> None:
        self._status_text.set(message)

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
        ttk.Label(self.list_frame, text="Notatki", font=("TkDefaultFont", 11, "bold")).pack(anchor=tk.W)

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

        self.content_text = tk.Text(content_frame, wrap=tk.WORD, undo=True, height=10)
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=scrollbar.set)
        self.content_text.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar.grid(row=0, column=1, sticky=tk.NS)
