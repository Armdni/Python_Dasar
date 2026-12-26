"""Helper smooth scrolling lintas platform (Windows, macOS, Linux).

Menyelesaikan masalah umum CustomTkinter:
1. Event mousewheel sering tidak diteruskan saat kursor berada di atas widget anak (label/card/chart).
2. Linux menggunakan <Button-4>/<Button-5> sedangkan Windows/macOS menggunakan <MouseWheel>.
3. Scroll tetap diblokir saat kursor berada di dalam Treeview, Textbox, atau canvas peta agar tidak bentrok.
"""

from __future__ import annotations

import platform
import tkinter as tk
from tkinter import ttk
from typing import Set

import customtkinter as ctk

_SYSTEM = platform.system()
_SKIP_CLASS_NAMES: Set[str] = {
    "Treeview",
    "Text",
    "Listbox",
    "TCombobox",
}


class SmoothScrollController:
    """Mengelola scrolling halus terpusat untuk sebuah CTkScrollableFrame."""

    def __init__(self, root: tk.Misc) -> None:
        self._root = root
        self._active_frame: ctk.CTkScrollableFrame | None = None
        self._install_global_handlers()

    def register_frame(self, scrollable: ctk.CTkScrollableFrame) -> None:
        """Optimasi kecepatan scroll pada CTkScrollableFrame."""
        canvas = getattr(scrollable, "_parent_canvas", None)
        if canvas is not None:
            canvas.configure(yscrollincrement=24)

    def set_active(self, scrollable: ctk.CTkScrollableFrame | None) -> None:
        """Tetapkan scrollable frame aktif untuk halaman yang sedang ditampilkan."""
        self._active_frame = scrollable
        if scrollable is not None:
            self.register_frame(scrollable)

    def _install_global_handlers(self) -> None:
        if _SYSTEM == "Linux":
            self._root.bind_all("<Button-4>", self._on_linux_scroll, add="+")
            self._root.bind_all("<Button-5>", self._on_linux_scroll, add="+")
        else:
            self._root.bind_all("<MouseWheel>", self._on_mousewheel, add="+")

    def _should_skip_widget(self, widget: tk.Widget | None) -> bool:
        """Cek apakah kursor berada di dalam widget yang memiliki scroll/zoom sendiri."""
        current = widget
        while current is not None:
            cls_name = current.winfo_class()
            if cls_name in _SKIP_CLASS_NAMES:
                return True
            if isinstance(current, (ttk.Treeview, tk.Text, tk.Listbox)):
                return True
            # Lewati widget peta (tkintermapview atau fallback canvas peta)
            if getattr(current, "_is_map_widget", False):
                return True
            current = getattr(current, "master", None)
        return False

    def _find_target_canvas(self, widget: tk.Widget | None) -> tk.Canvas | None:
        """Cari CTkScrollableFrame terdekat yang membungkus widget di bawah kursor."""
        current = widget
        while current is not None:
            parent_canvas = getattr(current, "_parent_canvas", None)
            if isinstance(parent_canvas, tk.Canvas) and current.winfo_ismapped():
                return parent_canvas
            current = getattr(current, "master", None)
        if self._active_frame is not None and self._active_frame.winfo_exists():
            canvas = getattr(self._active_frame, "_parent_canvas", None)
            if isinstance(canvas, tk.Canvas) and self._active_frame.winfo_ismapped():
                return canvas
        return None

    def _scroll_canvas(self, canvas: tk.Canvas, steps: int) -> None:
        try:
            first, last = canvas.yview()
            if first <= 0.0 and last >= 1.0:
                return
            if steps < 0 and first <= 0.0:
                return
            if steps > 0 and last >= 1.0:
                return
            canvas.yview_scroll(steps, "units")
        except tk.TclError:
            pass

    def _on_linux_scroll(self, event: tk.Event) -> None:
        widget = getattr(event, "widget", None)
        if isinstance(widget, str) or self._should_skip_widget(widget):
            return
        canvas = self._find_target_canvas(widget)
        if canvas is None:
            return
        step = -2 if event.num == 4 else 2
        self._scroll_canvas(canvas, step)

    def _on_mousewheel(self, event: tk.Event) -> None:
        widget = getattr(event, "widget", None)
        if isinstance(widget, str) or self._should_skip_widget(widget):
            return
        canvas = self._find_target_canvas(widget)
        if canvas is None:
            return
        delta = event.delta
        if _SYSTEM == "Darwin":
            step = -int(delta) if abs(delta) < 10 else (-2 if delta > 0 else 2)
        else:
            step = -int(delta / 40) if abs(delta) >= 40 else (-1 if delta > 0 else 1)
        if step == 0:
            step = -1 if delta > 0 else 1
        self._scroll_canvas(canvas, step)


def make_scrollable_frame(
    parent: tk.Misc,
    fg_color: str = "transparent",
    **kwargs,
) -> ctk.CTkScrollableFrame:
    """Buat CTkScrollableFrame dengan parameter scroll lebih ringan & mulus."""
    frame = ctk.CTkScrollableFrame(parent, fg_color=fg_color, **kwargs)
    canvas = getattr(frame, "_parent_canvas", None)
    if canvas is not None:
        canvas.configure(yscrollincrement=24, highlightthickness=0, bd=0)
    # Matikan handler bawaan CTkScrollableFrame jika tersedia agar tidak double-scroll
    return frame
