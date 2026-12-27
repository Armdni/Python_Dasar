"""Komponen UI reusable: logo mikroskop, kartu, badge, tabel data, dialog, dan toast."""
import tkinter as tk

import customtkinter as ctk

from .theme import (
    BORDER, CARD, DANGER, DANGER_BG, DANGER_HOVER, MUTED, NAVY, PRIMARY, PRIMARY_HOVER,
    PURPLE, PURPLE_BG, SOFT, SOFT_2, SUCCESS, SUCCESS_BG, SUCCESS_HOVER, TEXT, WARNING,
    WARNING_BG, WARNING_HOVER, font,
)

ACTION_STYLES = {
    "primary": (SOFT, "#D6E5FF", PRIMARY),
    "danger": (DANGER_BG, DANGER_HOVER, DANGER),
    "success": (SUCCESS_BG, SUCCESS_HOVER, SUCCESS),
    "warning": (WARNING_BG, WARNING_HOVER, WARNING),
    "purple": (PURPLE_BG, "#DDD5FB", PURPLE),
    "ghost": (SOFT_2, SOFT, MUTED),
}


# ====================================================================== LOGO MIKROSKOP
def draw_microscope(canvas, cx, cy, size, main="#FFFFFF", light="#A9D1FF", dark="#0B2B5B"):
    """Menggambar logo mikroskop di atas Canvas dalam kotak 120 x 120 unit."""
    s = size / 120.0
    off = size / 2.0

    def pt(x, y):
        return cx - off + x * s, cy - off + y * s

    def line(x1, y1, x2, y2, w, fill):
        a = pt(x1, y1)
        b = pt(x2, y2)
        canvas.create_line(a[0], a[1], b[0], b[1], width=max(1, round(w * s)), fill=fill, capstyle=tk.ROUND)

    def oval(x, y, r, fill):
        px, py = pt(x, y)
        rr = r * s
        canvas.create_oval(px - rr, py - rr, px + rr, py + rr, fill=fill, outline="")

    line(20, 104, 100, 104, 12, main)      # alas
    line(88, 99, 88, 34, 12, main)         # tiang penyangga
    line(88, 34, 64, 34, 12, main)         # lengan atas
    line(70, 26, 46, 72, 14, main)         # tabung lensa
    line(71, 24, 78, 11, 18, light)        # lensa okuler
    line(45, 74, 40, 84, 8, dark)          # lensa objektif
    line(12, 88, 72, 88, 8, main)          # meja objek
    oval(88, 64, 9, light)                 # tombol pengatur
    oval(88, 64, 3.5, main)
    oval(38, 98, 4.5, light)               # lampu


class MicroscopeLogo(ctk.CTkFrame):
    """Logo mikroskop berbasis Canvas dengan latar transparan-semu (mengikuti bg)."""

    def __init__(self, master, size=44, bg=CARD, main=PRIMARY, light="#A9C8FF", dark=NAVY):
        super().__init__(master, width=size, height=size, fg_color=bg, corner_radius=0)
        self.grid_propagate(False)
        self.pack_propagate(False)
        self.canvas = tk.Canvas(self, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        draw_microscope(self.canvas, size / 2, size / 2, size * 0.94, main, light, dark)


# ====================================================================== KARTU & BADGE
class Card(ctk.CTkFrame):
    """Kartu putih membulat dengan garis tepi halus; isi diletakkan di `self.body`."""

    def __init__(self, master, padding=18, fg_color=CARD, corner_radius=16,
                 border_width=1, border_color=BORDER, **kwargs):
        super().__init__(master, fg_color=fg_color, corner_radius=corner_radius,
                         border_width=border_width, border_color=border_color, **kwargs)
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=padding, pady=padding)


class StatCard(Card):
    """Kartu ringkasan statistik: ikon bulat, judul, angka besar, dan keterangan."""

    def __init__(self, master, icon, title, value, caption="", icon_fg=PRIMARY, icon_bg=SOFT):
        super().__init__(master, padding=16)
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x")
        icon_box = ctk.CTkFrame(row, width=46, height=46, corner_radius=14, fg_color=icon_bg)
        icon_box.pack(side="left")
        icon_box.grid_propagate(False)
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text=icon, font=font(20)).place(relx=0.5, rely=0.5, anchor="center")
        texts = ctk.CTkFrame(row, fg_color="transparent")
        texts.pack(side="left", fill="x", expand=True, padx=(12, 0))
        ctk.CTkLabel(texts, text=title, font=font(11, "bold"), text_color=MUTED, anchor="w").pack(fill="x")
        self.value_lbl = ctk.CTkLabel(texts, text=value, font=font(22, "bold"), text_color=TEXT, anchor="w")
        self.value_lbl.pack(fill="x")
        if caption:
            ctk.CTkLabel(self.body, text=caption, font=font(11), text_color=MUTED, anchor="w").pack(
                fill="x", pady=(8, 0))


def make_badge(parent, text, fg, bg):
    holder = ctk.CTkFrame(parent, fg_color=bg, corner_radius=11)
    lbl = ctk.CTkLabel(holder, text=text, text_color=fg, font=font(11, "bold"), height=18)
    lbl.pack(padx=9, pady=3)
    holder.label = lbl
    return holder


def avatar(parent, initials, size=40, bg=SOFT, fg=PRIMARY, font_size=13):
    holder = ctk.CTkFrame(parent, width=size, height=size, corner_radius=size // 2, fg_color=bg)
    holder.grid_propagate(False)
    holder.pack_propagate(False)
    ctk.CTkLabel(holder, text=initials, font=font(font_size, "bold"), text_color=fg).place(
        relx=0.5, rely=0.5, anchor="center")
    return holder


def wrapped_label(master, text, width=360, size=12, color=MUTED, weight="normal", bg=CARD):
    """Label multi-baris rata kiri (tk.Label karena CTkLabel tidak punya opsi justify)."""
    return tk.Label(master, text=text, font=font(size, weight), fg=color, bg=bg, justify="left",
                    anchor="w", wraplength=width, bd=0, highlightthickness=0, padx=0, pady=0)


# ====================================================================== TABEL DATA
class DataTable(ctk.CTkFrame):
    """Tabel ringan berbasis grid.

    Kolom didefinisikan sebagai list (label, weight, anchor). Sel berupa teks biasa atau tuple:
    ("badge", teks, fg, bg), ("strong", teks), ("muted", teks), ("colored", teks, warna).
    Aksi berupa list (teks, jenis_gaya, callback).
    """

    def __init__(self, master, columns, empty_text="Belum ada data.", has_actions=False):
        super().__init__(master, fg_color="transparent")
        self.columns = list(columns)
        self.has_actions = has_actions
        self._rows = 0
        self._dynamic = []
        self._ncols = len(self.columns) + (1 if has_actions else 0)
        for idx, (label, weight, anchor) in enumerate(self.columns):
            self.grid_columnconfigure(idx, weight=weight)
            ctk.CTkLabel(self, text=label.upper(), font=font(10, "bold"), text_color=MUTED, anchor=anchor).grid(
                row=0, column=idx, sticky="ew", padx=(0, 8), pady=(0, 6))
        if has_actions:
            ctk.CTkLabel(self, text="AKSI", font=font(10, "bold"), text_color=MUTED, anchor="e").grid(
                row=0, column=self._ncols - 1, sticky="ew", pady=(0, 6))
        self._add_separator(1)
        self.empty_lbl = ctk.CTkLabel(self, text=empty_text, font=font(12), text_color=MUTED, anchor="w")
        self.empty_lbl.grid(row=2, column=0, columnspan=self._ncols, sticky="ew", pady=16)

    def _add_separator(self, row):
        line = ctk.CTkFrame(self, height=1, fg_color=BORDER)
        line.grid(row=row, column=0, columnspan=self._ncols, sticky="ew")
        self._dynamic.append(line)

    def _make_cell(self, cell, anchor):
        if isinstance(cell, tuple):
            kind = cell[0]
            if kind == "badge":
                return make_badge(self, cell[1], cell[2], cell[3])
            if kind == "strong":
                return ctk.CTkLabel(self, text=str(cell[1]), font=font(12, "bold"), text_color=TEXT, anchor=anchor)
            if kind == "muted":
                return ctk.CTkLabel(self, text=str(cell[1]), font=font(12), text_color=MUTED, anchor=anchor)
            if kind == "colored":
                return ctk.CTkLabel(self, text=str(cell[1]), font=font(12, "bold"), text_color=cell[2], anchor=anchor)
        return ctk.CTkLabel(self, text=str(cell), font=font(12), text_color=TEXT, anchor=anchor)

    def clear(self):
        for widget in self._dynamic:
            try:
                widget.destroy()
            except Exception:
                pass
        self._dynamic = []
        for i in range(self._rows):
            self.grid_rowconfigure(2 + i * 2, minsize=0)
        self._rows = 0
        self.empty_lbl.grid()

    def set_empty_text(self, text):
        self.empty_lbl.configure(text=text)

    def add_row(self, cells, actions=None):
        self.empty_lbl.grid_remove()
        row = 2 + self._rows * 2
        self.grid_rowconfigure(row, minsize=46)
        for idx, cell in enumerate(cells):
            anchor = self.columns[idx][2]
            is_badge = isinstance(cell, tuple) and cell[0] == "badge"
            widget = self._make_cell(cell, anchor)
            if is_badge:
                sticky = "w" if anchor == "w" else ("e" if anchor == "e" else "")
                widget.grid(row=row, column=idx, sticky=sticky, padx=(0, 8))
            else:
                widget.grid(row=row, column=idx, sticky="ew", padx=(0, 8))
            self._dynamic.append(widget)
        if self.has_actions:
            holder = ctk.CTkFrame(self, fg_color="transparent")
            holder.grid(row=row, column=len(self.columns), sticky="e")
            for text, kind, callback in (actions or []):
                fg, hover, txt = ACTION_STYLES.get(kind, ACTION_STYLES["ghost"])
                ctk.CTkButton(holder, text=text, command=callback, font=font(11, "bold"), height=28,
                              corner_radius=8, width=max(44, len(text) * 8 + 22), fg_color=fg,
                              hover_color=hover, text_color=txt).pack(side="left", padx=(6, 0))
            self._dynamic.append(holder)
        self._add_separator(row + 1)
        self._rows += 1


# ====================================================================== HELPER FORM
def field_box(parent, label, row=0, col=0, colspan=1, padx=(0, 12), pady=(0, 12), sticky="ew"):
    """Kerangka satu field form: label di atas (baris 0), widget input di baris 1."""
    holder = ctk.CTkFrame(parent, fg_color="transparent")
    holder.grid(row=row, column=col, columnspan=colspan, padx=padx, pady=pady, sticky=sticky)
    holder.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(holder, text=label, font=font(11, "bold"), text_color=MUTED, anchor="w").grid(
        row=0, column=0, sticky="ew", pady=(0, 5))
    return holder


def entry(master, placeholder="", **kwargs):
    opts = dict(height=40, corner_radius=10, border_width=1, border_color=BORDER, fg_color="#FFFFFF",
                text_color=TEXT, placeholder_text_color="#90A3C0", font=font(13))
    opts.update(kwargs)
    return ctk.CTkEntry(master, placeholder_text=placeholder, **opts)


def combo(master, values, **kwargs):
    opts = dict(height=40, corner_radius=10, border_width=1, border_color=BORDER, fg_color="#FFFFFF",
                button_color=SOFT, button_hover_color="#D6E5FF", text_color=TEXT, dropdown_fg_color="#FFFFFF",
                dropdown_hover_color=SOFT, dropdown_text_color=TEXT, font=font(13), dropdown_font=font(13),
                state="readonly")
    opts.update(kwargs)
    values = list(values) if values else [""]
    widget = ctk.CTkComboBox(master, values=values, **opts)
    widget.set(values[0])
    return widget


def textbox(master, height=78, **kwargs):
    opts = dict(height=height, corner_radius=10, border_width=1, border_color=BORDER, fg_color="#FFFFFF",
                text_color=TEXT, font=font(13), wrap="word", scrollbar_button_color="#D6E5FF",
                scrollbar_button_hover_color="#B9D2FF")
    opts.update(kwargs)
    return ctk.CTkTextbox(master, **opts)


def primary_button(master, text, command=None, width=None, **kwargs):
    opts = dict(font=font(13, "bold"), height=40, corner_radius=10, fg_color=PRIMARY,
                hover_color=PRIMARY_HOVER, text_color="#FFFFFF")
    opts.update(kwargs)
    if width is not None:
        opts["width"] = width
    return ctk.CTkButton(master, text=text, command=command, **opts)


def ghost_button(master, text, command=None, width=None, **kwargs):
    opts = dict(font=font(13, "bold"), height=40, corner_radius=10, fg_color=SOFT,
                hover_color="#D6E5FF", text_color=PRIMARY)
    opts.update(kwargs)
    if width is not None:
        opts["width"] = width
    return ctk.CTkButton(master, text=text, command=command, **opts)


def danger_button(master, text, command=None, width=None, **kwargs):
    opts = dict(font=font(13, "bold"), height=40, corner_radius=10, fg_color=DANGER_BG,
                hover_color=DANGER_HOVER, text_color=DANGER)
    opts.update(kwargs)
    if width is not None:
        opts["width"] = width
    return ctk.CTkButton(master, text=text, command=command, **opts)


def warning_button(master, text, command=None, width=None, **kwargs):
    opts = dict(font=font(13, "bold"), height=40, corner_radius=10, fg_color=WARNING_BG,
                hover_color=WARNING_HOVER, text_color=WARNING)
    opts.update(kwargs)
    if width is not None:
        opts["width"] = width
    return ctk.CTkButton(master, text=text, command=command, **opts)


def wrap_text(text, width=50):
    """Pembungkus kata manual agar label multi-baris tetap rapi."""
    lines = []
    for paragraph in str(text).split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            if len(current) + 1 + len(word) <= width:
                current += " " + word
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return "\n".join(lines)


# ====================================================================== DIALOG
class BaseDialog(ctk.CTkToplevel):
    """Toplevel modal yang dipusatkan di atas jendela utama."""

    def __init__(self, parent, title, width=560, height=520):
        owner = parent.winfo_toplevel()
        super().__init__(owner)
        self.owner = owner
        self.withdraw()
        self.title(title)
        self.configure(fg_color=CARD)
        self.resizable(False, False)
        # jangan pakai nama _w/_h: _w adalah path widget internal tkinter
        self._dlg_w, self._dlg_h = width, height
        self.transient(owner)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.bind("<Escape>", lambda event: self._on_close())

    def _safe(self, fn, *args):
        try:
            fn(*args)
        except tk.TclError:
            pass

    def _center(self):
        self.update_idletasks()
        try:
            ox, oy = self.owner.winfo_rootx(), self.owner.winfo_rooty()
            ow, oh = self.owner.winfo_width(), self.owner.winfo_height()
            x = ox + (ow - self._dlg_w) // 2
            y = oy + (oh - self._dlg_h) // 2
        except tk.TclError:
            x, y = 120, 80
        x = max(x, 0)
        y = max(y, 0)
        self.geometry(f"{self._dlg_w}x{self._dlg_h}+{x}+{y}")

    def _show(self, grab=True):
        self._center()
        self.deiconify()
        self.lift()
        self._safe(self.attributes, "-topmost", True)
        self.after(220, lambda: self._safe(self.attributes, "-topmost", False))
        self.after(80, lambda: self._safe(self.focus_force))
        if grab:
            self.after(120, lambda: self._safe(self.grab_set))

    def _on_close(self):
        self._safe(self.grab_release)
        self.destroy()


class FormDialog(BaseDialog):
    """Dialog formulir dengan header, isi yang dapat digulir (2 kolom), dan footer tombol."""

    def __init__(self, parent, title, subtitle="", width=620, height=660, submit_text="Simpan",
                 on_submit=None, on_cancel=None):
        super().__init__(parent, title, width=width, height=height)
        self._on_submit = on_submit
        self._on_cancel = on_cancel

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 4))
        ctk.CTkLabel(header, text=title, font=font(18, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        if subtitle:
            tk.Label(header, text=subtitle, font=font(12), fg=MUTED, bg=CARD, justify="left", anchor="w",
                     wraplength=width - 60, bd=0, highlightthickness=0).pack(fill="x", pady=(4, 0))

        self.body = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0,
                                           scrollbar_button_color="#D6E5FF",
                                           scrollbar_button_hover_color="#B9D2FF")
        self.body.pack(fill="both", expand=True, padx=12, pady=(8, 0))
        self.body.grid_columnconfigure(0, weight=1, uniform="form")
        self.body.grid_columnconfigure(1, weight=1, uniform="form")

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=24, pady=(4, 20))
        self.error_lbl = tk.Label(footer, text="", font=font(12, "bold"), fg=DANGER, bg=CARD, justify="left",
                                  anchor="w", wraplength=width - 60, bd=0, highlightthickness=0)
        self.error_lbl.pack(fill="x")
        row = ctk.CTkFrame(footer, fg_color="transparent")
        row.pack(fill="x", pady=(8, 0))
        ghost_button(row, "Batal", command=self._cancel, width=100).pack(side="right", padx=(10, 0))
        self.submit_btn = primary_button(row, submit_text, command=self._submit, width=164)
        self.submit_btn.pack(side="right")
        self.bind("<Return>", lambda event: self._submit())

    def set_error(self, message):
        self.error_lbl.configure(text=message)

    def show_dialog(self, focus=None):
        self._show(grab=True)
        if focus is not None:
            self.after(180, lambda: self._safe(focus.focus_set))

    def _submit(self):
        if self._on_submit:
            self._on_submit()

    def _cancel(self):
        if self._on_cancel:
            self._on_cancel()
        self.close()

    def _on_close(self):
        self._cancel()

    def close(self):
        self._safe(self.grab_release)
        self.destroy()


MESSAGE_STYLES = {
    "info": (PRIMARY, SOFT, "i"),
    "success": (SUCCESS, SUCCESS_BG, "✓"),
    "warning": (WARNING, WARNING_BG, "!"),
    "error": (DANGER, DANGER_BG, "!"),
}


class MessageDialog(BaseDialog):
    """Dialog pesan/informasi/konfirmasi yang tampil otomatis dan bersifat modal."""

    def __init__(self, parent, title, message, kind="info", confirm_text="Mengerti", cancel_text=None,
                 danger=False, icon=None, preformatted=False, width=490):
        fg, bg, symbol = MESSAGE_STYLES.get(kind, MESSAGE_STYLES["info"])
        if danger:
            fg, bg, symbol = DANGER, DANGER_BG, "!"
        text = message if preformatted else wrap_text(message, 52)
        visual_lines = sum(max(1, len(line) // 58 + 1) for line in text.split("\n"))
        height = max(226, 176 + visual_lines * 19)
        super().__init__(parent, title, width=width, height=height)
        self.result = False

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=24, pady=(22, 8))
        icon_box = ctk.CTkFrame(wrap, width=46, height=46, corner_radius=23, fg_color=bg)
        icon_box.pack(side="left", anchor="n")
        icon_box.grid_propagate(False)
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text=icon or symbol, font=font(18, "bold"), text_color=fg).place(
            relx=0.5, rely=0.5, anchor="center")
        col = ctk.CTkFrame(wrap, fg_color="transparent")
        col.pack(side="left", fill="both", expand=True, padx=(14, 0))
        ctk.CTkLabel(col, text=title, font=font(16, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        tk.Label(col, text=text, font=font(12), fg=MUTED, bg=CARD, justify="left", anchor="w",
                 wraplength=width - 120, bd=0, highlightthickness=0).pack(fill="x", pady=(8, 0))

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", padx=24, pady=(4, 20))
        if danger:
            ok = ctk.CTkButton(buttons, text=confirm_text, command=self._confirm, font=font(12, "bold"),
                               height=38, corner_radius=10, fg_color=DANGER, hover_color="#B92B39",
                               text_color="#FFFFFF", width=148)
        else:
            ok = ctk.CTkButton(buttons, text=confirm_text, command=self._confirm, font=font(12, "bold"),
                               height=38, corner_radius=10, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
                               text_color="#FFFFFF", width=136)
        ok.pack(side="right")
        if cancel_text:
            ctk.CTkButton(buttons, text=cancel_text, command=self._cancel, font=font(12, "bold"), height=38,
                          corner_radius=10, fg_color=SOFT, hover_color="#D6E5FF", text_color=PRIMARY,
                          width=100).pack(side="right", padx=(0, 8))
        self.bind("<Return>", lambda event: self._confirm())
        self._show(grab=True)

    def _confirm(self):
        self.result = True
        self._safe(self.grab_release)
        self.destroy()

    def _cancel(self):
        self.result = False
        self._safe(self.grab_release)
        self.destroy()

    def _on_close(self):
        self._cancel()


def show_info(parent, title, message, kind="info", icon=None, preformatted=False):
    dialog = MessageDialog(parent, title, message, kind=kind, confirm_text="Mengerti", icon=icon,
                           preformatted=preformatted)
    parent.wait_window(dialog)


def show_error(parent, title, message):
    dialog = MessageDialog(parent, title, message, kind="error", confirm_text="Tutup")
    parent.wait_window(dialog)


def ask_confirm(parent, title, message, confirm_text="Ya, lanjutkan", danger=False):
    dialog = MessageDialog(parent, title, message, kind="warning", confirm_text=confirm_text,
                           cancel_text="Batal", danger=danger)
    parent.wait_window(dialog)
    return bool(dialog.result)


# ====================================================================== TOAST
class Toast:
    """Notifikasi singkat di bagian atas-tengah jendela yang hilang otomatis."""

    COLORS = {
        "success": (SUCCESS, SUCCESS_BG),
        "info": (PRIMARY, SOFT),
        "warning": (WARNING, WARNING_BG),
        "error": (DANGER, DANGER_BG),
    }

    @classmethod
    def show(cls, root, message, kind="success"):
        try:
            old = getattr(root, "_active_toast", None)
            if old is not None and old.winfo_exists():
                old.destroy()
        except Exception:
            pass
        fg, bg = cls.COLORS.get(kind, cls.COLORS["success"])
        toast = ctk.CTkFrame(root, fg_color=fg, corner_radius=16)
        ctk.CTkLabel(toast, text=message, font=font(12, "bold"), text_color="#FFFFFF").pack(padx=20, pady=10)
        toast.place(relx=0.5, y=16, anchor="n")
        toast.lift()
        root._active_toast = toast

        def _close():
            try:
                if toast.winfo_exists():
                    toast.destroy()
            except Exception:
                pass

        root.after(3200, _close)


# ====================================================================== BASE VIEW
class BaseView:
    """Kelas dasar semua halaman: menyiapkan area konten yang dapat digulir."""

    page_key = ""

    def __init__(self, master, app, **kwargs):
        self.app = app
        self.svc = app.services
        self.master = master
        self.body = ctk.CTkFrame(master, fg_color="transparent")
        self.body.grid(row=0, column=0, sticky="nsew", padx=26, pady=(10, 26))
        self.body.grid_columnconfigure(0, weight=1)
        self.build(**kwargs)

    def build(self, **kwargs):
        raise NotImplementedError

    def destroy(self):
        self.body.destroy()

    def toast(self, message, kind="success"):
        Toast.show(self.app, message, kind)

    def refresh(self):
        self.app.navigate(self.page_key)

    def reload(self, **kwargs):
        self.app.navigate(self.page_key, **kwargs)
