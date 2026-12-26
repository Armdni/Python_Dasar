"""Manajer tema Light/Dark terpusat (Observer pattern) untuk UI modern."""

from __future__ import annotations

from tkinter import ttk
from typing import Callable, Dict, List

import customtkinter as ctk

import config


class ThemeManager:
    """Mengelola palet warna aktif dan menyinkronkan CustomTkinter serta ttk.Style."""

    def __init__(self, initial_mode: str = "light") -> None:
        self._mode: str = initial_mode if initial_mode in ("light", "dark") else "light"
        self._listeners: List[Callable[[str], None]] = []
        ctk.set_default_color_theme("blue")
        ctk.set_appearance_mode(self._mode)

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def is_dark(self) -> bool:
        return self._mode == "dark"

    @property
    def colors(self) -> Dict[str, str]:
        return config.PALETTE[self._mode]

    def get(self, key: str, fallback: str = "#0D9488") -> str:
        return self.colors.get(key, fallback)

    def subscribe(self, callback: Callable[[str], None]) -> None:
        """Daftarkan listener yang akan dipanggil saat tema berubah."""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def unsubscribe(self, callback: Callable[[str], None]) -> None:
        if callback in self._listeners:
            self._listeners.remove(callback)

    def set_mode(self, mode: str) -> None:
        target = "dark" if mode == "dark" else "light"
        if target == self._mode:
            return
        self._mode = target
        ctk.set_appearance_mode(self._mode)
        self.apply_ttk_styles()
        for listener in list(self._listeners):
            try:
                listener(self._mode)
            except Exception:
                pass

    def toggle(self) -> str:
        self.set_mode("dark" if self._mode == "light" else "light")
        return self._mode

    def sync_widget_colors(self, root_widget: object) -> None:
        """Perbarui warna widget anak yang menggunakan warna palet statis saat tema berganti."""
        old_mode = "light" if self._mode == "dark" else "dark"
        old_p = config.PALETTE[old_mode]
        new_p = config.PALETTE[self._mode]
        bg_keys = ("bg", "surface", "surface_alt", "border")
        txt_keys = ("text", "text_muted")
        bg_map = {old_p[k].lower(): new_p[k] for k in bg_keys if old_p[k].lower() != new_p[k].lower()}
        txt_map = {old_p[k].lower(): new_p[k] for k in txt_keys if old_p[k].lower() != new_p[k].lower()}

        def _visit(w: object) -> None:
            for attr, cmap in (
                ("fg_color", bg_map),
                ("border_color", bg_map),
                ("hover_color", bg_map),
                ("text_color", txt_map),
            ):
                try:
                    cur = w.cget(attr)  # type: ignore[attr-defined]
                    if isinstance(cur, str) and cur.lower() in cmap:
                        w.configure(**{attr: cmap[cur.lower()]})  # type: ignore[attr-defined]
                except Exception:
                    pass
            try:
                children = w.winfo_children()  # type: ignore[attr-defined]
            except Exception:
                return
            for child in children:
                _visit(child)

        _visit(root_widget)

    def apply_ttk_styles(self) -> None:
        """Terapkan gaya modern pada ttk.Treeview dan scrollbar agar menyatu dengan tema."""
        c = self.colors
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Modern.Treeview",
            background=c["tree_bg"],
            fieldbackground=c["tree_bg"],
            foreground=c["tree_fg"],
            borderwidth=0,
            relief="flat",
            rowheight=36,
            font=(config.FONT_FAMILY, 10),
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", c["tree_sel_bg"])],
            foreground=[("selected", c["tree_sel_fg"])],
        )
        style.configure(
            "Modern.Treeview.Heading",
            background=c["tree_head_bg"],
            foreground=c["tree_head_fg"],
            borderwidth=0,
            relief="flat",
            padding=(10, 9),
            font=(config.FONT_FAMILY, 10, "bold"),
        )
        style.map(
            "Modern.Treeview.Heading",
            background=[("active", c["primary"])],
            foreground=[("active", "#FFFFFF")],
        )
        style.configure(
            "Modern.Vertical.TScrollbar",
            background=c["border"],
            troughcolor=c["surface"],
            borderwidth=0,
            arrowsize=10,
            width=10,
        )
        style.configure(
            "Modern.Horizontal.TScrollbar",
            background=c["border"],
            troughcolor=c["surface"],
            borderwidth=0,
            arrowsize=10,
            height=10,
        )
        style.layout("Modern.Treeview", [("Modern.Treeview.treearea", {"sticky": "nswe"})])
