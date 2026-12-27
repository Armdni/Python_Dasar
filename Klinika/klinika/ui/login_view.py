"""Halaman login Klinika: panel merek bergradasi dengan logo mikroskop + formulir masuk."""
import tkinter as tk

import customtkinter as ctk

from ..config import APP_TAGLINE
from ..core.errors import ServiceError
from .theme import (
    BORDER, CARD, DANGER, MUTED, PRIMARY, SOFT, SOFT_2, SUCCESS, SUCCESS_BG, TEXT, font,
)
from .widgets import draw_microscope, entry, primary_button, wrap_text

DEMO_ACCOUNTS = [
    ("Admin", "admin", "admin123", "👑"),
    ("Dokter", "dokter", "dokter123", "🩺"),
    ("Apoteker", "apoteker", "apoteker123", "💊"),
    ("Kasir", "kasir", "kasir123", "💳"),
]

FEATURES = [
    "Rekam medis elektronik & pemeriksaan SOAP",
    "Antrean poli otomatis dan farmasi terintegrasi",
    "Kasir, laporan, dan stok obat dalam satu aplikasi",
]


class LoginView(ctk.CTkFrame):
    def __init__(self, master, app, notice=None):
        super().__init__(master, fg_color=CARD, corner_radius=0)
        self.app = app
        self._show_password = False
        self._last_size = (0, 0)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=44, uniform="login")
        self.grid_columnconfigure(1, weight=56, uniform="login")

        # ---------------------------------------------------------------- panel merek
        self.canvas = tk.Canvas(self, bg=PRIMARY, highlightthickness=0, bd=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self._draw_brand)

        # ---------------------------------------------------------------- panel formulir
        right = ctk.CTkFrame(self, fg_color=CARD, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.grid(row=0, column=0, padx=28, pady=18)

        if notice:
            banner = ctk.CTkFrame(form, fg_color=SUCCESS_BG, corner_radius=12)
            banner.pack(fill="x", pady=(0, 14))
            tk.Label(banner, text=notice, font=font(12, "bold"), fg=SUCCESS, bg=SUCCESS_BG, justify="left",
                     anchor="w", wraplength=370, bd=0, highlightthickness=0).pack(fill="x", padx=14, pady=9)

        pill = ctk.CTkFrame(form, fg_color=SOFT, corner_radius=14)
        pill.pack(anchor="w", pady=(0, 14))
        ctk.CTkLabel(pill, text="🔬  SISTEM INFORMASI KLINIK", font=font(10, "bold"),
                     text_color=PRIMARY).pack(padx=12, pady=5)

        ctk.CTkLabel(form, text="Selamat datang kembali 👋", font=font(28, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        tk.Label(form, text=wrap_text(
            "Masuk dengan akun staf klinik Anda untuk mengelola pasien, antrean poli, farmasi, dan kasir.",
            60), font=font(12), fg=MUTED, bg=CARD, justify="left", anchor="w", bd=0,
            highlightthickness=0).pack(fill="x", pady=(6, 18))

        ctk.CTkLabel(form, text="Username", font=font(11, "bold"), text_color=MUTED, anchor="w").pack(
            fill="x", pady=(0, 5))
        self.username_entry = entry(form, "Masukkan username", width=404, height=44)
        self.username_entry.pack(fill="x")

        ctk.CTkLabel(form, text="Password", font=font(11, "bold"), text_color=MUTED, anchor="w").pack(
            fill="x", pady=(14, 5))
        pw_row = ctk.CTkFrame(form, fg_color="transparent")
        pw_row.pack(fill="x")
        self.password_entry = entry(pw_row, "Masukkan password", width=338, height=44, show="•")
        self.password_entry.pack(side="left")
        self.toggle_btn = ctk.CTkButton(pw_row, text="Lihat", width=58, height=44, corner_radius=10,
                                        font=font(11, "bold"), fg_color=SOFT, hover_color="#D6E5FF",
                                        text_color=PRIMARY, command=self._toggle_password)
        self.toggle_btn.pack(side="left", padx=(8, 0))

        self.error_lbl = tk.Label(form, text="", font=font(12, "bold"), fg=DANGER, bg=CARD, justify="left",
                                  anchor="w", wraplength=404, bd=0, highlightthickness=0)
        self.error_lbl.pack(fill="x", pady=(10, 6))

        self.login_btn = primary_button(form, "Masuk ke Klinika  →", command=self._attempt, height=46,
                                        corner_radius=12, font=font(14, "bold"), width=404)
        self.login_btn.pack(fill="x")

        divider = ctk.CTkFrame(form, fg_color="transparent")
        divider.pack(fill="x", pady=(18, 10))
        ctk.CTkFrame(divider, height=1, fg_color=BORDER).pack(fill="x")
        ctk.CTkLabel(form, text="AKUN DEMO  ·  KLIK UNTUK MENGISI OTOMATIS", font=font(10, "bold"),
                     text_color=MUTED, anchor="w").pack(fill="x", pady=(0, 8))

        demo_grid = ctk.CTkFrame(form, fg_color="transparent")
        demo_grid.pack(fill="x")
        demo_grid.grid_columnconfigure(0, weight=1, uniform="demo")
        demo_grid.grid_columnconfigure(1, weight=1, uniform="demo")
        for index, (label, username, password, icon) in enumerate(DEMO_ACCOUNTS):
            r, c = divmod(index, 2)
            btn = ctk.CTkButton(
                demo_grid, text=f"{icon}  {label}", height=38, corner_radius=10, font=font(12, "bold"),
                fg_color=SOFT_2, hover_color=SOFT, text_color=TEXT, border_width=1, border_color=BORDER,
                command=lambda u=username, p=password: self._fill(u, p),
            )
            btn.grid(row=r, column=c, sticky="ew", padx=(0, 6) if c == 0 else (6, 0), pady=(0, 6))

        tk.Label(form, text=wrap_text(
            "Data tersimpan lokal di komputer Anda (SQLite). Tekan F11 untuk mode layar penuh.", 70),
            font=font(10), fg="#90A3C0", bg=CARD, justify="left", anchor="w", bd=0,
            highlightthickness=0).pack(fill="x", pady=(10, 0))

        self.username_entry.bind("<Return>", lambda event: self.password_entry.focus_set())
        self.password_entry.bind("<Return>", self._attempt)
        self.after(150, self.username_entry.focus_set)

    # ------------------------------------------------------------------ panel merek
    def _draw_brand(self, event=None):
        canvas = self.canvas
        w = max(canvas.winfo_width(), 10)
        h = max(canvas.winfo_height(), 10)
        if (w, h) == self._last_size:
            return
        self._last_size = (w, h)
        canvas.delete("all")

        top_rgb, bottom_rgb = (31, 95, 214), (11, 43, 91)
        bands = 64
        for i in range(bands):
            t = i / (bands - 1)
            color = "#%02x%02x%02x" % tuple(int(top_rgb[k] + (bottom_rgb[k] - top_rgb[k]) * t) for k in range(3))
            y0 = int(h * i / bands)
            y1 = int(h * (i + 1) / bands) + 1
            canvas.create_rectangle(0, y0, w, y1, outline="", fill=color)

        cx, cy = w * 0.5, h * 0.345
        size = min(w * 0.5, h * 0.34, 236)
        for factor, outline in ((1.42, "#3D77E2"), (1.08, "#5A8FEE")):
            rx, ry = size * factor, size * factor * 0.80
            canvas.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, outline=outline, width=2)
        halo = size * 0.60
        canvas.create_oval(cx - halo, cy - halo, cx + halo, cy + halo, fill="#2B6AE0", outline="")
        for fx, fy, r in ((0.14, 0.16, 5), (0.86, 0.12, 4), (0.10, 0.82, 4), (0.90, 0.78, 6), (0.72, 0.05, 3)):
            dx, dy = cx + (fx - 0.5) * w * 0.9, cy + (fy - 0.5) * h * 0.72
            canvas.create_oval(dx - r, dy - r, dx + r, dy + r, fill="#6FA2F5", outline="")
        draw_microscope(canvas, cx, cy, size * 0.80, "#FFFFFF", "#A9D4FF", "#0B2B5B")

        title_y = cy + halo + 44
        canvas.create_text(cx, title_y, text="Klinika", fill="#FFFFFF", font=("Segoe UI", 42, "bold"))
        canvas.create_text(cx, title_y + 38, text=APP_TAGLINE, fill="#BFD7FF", font=("Segoe UI", 13))

        fy = title_y + 82
        for line in FEATURES:
            canvas.create_oval(cx - 138, fy - 9, cx - 120, fy + 9, fill="#3F7BE4", outline="")
            canvas.create_text(cx - 129, fy, text="✓", fill="#FFFFFF", font=("Segoe UI", 9, "bold"))
            canvas.create_text(cx - 110, fy, text=line, anchor="w", fill="#DCE9FF", font=("Segoe UI", 10))
            fy += 28

        canvas.create_line(w * 0.16, h - 54, w * 0.84, h - 54, fill="#3A6BCB")
        canvas.create_text(cx, h - 30, text="© 2026 Klinika  ·  Better Care. Brighter Lives.",
                           fill="#9DBBEC", font=("Segoe UI", 9))

    # ------------------------------------------------------------------ aksi form
    def _toggle_password(self):
        self._show_password = not self._show_password
        if self._show_password:
            self.password_entry.configure(show="")
            self.toggle_btn.configure(text="Tutup")
        else:
            self.password_entry.configure(show="•")
            self.toggle_btn.configure(text="Lihat")

    def _fill(self, username, password):
        self.username_entry.delete(0, "end")
        self.username_entry.insert(0, username)
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, password)
        self._set_error("")
        self.login_btn.focus_set()

    def _set_error(self, message):
        self.error_lbl.configure(text=message)

    def _attempt(self, event=None):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if not username or not password:
            self._set_error("Username dan password wajib diisi.")
            return "break"
        try:
            user = self.app.services.auth.login(username, password)
        except ServiceError as exc:
            self._set_error(str(exc))
            self.password_entry.focus_set()
            return "break"
        self._set_error("")
        self.app.on_login_success(user)
        return "break"
