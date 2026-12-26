"""Komponen antarmuka reusable untuk menjaga konsistensi desain LuluCraft.

Berisi sistem scrolling terpusat (SmoothScrollFrame + install_global_scroll_router)
agar scrolling lancar di Windows/macOS/Linux termasuk di atas gambar, kartu, dan
grafik Matplotlib tanpa konflik antar tab maupun freeze.
"""
from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Optional, Sequence

import customtkinter as ctk

from config.theme import Theme, font_sans, font_serif

_NATIVE_SCROLL_CLASSES = (ttk.Treeview, tk.Listbox, tk.Text)
_GLOBAL_ROUTER_INSTALLED_ATTR = "_lulucraft_scroll_router_installed"


def apply_treeview_style() -> None:
    """Menyesuaikan tampilan ttk.Treeview agar serasi dengan palet linen/terracotta."""
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure(
        "Lulu.Treeview",
        background=Theme.BG_CARD,
        foreground=Theme.TEXT_PRIMARY,
        fieldbackground=Theme.BG_CARD,
        rowheight=36,
        borderwidth=0,
        relief="flat",
        font=font_sans(11),
    )
    style.configure(
        "Lulu.Treeview.Heading",
        background=Theme.BG_WARM_ALT,
        foreground=Theme.TEXT_PRIMARY,
        relief="flat",
        borderwidth=0,
        font=font_sans(11, "bold"),
        padding=(10, 9),
    )
    style.map(
        "Lulu.Treeview",
        background=[("selected", Theme.TERRACOTTA_SOFT)],
        foreground=[("selected", Theme.TEXT_PRIMARY)],
    )
    style.map(
        "Lulu.Treeview.Heading",
        background=[("active", Theme.BORDER)],
    )
    style.configure(
        "Lulu.Vertical.TScrollbar",
        background=Theme.BORDER_DARK,
        troughcolor=Theme.BG_CARD_SOFT,
        bordercolor=Theme.BG_CARD_SOFT,
        arrowcolor=Theme.TEXT_SECONDARY,
        relief="flat",
    )
    style.configure(
        "Lulu.Horizontal.TScrollbar",
        background=Theme.BORDER_DARK,
        troughcolor=Theme.BG_CARD_SOFT,
        bordercolor=Theme.BG_CARD_SOFT,
        arrowcolor=Theme.TEXT_SECONDARY,
        relief="flat",
    )


class Debouncer:
    """Penunda eksekusi callback (debounce) untuk pencarian & resize agar UI tetap mulus."""

    def __init__(self, widget: tk.Misc, delay_ms: int = 160) -> None:
        self._widget = widget
        self._delay_ms = delay_ms
        self._job_id: Optional[str] = None

    def call(self, fn: Callable[[], Any]) -> None:
        self.cancel()
        try:
            self._job_id = self._widget.after(self._delay_ms, lambda: self._run(fn))
        except Exception:
            pass

    def _run(self, fn: Callable[[], Any]) -> None:
        self._job_id = None
        try:
            if self._widget.winfo_exists():
                fn()
        except Exception:
            pass

    def cancel(self) -> None:
        if self._job_id is not None:
            try:
                self._widget.after_cancel(self._job_id)
            except Exception:
                pass
            self._job_id = None


class SmoothScrollFrame(ctk.CTkScrollableFrame):
    """CTkScrollableFrame yang dioptimalkan agar lancar, tidak macet, dan anti-konflik.

    Menonaktifkan bind_all bawaan CTk per instance lalu mengandalkan router mousewheel
    tunggal di jendela utama (`install_global_scroll_router`).
    """

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self._scroll_job: Optional[str] = None
        self._wheel_accum: float = 0.0

        # Atur increment canvas agar responsif & halus (bukan 1px/unit yang terasa macet)
        try:
            self._parent_canvas.configure(yscrollincrement=18, xscrollincrement=18)
        except Exception:
            pass

        # Perbesar target scrollbar sedikit agar mudah diklik/diseret
        try:
            self._scrollbar.configure(width=14, button_color=Theme.BORDER_DARK, button_hover_color=Theme.TERRACOTTA)
        except Exception:
            pass

        # Jaga scrollregion selalu mutakhir ketika isi/ukuran berubah
        self.bind("<Configure>", lambda _e: self._schedule_scrollregion(), add="+")
        try:
            self._parent_canvas.bind("<Configure>", lambda _e: self._schedule_scrollregion(), add="+")
        except Exception:
            pass

    # Matikan handler global bawaan CustomTkinter agar tidak bertabrakan antar tab/modal
    def _mouse_wheel_all(self, event):  # type: ignore[override]
        return None

    def _schedule_scrollregion(self) -> None:
        if self._scroll_job is not None:
            try:
                self.after_cancel(self._scroll_job)
            except Exception:
                pass
        try:
            self._scroll_job = self.after(40, self.refresh_scrollregion)
        except Exception:
            self._scroll_job = None

    def refresh_scrollregion(self) -> None:
        self._scroll_job = None
        try:
            if not self.winfo_exists():
                return
            canvas = self._parent_canvas
            bbox = canvas.bbox("all")
            if bbox:
                canvas.configure(scrollregion=bbox)
        except Exception:
            pass

    def scroll_to_top(self) -> None:
        try:
            if self.winfo_exists():
                self._parent_canvas.yview_moveto(0.0)
        except Exception:
            pass

    def can_scroll_y(self) -> bool:
        try:
            lo, hi = self._parent_canvas.yview()
            return (hi - lo) < 0.999
        except Exception:
            return False

    def can_scroll_x(self) -> bool:
        try:
            lo, hi = self._parent_canvas.xview()
            return (hi - lo) < 0.999
        except Exception:
            return False

    def scroll_y_units(self, units: int) -> None:
        if units == 0:
            return
        try:
            if self.can_scroll_y():
                self._parent_canvas.yview_scroll(units, "units")
        except Exception:
            pass

    def scroll_x_units(self, units: int) -> None:
        if units == 0:
            return
        try:
            if self.can_scroll_x():
                self._parent_canvas.xview_scroll(units, "units")
        except Exception:
            pass

    def handle_wheel_delta(self, raw_delta: float, horizontal: bool = False) -> None:
        """Mengonversi delta mousewheel/touchpad secara halus dengan akumulator pecahan."""
        if sys.platform == "darwin":
            step_float = -raw_delta * 1.2
        else:
            # Windows: 1 notch mouse standar = 120 -> 3 unit * 18px = 54px per notch
            step_float = -(raw_delta / 120.0) * 3.0

        self._wheel_accum += step_float
        units = int(self._wheel_accum)
        if units != 0:
            self._wheel_accum -= units
            if horizontal:
                self.scroll_x_units(units)
            else:
                self.scroll_y_units(units)
        elif abs(raw_delta) > 0:
            # Pastikan touchpad dengan delta sangat kecil tetap terasa bergerak
            direction = -1 if raw_delta > 0 else 1
            if abs(self._wheel_accum) >= 0.35:
                self._wheel_accum = 0.0
                if horizontal:
                    self.scroll_x_units(direction)
                else:
                    self.scroll_y_units(direction)


def _resolve_widget_under_event(root: tk.Misc, event: tk.Event) -> Optional[tk.Misc]:
    """Mengambil objek widget Tkinter yang aman di bawah kursor."""
    widget = getattr(event, "widget", None)
    if isinstance(widget, str):
        try:
            widget = root.nametowidget(widget)
        except Exception:
            widget = None
    if widget is None:
        try:
            widget = root.winfo_containing(event.x_root, event.y_root)
        except Exception:
            widget = None
    return widget


def _should_let_native_scroll(widget: tk.Misc) -> bool:
    """Biarkan Treeview, Textbox, Slider, dan Scrollbar menangani scroll-nya sendiri."""
    cur: Optional[tk.Misc] = widget
    depth = 0
    while cur is not None and depth < 12:
        if isinstance(cur, _NATIVE_SCROLL_CLASSES):
            return True
        if isinstance(cur, (ctk.CTkTextbox, ctk.CTkSlider, ctk.CTkScrollbar)):
            return True
        # Abaikan dropdown popup Toplevel milik CTkOptionMenu / Combobox
        cls_name = cur.winfo_class()
        if cls_name in ("Menu", "Listbox"):
            return True
        cur = getattr(cur, "master", None)
        depth += 1
    return False


def _find_scroll_frame(widget: tk.Misc) -> Optional[SmoothScrollFrame]:
    """Mencari SmoothScrollFrame terdalam yang aktif dan terlihat di atas widget kursor."""
    try:
        top = widget.winfo_toplevel()
    except Exception:
        top = None

    cur: Optional[tk.Misc] = widget
    depth = 0
    while cur is not None and depth < 40:
        if isinstance(cur, SmoothScrollFrame):
            try:
                if cur.winfo_exists() and cur.winfo_ismapped() and (top is None or cur.winfo_toplevel() == top):
                    return cur
            except Exception:
                pass
        cur = getattr(cur, "master", None)
        depth += 1
    return None


def install_global_scroll_router(root: tk.Misc) -> None:
    """Memasang satu router mousewheel tunggal yang bekerja di semua OS dan widget."""
    if getattr(root, _GLOBAL_ROUTER_INSTALLED_ATTR, False):
        return
    setattr(root, _GLOBAL_ROUTER_INSTALLED_ATTR, True)

    def _on_mousewheel(event: tk.Event) -> str | None:
        widget = _resolve_widget_under_event(root, event)
        if widget is None or _should_let_native_scroll(widget):
            return None
        target = _find_scroll_frame(widget)
        if target is None:
            return None
        shift_held = bool(getattr(event, "state", 0) & 0x0001)
        delta = getattr(event, "delta", 0)
        if delta:
            target.handle_wheel_delta(float(delta), horizontal=shift_held)
            return "break"
        return None

    def _on_linux_scroll(event: tk.Event, direction: int) -> str | None:
        widget = _resolve_widget_under_event(root, event)
        if widget is None or _should_let_native_scroll(widget):
            return None
        target = _find_scroll_frame(widget)
        if target is None:
            return None
        shift_held = bool(getattr(event, "state", 0) & 0x0001)
        if shift_held:
            target.scroll_x_units(direction * 2)
        else:
            target.scroll_y_units(direction * 2)
        return "break"

    root.bind_all("<MouseWheel>", _on_mousewheel, add="+")
    root.bind_all("<Shift-MouseWheel>", _on_mousewheel, add="+")
    root.bind_all("<Button-4>", lambda e: _on_linux_scroll(e, -1), add="+")
    root.bind_all("<Button-5>", lambda e: _on_linux_scroll(e, 1), add="+")


def bind_click_recursive(widget: tk.Misc, callback: Callable[[], None]) -> None:
    """Memasang klik kiri dan kursor tangan ke widget beserta seluruh elemen dalamnya."""
    def _handler(_event: Any = None) -> None:
        callback()

    visited: set[int] = set()

    def _apply(w: Any) -> None:
        if w is None or id(w) in visited:
            return
        visited.add(id(w))
        try:
            w.configure(cursor="hand2")
        except Exception:
            pass
        try:
            w.bind("<Button-1>", _handler, add="+")
        except Exception:
            pass
        # Komponen internal CustomTkinter (_label, _canvas, _text_label)
        for attr in ("_label", "_canvas", "_text_label", "_image_label"):
            inner = getattr(w, attr, None)
            if inner is not None:
                _apply(inner)
        try:
            for child in w.winfo_children():
                _apply(child)
        except Exception:
            pass

    _apply(widget)


class Card(ctk.CTkFrame):
    """Kontainer kartu putih hangat dengan sudut membulat dan garis batas lembut."""

    def __init__(
        self,
        master,
        fg_color: str = Theme.BG_CARD,
        corner_radius: int = Theme.RADIUS_MD,
        border_color: str = Theme.BORDER,
        border_width: int = 1,
        **kwargs,
    ) -> None:
        super().__init__(
            master,
            fg_color=fg_color,
            corner_radius=corner_radius,
            border_color=border_color,
            border_width=border_width,
            **kwargs,
        )


class SectionHeader(ctk.CTkFrame):
    """Judul seksi editorial dengan aksi opsional yang tidak mudah terpotong."""

    def __init__(
        self,
        master,
        title: str,
        subtitle: str = "",
        action_text: str = "",
        action_cmd: Optional[Callable[[], None]] = None,
        fg_color: str = "transparent",
        **kwargs,
    ) -> None:
        super().__init__(master, fg_color=fg_color, **kwargs)
        self.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w", padx=(0, 12))
        ctk.CTkLabel(
            left,
            text=title,
            font=font_serif(18, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(
                left,
                text=subtitle,
                font=font_sans(11),
                text_color=Theme.TEXT_SECONDARY,
                anchor="w",
                justify="left",
            ).pack(anchor="w", pady=(1, 0))

        if action_text and action_cmd:
            primary_button(
                self,
                action_text,
                action_cmd,
                height=36,
            ).grid(row=0, column=1, sticky="e")


class MetricCard(Card):
    """Kartu KPI ringkas dengan aksen strip di atas."""

    def __init__(
        self,
        master,
        label: str,
        value: str,
        hint: str = "",
        accent: str = Theme.TERRACOTTA,
        **kwargs,
    ) -> None:
        super().__init__(master, **kwargs)
        bar = ctk.CTkFrame(self, fg_color=accent, height=4, corner_radius=2)
        bar.pack(fill="x", padx=14, pady=(12, 8))

        self.lbl_title = ctk.CTkLabel(
            self,
            text=label.upper(),
            font=font_sans(9, "bold"),
            text_color=Theme.TEXT_MUTED,
        )
        self.lbl_title.pack(anchor="w", padx=14)

        self.lbl_value = ctk.CTkLabel(
            self,
            text=value,
            font=font_serif(20, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        )
        self.lbl_value.pack(anchor="w", padx=14, pady=(3, 1))

        self.lbl_hint = ctk.CTkLabel(
            self,
            text=hint,
            font=font_sans(10),
            text_color=Theme.TEXT_SECONDARY,
            wraplength=220,
            justify="left",
            anchor="w",
        )
        self.lbl_hint.pack(anchor="w", padx=14, pady=(0, 12))

    def update_values(self, value: str, hint: str = "") -> None:
        self.lbl_value.configure(text=value)
        self.lbl_hint.configure(text=hint)


class PillBadge(ctk.CTkFrame):
    """Badge label kecil (BESTSELLER, NEW, PO, KRITIS, dsb.)."""

    def __init__(
        self,
        master,
        text: str,
        bg_color: str = Theme.TERRACOTTA,
        text_color: str = Theme.TEXT_LIGHT,
        **kwargs,
    ) -> None:
        super().__init__(master, fg_color=bg_color, corner_radius=6, **kwargs)
        ctk.CTkLabel(
            self,
            text=text,
            font=font_sans(9, "bold"),
            text_color=text_color,
        ).pack(padx=7, pady=2)


def styled_entry(
    master,
    placeholder: str = "",
    show: str = "",
    width: int = 200,
    height: int = 36,
) -> ctk.CTkEntry:
    """Input teks konsisten bernuansa cream hangat."""
    return ctk.CTkEntry(
        master,
        placeholder_text=placeholder,
        show=show,
        width=width,
        height=height,
        corner_radius=8,
        fg_color=Theme.BG_CARD_SOFT,
        border_color=Theme.BORDER_DARK,
        border_width=1,
        text_color=Theme.TEXT_PRIMARY,
        placeholder_text_color=Theme.TEXT_MUTED,
        font=font_sans(12),
    )


def styled_option_menu(
    master,
    values: Sequence[str],
    command: Optional[Callable[[str], Any]] = None,
    width: int = 160,
    height: int = 36,
    fg_color: str = Theme.BG_CARD,
    button_color: str = Theme.OLIVE,
    button_hover_color: str = Theme.OLIVE_HOVER,
) -> ctk.CTkOptionMenu:
    """Dropdown CTkOptionMenu yang kontras, nyaman dibaca, dan mudah diklik di semua OS."""
    return ctk.CTkOptionMenu(
        master,
        values=list(values),
        command=command,
        width=width,
        height=height,
        corner_radius=8,
        fg_color=fg_color,
        button_color=button_color,
        button_hover_color=button_hover_color,
        text_color=Theme.TEXT_PRIMARY,
        dropdown_fg_color=Theme.BG_CARD,
        dropdown_hover_color=Theme.TERRACOTTA_SOFT,
        dropdown_text_color=Theme.TEXT_PRIMARY,
        font=font_sans(11, "bold"),
        dropdown_font=font_sans(11),
        cursor="hand2",
    )


def _pad_button_text(text: str) -> str:
    """Tambahkan ruang tipis di kiri/kanan teks agar target klik tombol lega."""
    t = text.strip()
    return f"  {t}  " if t else text


def primary_button(
    master,
    text: str,
    command: Callable[[], None],
    width: int = 0,
    height: int = 38,
) -> ctk.CTkButton:
    kw = {"width": width} if width else {"width": 0}
    label = text if width else _pad_button_text(text)
    return ctk.CTkButton(
        master,
        text=label,
        command=command,
        height=height,
        corner_radius=8,
        fg_color=Theme.TERRACOTTA,
        hover_color=Theme.TERRACOTTA_HOVER,
        text_color=Theme.TEXT_LIGHT,
        font=font_sans(11, "bold"),
        cursor="hand2",
        **kw,
    )


def olive_button(
    master,
    text: str,
    command: Callable[[], None],
    width: int = 0,
    height: int = 38,
) -> ctk.CTkButton:
    kw = {"width": width} if width else {"width": 0}
    label = text if width else _pad_button_text(text)
    return ctk.CTkButton(
        master,
        text=label,
        command=command,
        height=height,
        corner_radius=8,
        fg_color=Theme.OLIVE,
        hover_color=Theme.OLIVE_HOVER,
        text_color=Theme.TEXT_LIGHT,
        font=font_sans(11, "bold"),
        cursor="hand2",
        **kw,
    )


def outline_button(
    master,
    text: str,
    command: Callable[[], None],
    width: int = 0,
    height: int = 36,
) -> ctk.CTkButton:
    kw = {"width": width} if width else {"width": 0}
    label = text if width else _pad_button_text(text)
    return ctk.CTkButton(
        master,
        text=label,
        command=command,
        height=height,
        corner_radius=8,
        fg_color=Theme.BG_CARD,
        hover_color=Theme.BG_WARM_ALT,
        border_width=1,
        border_color=Theme.BORDER_DARK,
        text_color=Theme.TEXT_PRIMARY,
        font=font_sans(11, "bold"),
        cursor="hand2",
        **kw,
    )


def danger_button(
    master,
    text: str,
    command: Callable[[], None],
    width: int = 0,
    height: int = 34,
) -> ctk.CTkButton:
    kw = {"width": width} if width else {"width": 0}
    label = text if width else _pad_button_text(text)
    return ctk.CTkButton(
        master,
        text=label,
        command=command,
        height=height,
        corner_radius=8,
        fg_color=Theme.DANGER_BG,
        hover_color="#EAC9C4",
        border_width=1,
        border_color="#D9AAA3",
        text_color=Theme.DANGER,
        font=font_sans(11, "bold"),
        cursor="hand2",
        **kw,
    )


def make_modal(parent, title: str, width: int = 520, height: int = 560) -> ctk.CTkToplevel:
    """Membuat jendela dialog modal yang terpusat, pas di layar, dan aman dari freeze grab."""
    top = parent.winfo_toplevel()
    sw = max(640, top.winfo_screenwidth())
    sh = max(480, top.winfo_screenheight())

    # Batasi ukuran modal agar tidak pernah melebihi tinggi/lebar layar laptop
    final_w = min(width, max(360, int(sw * 0.88)))
    final_h = min(height, max(320, int(sh * 0.84)))

    win = ctk.CTkToplevel(top)
    win.title(title)
    win.configure(fg_color=Theme.BG_CREAM)
    win.transient(top)
    win.resizable(True, True)
    win.minsize(min(360, final_w), min(280, final_h))

    win.update_idletasks()
    px = top.winfo_rootx()
    py = top.winfo_rooty()
    pw = max(top.winfo_width(), final_w)
    ph = max(top.winfo_height(), final_h)
    x = max(12, min(sw - final_w - 12, px + (pw - final_w) // 2))
    y = max(12, min(sh - final_h - 48, py + (ph - final_h) // 2))
    win.geometry(f"{final_w}x{final_h}+{x}+{y}")

    def _safe_grab() -> None:
        try:
            if win.winfo_exists():
                win.lift()
                win.focus_force()
                win.grab_set()
        except Exception:
            pass

    def _close(_event: Any = None) -> None:
        try:
            win.grab_release()
        except Exception:
            pass
        try:
            if win.winfo_exists():
                win.destroy()
        except Exception:
            pass

    win.bind("<Escape>", _close)
    win.protocol("WM_DELETE_WINDOW", _close)
    win.after(80, _safe_grab)
    return win
