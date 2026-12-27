"""Halaman login SIPETA dengan tampilan modern dua panel."""

from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk
from PIL import Image

from .. import config
from ..services import AuthError
from ..theme import C, font
from ..utils import tanggal_panjang
from .components import make_pill

DEMO_ACCOUNTS = [
    ("Administrator", "admin", "admin123", C["primary_soft"], C["primary_dark"]),
    ("Operator", "operator", "operator123", C["yellow_soft"], C["yellow_text"]),
    ("Pimpinan", "pimpinan", "pimpinan123", C["pink_soft"], C["pink_text"]),
]


class LoginView(ctk.CTkFrame):
    """Tampilan login: panel brand di kiri, formulir di kanan."""

    def __init__(self, master: Any, ctx: Any, on_success: Callable[[Any], None]) -> None:
        super().__init__(master, fg_color=C["cyan_bg"], corner_radius=0)
        self.ctx = ctx
        self.on_success = on_success
        self._password_visible = False
        self._build()

    # ------------------------------------------------------------------ layout
    def _build(self) -> None:
        # Dekorasi latar belakang (lingkaran lembut)
        deco = ctk.CTkFrame(self, fg_color="#CDEFF8", corner_radius=260, width=520, height=520)
        deco.place(relx=0.04, rely=0.02, anchor="nw")
        deco2 = ctk.CTkFrame(self, fg_color="#D2F1FA", corner_radius=200, width=400, height=400)
        deco2.place(relx=0.97, rely=0.98, anchor="se")

        card = ctk.CTkFrame(self, width=1024, height=640, fg_color=C["card"], corner_radius=28)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=0)
        card.grid_columnconfigure(1, weight=1)
        card.grid_rowconfigure(0, weight=1)

        self._build_left(card)
        self._build_right(card)
        self.after(150, self.e_username.focus_set)

    def _build_left(self, card: Any) -> None:
        left = ctk.CTkFrame(card, fg_color=C["primary"], corner_radius=22, width=400)
        left.grid(row=0, column=0, sticky="nsew", padx=(14, 0), pady=14)
        left.grid_propagate(False)
        left.grid_rowconfigure(0, weight=1)

        # Lingkaran dekoratif di panel teal
        circle1 = ctk.CTkFrame(left, width=220, height=220, corner_radius=110, fg_color="#2BAEAC")
        circle1.place(relx=1.02, rely=-0.06, anchor="ne")
        circle2 = ctk.CTkFrame(left, width=180, height=180, corner_radius=90, fg_color="#1B9795")
        circle2.place(relx=-0.12, rely=1.04, anchor="sw")

        content = ctk.CTkFrame(left, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=30, pady=26)
        content.lift()

        try:
            logo_image = Image.open(config.LOGO_PATH)
            self._logo = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(150, 150))
            logo = ctk.CTkLabel(content, image=self._logo, text="")
            logo.pack(pady=(10, 2))
        except Exception:
            ctk.CTkLabel(content, text="SIPETA", font=font(34, "bold"),
                         text_color="#FFFFFF").pack(pady=(30, 8))

        ctk.CTkLabel(content, text="SIPETA", font=font(32, "bold"),
                     text_color="#FFFFFF").pack()
        ctk.CTkLabel(content, text="Sistem Pemetaan & Pendataan UMKM",
                     font=font(12, "bold"), text_color="#D9F6F5").pack(pady=(4, 1))
        ctk.CTkLabel(content, text="Kota Pematangsiantar", font=font(11),
                     text_color="#BCEDEB").pack()

        features = ctk.CTkFrame(content, fg_color="transparent")
        features.pack(fill="x", pady=(22, 0))
        for teks in ("Peta sebaran UMKM interaktif",
                     "Data usaha terkelola dan akurat",
                     "Laporan siap ekspor Excel dan CSV"):
            row = ctk.CTkFrame(features, fg_color="transparent")
            row.pack(fill="x", pady=4)
            tick = ctk.CTkLabel(row, text="✓", width=24, height=24, corner_radius=12,
                                fg_color="#1B8D8B", text_color=C["yellow"],
                                font=font(11, "bold"))
            tick.pack(side="left")
            ctk.CTkLabel(row, text=teks, font=font(11), text_color="#E4FAF9").pack(
                side="left", padx=(10, 0))

        stats = ctk.CTkFrame(content, fg_color="#1B918F", corner_radius=14)
        stats.pack(fill="x", side="bottom")
        for index, (angka, label) in enumerate([("8", "Kecamatan"), ("53", "Kelurahan"), ("7", "Sektor")]):
            stats.grid_columnconfigure(index, weight=1)
            col = ctk.CTkFrame(stats, fg_color="transparent")
            col.grid(row=0, column=index, sticky="nsew", pady=10)
            ctk.CTkLabel(col, text=angka, font=font(18, "bold"),
                         text_color="#FFFFFF").pack()
            ctk.CTkLabel(col, text=label, font=font(9),
                         text_color="#CDEFEE").pack()

    def _build_right(self, card: Any) -> None:
        right = ctk.CTkFrame(card, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(38, 48), pady=30)
        right.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(right, fg_color="transparent")
        top_row.pack(fill="x")
        make_pill(top_row, "APLIKASI PEMETAAN UMKM", C["primary_soft"],
                  C["primary_dark"], font_size=9).pack(side="left")
        ctk.CTkLabel(top_row, text=tanggal_panjang(), font=font(10),
                     text_color=C["muted"]).pack(side="right")

        ctk.CTkLabel(right, text="Selamat Datang di SIPETA", font=font(26, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w", pady=(14, 2))
        ctk.CTkLabel(
            right,
            text="Masuk dengan akun Anda untuk mengelola data dan peta UMKM Kota Pematangsiantar.",
            font=font(12), text_color=C["muted"], justify="left", wraplength=500,
            anchor="w",
        ).pack(anchor="w")

        # Input username
        ctk.CTkLabel(right, text="Username", font=font(11, "bold"),
                     text_color=C["text"], anchor="w").pack(anchor="w", pady=(20, 5))
        self.e_username = ctk.CTkEntry(
            right, height=44, corner_radius=12, placeholder_text="Masukkan username",
            fg_color=C["card_alt"], border_width=1, border_color=C["border_strong"],
            text_color=C["navy"], placeholder_text_color=C["muted_light"],
            font=font(13),
        )
        self.e_username.pack(fill="x")

        # Input password + tombol lihat
        ctk.CTkLabel(right, text="Password", font=font(11, "bold"),
                     text_color=C["text"], anchor="w").pack(anchor="w", pady=(12, 5))
        pass_row = ctk.CTkFrame(right, fg_color="transparent")
        pass_row.pack(fill="x")
        self.e_password = ctk.CTkEntry(
            pass_row, height=44, corner_radius=12, placeholder_text="Masukkan password",
            show="•", fg_color=C["card_alt"], border_width=1, border_color=C["border_strong"],
            text_color=C["navy"], placeholder_text_color=C["muted_light"], font=font(13),
        )
        self.e_password.pack(side="left", fill="x", expand=True)
        self.btn_toggle = ctk.CTkButton(
            pass_row, text="Lihat", width=68, height=44, corner_radius=12,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(11, "bold"), command=self._toggle_password,
        )
        self.btn_toggle.pack(side="right", padx=(8, 0))

        self.lbl_error = ctk.CTkLabel(right, text="", font=font(11, "bold"),
                                      text_color=C["red_text"], anchor="w", height=24)
        self.lbl_error.pack(fill="x", pady=(6, 0))

        self.btn_login = ctk.CTkButton(
            right, text="Masuk ke Aplikasi", height=46, corner_radius=12,
            fg_color=C["primary"], hover_color=C["primary_dark"],
            text_color="#FFFFFF", font=font(13, "bold"), command=self._submit,
        )
        self.btn_login.pack(fill="x", pady=(2, 14))

        # Akun demo
        demo_head = ctk.CTkFrame(right, fg_color="transparent")
        demo_head.pack(fill="x", pady=(0, 4))
        ctk.CTkFrame(demo_head, fg_color=C["border"], height=1).pack(
            side="left", fill="x", expand=True)
        ctk.CTkLabel(demo_head, text="  Akun demo  ", font=font(9, "bold"),
                     text_color=C["muted"]).pack(side="left")
        ctk.CTkFrame(demo_head, fg_color=C["border"], height=1).pack(
            side="left", fill="x", expand=True)

        for role, username, password, bg, fg in DEMO_ACCOUNTS:
            row = ctk.CTkFrame(right, fg_color=C["card_alt"], corner_radius=10,
                               border_width=1, border_color=C["border"])
            row.pack(fill="x", pady=3)
            make_pill(row, role, bg, fg, font_size=9, min_width=74).pack(
                side="left", padx=(10, 8), pady=5)
            ctk.CTkLabel(row, text=f"{username}  /  {password}", font=font(11),
                         text_color=C["text"]).pack(side="left")
            ctk.CTkButton(
                row, text="Isi", width=48, height=26, corner_radius=8,
                fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
                text_color=C["primary_dark"], font=font(10, "bold"),
                command=lambda u=username, p=password: self._fill_demo(u, p),
            ).pack(side="right", padx=8, pady=4)

        ctk.CTkLabel(right, text=f"© 2026 Pemerintah {config.APP_CITY} · SIPETA v{config.APP_VERSION}",
                     font=font(9), text_color=C["muted_light"]).pack(side="bottom", anchor="w")

        for widget in (self.e_username, self.e_password):
            widget.bind("<Return>", self._submit)

    # ---------------------------------------------------------------- actions
    def _toggle_password(self) -> None:
        self._password_visible = not self._password_visible
        if self._password_visible:
            self.e_password.configure(show="")
            self.btn_toggle.configure(text="Tutup")
        else:
            self.e_password.configure(show="•")
            self.btn_toggle.configure(text="Lihat")

    def _fill_demo(self, username: str, password: str) -> None:
        self.e_username.delete(0, "end")
        self.e_username.insert(0, username)
        self.e_password.delete(0, "end")
        self.e_password.insert(0, password)
        self._clear_error()
        self.e_password.focus_set()

    def _show_error(self, message: str) -> None:
        self.lbl_error.configure(text=message)

    def _clear_error(self) -> None:
        self.lbl_error.configure(text="")

    def _submit(self, _event: Any = None) -> None:
        self._clear_error()
        username = self.e_username.get().strip()
        password = self.e_password.get()
        if not username or not password:
            self._show_error("Username dan password wajib diisi.")
            return
        try:
            user = self.ctx.auth.login(username, password)
        except AuthError as exc:
            self._show_error(str(exc))
            self.e_password.delete(0, "end")
            self.e_password.focus_set()
            return
        self.on_success(user)
