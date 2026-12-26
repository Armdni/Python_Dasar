"""Halaman Login modern 2-panel dengan tombol isi cepat akun demo & toggle tema."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

import config
from models.user import User
from services.auth_service import AuthService
from utils.image_utils import generate_app_assets, load_resized_image
from utils.theme import ThemeManager


class LoginView(ctk.CTkFrame):
    """Antarmuka autentikasi modern responsif untuk SI-PETA UMKM Pematangsiantar."""

    def __init__(
        self,
        master: ctk.CTk,
        theme: ThemeManager,
        auth_service: AuthService,
        on_login_success: Callable[[User], None],
        on_theme_change: Callable[[str], None],
    ) -> None:
        super().__init__(master, fg_color=theme.colors["bg"])
        self.theme = theme
        self.auth_service = auth_service
        self.on_login_success = on_login_success
        self.on_theme_change = on_theme_change
        self._show_pwd = False

        c = self.theme.colors
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=6)

        # Panel Kiri: Branding Kota Pematangsiantar
        self.left_panel = ctk.CTkFrame(self, fg_color=c["sidebar"], corner_radius=0)
        self.left_panel.grid(row=0, column=0, sticky="nsew")
        self.left_panel.grid_rowconfigure(0, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        brand_box = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        brand_box.grid(row=0, column=0, padx=48, pady=40, sticky="w")

        logo_path, _ = generate_app_assets()
        logo_pil = load_resized_image(logo_path, (82, 82))
        if logo_pil is not None:
            self._logo_img = ctk.CTkImage(light_image=logo_pil, dark_image=logo_pil, size=(82, 82))
            ctk.CTkLabel(brand_box, image=self._logo_img, text="").pack(anchor="w", pady=(0, 20))

        ctk.CTkLabel(
            brand_box,
            text=config.APP_NAME,
            font=(config.FONT_FAMILY, 26, "bold"),
            text_color="#FFFFFF",
            justify="left",
            wraplength=420,
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_box,
            text=f"{config.APP_SUBTITLE}\n{config.APP_CITY}, {config.APP_PROVINCE}",
            font=(config.FONT_FAMILY, 13),
            text_color="#94A3B8",
            justify="left",
        ).pack(anchor="w", pady=(10, 26))

        highlights = [
            "●  Pemetaan interaktif 8 Kecamatan Kota Pematangsiantar",
            "●  Dashboard analitik KPI & grafik visual modern",
            "●  Analisis radius & jarak terdekat (Rumus Haversine)",
            "●  Ekspor laporan lengkap ke PDF, Excel, CSV & HTML",
        ]
        for text in highlights:
            ctk.CTkLabel(
                brand_box,
                text=text,
                font=(config.FONT_FAMILY, 12),
                text_color="#CBD5E1",
                anchor="w",
            ).pack(anchor="w", pady=4)

        footer_badge = ctk.CTkFrame(brand_box, fg_color="#1E293B", corner_radius=10)
        footer_badge.pack(anchor="w", pady=(32, 0))
        ctk.CTkLabel(
            footer_badge,
            text=f"  Arsitektur Python OOP • v{config.APP_VERSION} • Tekan F11 untuk Fullscreen  ",
            font=(config.FONT_FAMILY, 10),
            text_color="#5EEAD4",
            height=30,
        ).pack(padx=6)

        # Panel Kanan: Form Login
        self.right_panel = ctk.CTkFrame(self, fg_color=c["bg"], corner_radius=0)
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        top_bar = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=28, pady=20)
        self._theme_btn = ctk.CTkButton(
            top_bar,
            text="🌙 Mode Gelap" if not theme.is_dark else "☀ Mode Terang",
            width=126,
            height=32,
            corner_radius=8,
            fg_color=c["surface"],
            border_color=c["border"],
            border_width=1,
            text_color=c["text"],
            hover_color=c["surface_alt"],
            command=self._toggle_theme,
        )
        self._theme_btn.pack(side="right")

        self.card = ctk.CTkFrame(
            self.right_panel,
            fg_color=c["surface"],
            border_color=c["border"],
            border_width=1,
            corner_radius=18,
            width=410,
        )
        self.card.grid(row=1, column=0, padx=32, pady=(0, 36))

        inner = ctk.CTkFrame(self.card, fg_color="transparent")
        inner.pack(padx=34, pady=32, fill="both", expand=True)

        self._heading = ctk.CTkLabel(
            inner, text="Masuk ke Sistem", font=(config.FONT_FAMILY, 22, "bold"), text_color=c["text"]
        )
        self._heading.pack(anchor="w")
        self._sub = ctk.CTkLabel(
            inner,
            text="Gunakan akun Anda untuk mengelola dan memetakan UMKM.",
            font=(config.FONT_FAMILY, 11),
            text_color=c["text_muted"],
        )
        self._sub.pack(anchor="w", pady=(2, 20))

        self._lbl_user = ctk.CTkLabel(
            inner, text="Username", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]
        )
        self._lbl_user.pack(anchor="w", pady=(0, 4))
        self.entry_user = ctk.CTkEntry(
            inner,
            placeholder_text="Contoh: admin",
            height=42,
            corner_radius=10,
            font=(config.FONT_FAMILY, 12),
        )
        self.entry_user.pack(fill="x", pady=(0, 14))

        self._lbl_pwd = ctk.CTkLabel(
            inner, text="Password", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]
        )
        self._lbl_pwd.pack(anchor="w", pady=(0, 4))
        pwd_row = ctk.CTkFrame(inner, fg_color="transparent")
        pwd_row.pack(fill="x", pady=(0, 8))
        pwd_row.grid_columnconfigure(0, weight=1)
        self.entry_pwd = ctk.CTkEntry(
            pwd_row,
            placeholder_text="Masukkan password",
            show="•",
            height=42,
            corner_radius=10,
            font=(config.FONT_FAMILY, 12),
        )
        self.entry_pwd.grid(row=0, column=0, sticky="ew")
        self._eye_btn = ctk.CTkButton(
            pwd_row,
            text="👁",
            width=42,
            height=42,
            corner_radius=10,
            fg_color=c["surface_alt"],
            border_color=c["border"],
            border_width=1,
            text_color=c["text"],
            hover_color=c["border"],
            command=self._toggle_pwd,
        )
        self._eye_btn.grid(row=0, column=1, padx=(6, 0))

        self.error_lbl = ctk.CTkLabel(
            inner,
            text="",
            font=(config.FONT_FAMILY, 11),
            text_color=c["danger"],
            height=20,
        )
        self.error_lbl.pack(anchor="w", pady=(2, 8))

        self.login_btn = ctk.CTkButton(
            inner,
            text="Masuk ke Dashboard  →",
            height=44,
            corner_radius=10,
            font=(config.FONT_FAMILY, 13, "bold"),
            fg_color=c["primary"],
            hover_color=c["primary_hover"],
            command=self._submit,
        )
        self.login_btn.pack(fill="x", pady=(0, 18))

        # Akun demo cepat (sangat membantu dosen saat menguji aplikasi)
        self.demo_box = ctk.CTkFrame(inner, fg_color=c["surface_alt"], corner_radius=12, border_width=1, border_color=c["border"])
        self.demo_box.pack(fill="x")
        ctk.CTkLabel(
            self.demo_box,
            text="Akses Cepat Akun Demo (Klik untuk mengisi):",
            font=(config.FONT_FAMILY, 10, "bold"),
            text_color=c["text_muted"],
        ).pack(anchor="w", padx=12, pady=(10, 6))

        btn_row = ctk.CTkFrame(self.demo_box, fg_color="transparent")
        btn_row.pack(fill="x", padx=10, pady=(0, 10))
        btn_row.grid_columnconfigure((0, 1, 2), weight=1)

        demos = [
            ("Admin", "admin", "admin123", "#EF4444"),
            ("Surveyor", "surveyor", "surveyor123", "#0EA5E9"),
            ("Pimpinan", "pimpinan", "pimpinan123", "#8B5CF6"),
        ]
        for idx, (label, u, p, col) in enumerate(demos):
            ctk.CTkButton(
                btn_row,
                text=label,
                height=30,
                corner_radius=8,
                font=(config.FONT_FAMILY, 11, "bold"),
                fg_color=col,
                hover_color=col,
                command=lambda un=u, pw=p: self._fill_demo(un, pw),
            ).grid(row=0, column=idx, padx=3, sticky="ew")

        self.entry_user.insert(0, "admin")
        self.entry_pwd.insert(0, "admin123")
        self.entry_user.bind("<Return>", lambda _e: self.entry_pwd.focus())
        self.entry_pwd.bind("<Return>", lambda _e: self._submit())
        self.after(150, self.login_btn.focus_set)

    def _toggle_pwd(self) -> None:
        self._show_pwd = not self._show_pwd
        self.entry_pwd.configure(show="" if self._show_pwd else "•")

    def _fill_demo(self, username: str, password: str) -> None:
        self.entry_user.delete(0, "end")
        self.entry_user.insert(0, username)
        self.entry_pwd.delete(0, "end")
        self.entry_pwd.insert(0, password)
        self.error_lbl.configure(text="")

    def _toggle_theme(self) -> None:
        new_mode = self.theme.toggle()
        self.on_theme_change(new_mode)
        self._apply_theme()

    def _apply_theme(self) -> None:
        c = self.theme.colors
        self.configure(fg_color=c["bg"])
        self.right_panel.configure(fg_color=c["bg"])
        self.card.configure(fg_color=c["surface"], border_color=c["border"])
        self._heading.configure(text_color=c["text"])
        self._sub.configure(text_color=c["text_muted"])
        self._lbl_user.configure(text_color=c["text"])
        self._lbl_pwd.configure(text_color=c["text"])
        self._eye_btn.configure(fg_color=c["surface_alt"], border_color=c["border"], text_color=c["text"])
        self.demo_box.configure(fg_color=c["surface_alt"], border_color=c["border"])
        self._theme_btn.configure(
            text="🌙 Mode Gelap" if not self.theme.is_dark else "☀ Mode Terang",
            fg_color=c["surface"],
            border_color=c["border"],
            text_color=c["text"],
        )

    def _submit(self) -> None:
        ok, msg, user = self.auth_service.login(self.entry_user.get(), self.entry_pwd.get())
        if not ok or user is None:
            self.error_lbl.configure(text=msg)
            return
        self.error_lbl.configure(text="")
        self.on_login_success(user)
