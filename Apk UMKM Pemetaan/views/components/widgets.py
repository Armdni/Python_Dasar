"""Komponen UI modern yang dapat digunakan ulang di seluruh halaman."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, List, Optional, Sequence, Tuple

import customtkinter as ctk

import config
from utils.theme import ThemeManager


class StatCard(ctk.CTkFrame):
    """Kartu KPI ringkas dengan aksen warna samping dan tampilan modern."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        theme: ThemeManager,
        title: str,
        value: str = "0",
        subtitle: str = "",
        accent_color: str = "#0D9488",
        icon_text: str = "📊",
    ) -> None:
        c = theme.colors
        super().__init__(
            master,
            fg_color=c["surface"],
            border_color=c["border"],
            border_width=1,
            corner_radius=14,
        )
        self._theme = theme
        self._accent_color = accent_color

        self.grid_columnconfigure(1, weight=1)

        # Garis aksen kiri
        self._accent_bar = ctk.CTkFrame(
            self, width=5, corner_radius=4, fg_color=accent_color
        )
        self._accent_bar.grid(row=0, column=0, rowspan=3, sticky="ns", padx=(10, 8), pady=14)

        self._title_lbl = ctk.CTkLabel(
            self,
            text=title,
            font=(config.FONT_FAMILY, 11, "bold"),
            text_color=c["text_muted"],
            anchor="w",
        )
        self._title_lbl.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=(14, 2))

        self._icon_badge = ctk.CTkLabel(
            self,
            text=icon_text,
            font=(config.FONT_FAMILY, 17),
            width=36,
            height=36,
            corner_radius=10,
            fg_color=c["surface_alt"],
        )
        self._icon_badge.grid(row=0, column=2, rowspan=2, padx=(4, 14), pady=(14, 0))

        self._value_lbl = ctk.CTkLabel(
            self,
            text=value,
            font=(config.FONT_FAMILY, 23, "bold"),
            text_color=c["text"],
            anchor="w",
        )
        self._value_lbl.grid(row=1, column=1, sticky="ew", padx=(0, 8), pady=(0, 2))

        self._sub_lbl = ctk.CTkLabel(
            self,
            text=subtitle,
            font=(config.FONT_FAMILY, 10),
            text_color=c["text_muted"],
            anchor="w",
        )
        self._sub_lbl.grid(row=2, column=1, columnspan=2, sticky="ew", padx=(0, 12), pady=(0, 12))

    def update_data(self, value: str, subtitle: str = "") -> None:
        self._value_lbl.configure(text=value)
        if subtitle:
            self._sub_lbl.configure(text=subtitle)

    def apply_theme(self) -> None:
        c = self._theme.colors
        self.configure(fg_color=c["surface"], border_color=c["border"])
        self._title_lbl.configure(text_color=c["text_muted"])
        self._value_lbl.configure(text_color=c["text"])
        self._sub_lbl.configure(text_color=c["text_muted"])
        self._icon_badge.configure(fg_color=c["surface_alt"])


class CardFrame(ctk.CTkFrame):
    """Kontainer kartu dengan border tipis & sudut membulat konsisten."""

    def __init__(self, master: ctk.CTkBaseClass, theme: ThemeManager, **kwargs) -> None:
        c = theme.colors
        kwargs.setdefault("fg_color", c["surface"])
        kwargs.setdefault("border_color", c["border"])
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("corner_radius", 14)
        super().__init__(master, **kwargs)
        self._theme = theme

    def apply_theme(self) -> None:
        c = self._theme.colors
        self.configure(fg_color=c["surface"], border_color=c["border"])


class SectionHeader(ctk.CTkFrame):
    """Judul bagian di dalam kartu dengan deskripsi opsional."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        theme: ThemeManager,
        title: str,
        subtitle: str = "",
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._theme = theme
        c = theme.colors
        self._title_lbl = ctk.CTkLabel(
            self,
            text=title,
            font=(config.FONT_FAMILY, 13, "bold"),
            text_color=c["text"],
            anchor="w",
        )
        self._title_lbl.pack(anchor="w")
        self._sub_lbl: Optional[ctk.CTkLabel] = None
        if subtitle:
            self._sub_lbl = ctk.CTkLabel(
                self,
                text=subtitle,
                font=(config.FONT_FAMILY, 10),
                text_color=c["text_muted"],
                anchor="w",
            )
            self._sub_lbl.pack(anchor="w")

    def apply_theme(self) -> None:
        c = self._theme.colors
        self._title_lbl.configure(text_color=c["text"])
        if self._sub_lbl:
            self._sub_lbl.configure(text_color=c["text_muted"])


class StyledTreeview(ctk.CTkFrame):
    """Wrapper ttk.Treeview modern yang super cepat & mulus di-scroll untuk ratusan/ribuan baris."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        theme: ThemeManager,
        columns: Sequence[Tuple[str, str, int, str]],
        show_horizontal: bool = True,
        on_select: Optional[Callable[[], None]] = None,
        on_double_click: Optional[Callable[[], None]] = None,
        height: int = 12,
    ) -> None:
        """columns: daftar tuple (id_kolom, judul, lebar_px, anchor)."""
        super().__init__(master, fg_color="transparent")
        self._theme = theme
        self._sort_state: dict[str, bool] = {}

        col_ids = [col[0] for col in columns]
        self.tree = ttk.Treeview(
            self,
            columns=col_ids,
            show="headings",
            style="Modern.Treeview",
            selectmode="browse",
            height=height,
        )

        for col_id, heading, width, anchor in columns:
            self.tree.heading(
                col_id,
                text=heading,
                command=lambda cid=col_id: self._sort_by(cid),
            )
            self.tree.column(col_id, width=width, minwidth=60, anchor=anchor, stretch=True)

        self._v_scroll = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.tree.yview,
            style="Modern.Vertical.TScrollbar",
        )
        self.tree.configure(yscrollcommand=self._v_scroll.set)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.tree.grid(row=0, column=0, sticky="nsew")
        self._v_scroll.grid(row=0, column=1, sticky="ns")

        if show_horizontal:
            self._h_scroll = ttk.Scrollbar(
                self,
                orient="horizontal",
                command=self.tree.xview,
                style="Modern.Horizontal.TScrollbar",
            )
            self.tree.configure(xscrollcommand=self._h_scroll.set)
            self._h_scroll.grid(row=1, column=0, sticky="ew")

        if on_select:
            self.tree.bind("<<TreeviewSelect>>", lambda _e: on_select())
        if on_double_click:
            self.tree.bind("<Double-1>", lambda _e: on_double_click())

        self.apply_theme()

    def _sort_by(self, col_id: str) -> None:
        reverse = self._sort_state.get(col_id, False)
        rows = [(self.tree.set(item, col_id), item) for item in self.tree.get_children("")]
        # Coba sort numerik bila memungkinkan
        def sort_key(pair: Tuple[str, str]):
            val = pair[0].replace("Rp", "").replace(".", "").replace(",", ".").replace(" km", "").replace(" m", "").strip()
            try:
                return (0, float(val))
            except ValueError:
                return (1, pair[0].lower())

        rows.sort(key=sort_key, reverse=reverse)
        for idx, (_, item) in enumerate(rows):
            self.tree.move(item, "", idx)
            base_tag = "even" if idx % 2 == 0 else "odd"
            existing = [t for t in self.tree.item(item, "tags") if t not in ("even", "odd")]
            self.tree.item(item, tags=(base_tag, *existing))
        self._sort_state[col_id] = not reverse

    def clear(self) -> None:
        self.tree.delete(*self.tree.get_children())

    def set_rows(self, rows: List[Tuple[str, Sequence[object], Tuple[str, ...]]]) -> None:
        """Isi ulang baris. Format tiap row: (iid, values, extra_tags)."""
        self.clear()
        for idx, (iid, values, extra_tags) in enumerate(rows):
            zebra = "even" if idx % 2 == 0 else "odd"
            self.tree.insert("", "end", iid=str(iid), values=values, tags=(zebra, *extra_tags))

    def get_selected_iid(self) -> Optional[str]:
        sel = self.tree.selection()
        return str(sel[0]) if sel else None

    def apply_theme(self) -> None:
        c = self._theme.colors
        self._theme.apply_ttk_styles()
        self.tree.tag_configure("even", background=c["tree_bg"], foreground=c["tree_fg"])
        self.tree.tag_configure("odd", background=c["tree_alt"], foreground=c["tree_fg"])
        self.tree.tag_configure("aktif", foreground=c["success"])
        self.tree.tag_configure("verifikasi", foreground=c["warning"])
        self.tree.tag_configure("nonaktif", foreground=c["danger"])


class ToastNotification(ctk.CTkFrame):
    """Notifikasi melayang ringan (non-blocking) di pojok kanan bawah jendela."""

    def __init__(self, root: ctk.CTk, message: str, kind: str = "success", duration_ms: int = 3000) -> None:
        palette = {
            "success": ("#059669", "✓"),
            "error": ("#DC2626", "✕"),
            "warning": ("#D97706", "!"),
            "info": ("#0284C7", "i"),
        }
        bg, icon = palette.get(kind, palette["info"])
        super().__init__(root, fg_color=bg, corner_radius=12, border_width=0)
        lbl = ctk.CTkLabel(
            self,
            text=f"  {icon}   {message}  ",
            font=(config.FONT_FAMILY, 12, "bold"),
            text_color="#FFFFFF",
            height=40,
        )
        lbl.pack(padx=12, pady=2)
        self.place(relx=0.98, rely=0.96, anchor="se")
        self.lift()
        self.after(duration_ms, self._dismiss)

    def _dismiss(self) -> None:
        try:
            self.destroy()
        except tk.TclError:
            pass


def show_toast(root: tk.Misc, message: str, kind: str = "success", duration_ms: int = 3000) -> None:
    top = root.winfo_toplevel()
    if isinstance(top, (ctk.CTk, ctk.CTkToplevel)):
        ToastNotification(top, message, kind=kind, duration_ms=duration_ms)
