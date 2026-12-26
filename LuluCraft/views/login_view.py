"""Halaman Login split-screen estetik & responsif untuk aplikasi desktop LuluCraft."""
from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk

from config.theme import Paths, Theme, font_sans, font_serif
from models.user import Pengguna
from services.auth_service import AuthService
from utils.image_helper import load_circle_ctk_image, load_cover_ctk_image
from views.components import Card, Debouncer, SmoothScrollFrame, primary_button, styled_entry


class LoginView(ctk.CTkFrame):
    """Tampilan Login modern responsif dengan foto hero dinamis & tombol layar penuh."""

    def __init__(
        self,
        master,
        auth_service: AuthService,
        on_login_success: Callable[[Pengguna], None],
        on_toggle_fullscreen: Optional[Callable[[], bool]] = None,
        is_fullscreen: bool = False,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._auth = auth_service
        self._on_success = on_login_success
        self._on_toggle_fullscreen = on_toggle_fullscreen
        self._show_pw = False
        self._hero_size = (0, 0)
        self._hero_debouncer = Debouncer(self, delay_ms=100)
        self._btn_fs: Optional[ctk.CTkButton] = None

        self.grid_columnconfigure(0, weight=5, uniform="login")
        self.grid_columnconfigure(1, weight=6, uniform="login")
        self.grid_rowconfigure(0, weight=1)

        self._build_hero_panel()
        self._build_form_panel(is_fullscreen)

    def _build_hero_panel(self) -> None:
        self._left_panel = ctk.CTkFrame(self, fg_color=Theme.ANNOUNCEMENT_BAR, corner_radius=0)
        self._left_panel.grid(row=0, column=0, sticky="nsew")
        self._left_panel.grid_propagate(False)

        hero_img = load_cover_ctk_image(Paths.LOGIN_HERO, (560, 720), radius=0, centering=(0.5, 0.48))
        self._hero_label = ctk.CTkLabel(self._left_panel, text="", image=hero_img)
        self._hero_label.place(relx=0.5, rely=0.5, anchor="center", relwidth=1.0, relheight=1.0)
        self._left_panel.bind("<Configure>", self._on_hero_resize)

        # Strip teks elegan di bagian bawah gambar hero
        overlay = ctk.CTkFrame(
            self._left_panel,
            fg_color="#3B2518",
            corner_radius=14,
            border_width=1,
            border_color="#8C6D55",
        )
        overlay.place(relx=0.5, rely=0.96, anchor="s", relwidth=0.88)

        ctk.CTkLabel(
            overlay,
            text="DIBUAT DENGAN TANGAN & HATI",
            font=font_sans(9, "bold"),
            text_color="#E7C9A9",
        ).pack(anchor="w", padx=18, pady=(11, 2))

        ctk.CTkLabel(
            overlay,
            text="Kehangatan karya lokal\ndi setiap detail kecil.",
            font=font_serif(18, "bold"),
            text_color="#FAF5EC",
            justify="left",
        ).pack(anchor="w", padx=18)

        ctk.CTkLabel(
            overlay,
            text="Rajutan  •  Lilin Aromaterapi  •  Bunga Kering  •  Aksesori  •  Perca",
            font=font_sans(10),
            text_color="#DECFC0",
            wraplength=420,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(4, 12))

    def _on_hero_resize(self, _event=None) -> None:
        self._hero_debouncer.call(self._update_hero_image)

    def _update_hero_image(self) -> None:
        try:
            w = max(200, self._left_panel.winfo_width())
            h = max(200, self._left_panel.winfo_height())
            # Bulatkan ke kelipatan 32px agar cache efisien & tidak berkedip saat resize
            bw = max(224, (w // 32) * 32)
            bh = max(224, (h // 32) * 32)
            if (bw, bh) == self._hero_size:
                return
            self._hero_size = (bw, bh)
            hero_img = load_cover_ctk_image(Paths.LOGIN_HERO, (bw, bh), radius=0, centering=(0.5, 0.48))
            self._hero_label.configure(image=hero_img)
        except Exception:
            pass

    def _build_form_panel(self, is_fullscreen: bool) -> None:
        right_shell = ctk.CTkFrame(self, fg_color=Theme.BG_CREAM, corner_radius=0)
        right_shell.grid(row=0, column=1, sticky="nsew")
        right_shell.grid_columnconfigure(0, weight=1)
        right_shell.grid_rowconfigure(1, weight=1)

        # Bar atas kanan: tombol Fullscreen F11
        top_bar = ctk.CTkFrame(right_shell, fg_color="transparent", height=38)
        top_bar.grid(row=0, column=0, sticky="ew", padx=18, pady=(10, 0))
        if self._on_toggle_fullscreen:
            self._btn_fs = ctk.CTkButton(
                top_bar,
                text="🗗 Normal (F11)" if is_fullscreen else "⛶ Fullscreen (F11)",
                height=30,
                width=0,
                corner_radius=8,
                fg_color=Theme.BG_WARM_ALT,
                hover_color=Theme.BORDER,
                border_width=1,
                border_color=Theme.BORDER_DARK,
                text_color=Theme.TEXT_SECONDARY,
                font=font_sans(10, "bold"),
                cursor="hand2",
                command=self._on_toggle_fullscreen,
            )
            self._btn_fs.pack(side="right")

        # Area form bisa di-scroll jika layar sangat pendek (laptop 125%/150% DPI)
        right_scroll = SmoothScrollFrame(right_shell, fg_color=Theme.BG_CREAM, corner_radius=0)
        right_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        right_scroll.grid_columnconfigure(0, weight=1)

        card = Card(right_scroll, corner_radius=18, border_color=Theme.BORDER)
        card.grid(row=0, column=0, padx=24, pady=12, sticky="n")

        # Logo emblem bunga lili & kelinci
        logo_img = load_circle_ctk_image(Paths.LOGO_CIRCLE, 90, border_color=Theme.BORDER_DARK, border_width=2)
        ctk.CTkLabel(card, text="", image=logo_img).pack(pady=(20, 4))

        ctk.CTkLabel(
            card,
            text="LuluCraft",
            font=font_serif(28, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        ).pack()

        ctk.CTkLabel(
            card,
            text="HANDMADE  •  HEARTMADE",
            font=font_sans(9, "bold"),
            text_color=Theme.TERRACOTTA,
        ).pack(pady=(1, 10))

        ctk.CTkLabel(
            card,
            text="Masuk untuk mengelola katalog, kasir,\npesanan custom, dan stok bahan baku.",
            font=font_sans(11),
            text_color=Theme.TEXT_SECONDARY,
            justify="center",
        ).pack(padx=32, pady=(0, 14))

        # Area form
        form = ctk.CTkFrame(card, fg_color="transparent", width=340)
        form.pack(fill="x", padx=32)

        ctk.CTkLabel(form, text="Username", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 3))
        self.ent_user = styled_entry(form, placeholder="contoh: admin", width=320, height=38)
        self.ent_user.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(form, text="Password", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 3))
        pw_row = ctk.CTkFrame(form, fg_color="transparent")
        pw_row.pack(fill="x", pady=(0, 6))
        pw_row.grid_columnconfigure(0, weight=1)

        self.ent_pw = styled_entry(pw_row, placeholder="Masukkan password", show="•", width=250, height=38)
        self.ent_pw.grid(row=0, column=0, sticky="ew")

        self.btn_eye = ctk.CTkButton(
            pw_row,
            text="Lihat",
            width=64,
            height=38,
            corner_radius=8,
            fg_color=Theme.BG_WARM_ALT,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT_SECONDARY,
            font=font_sans(10, "bold"),
            cursor="hand2",
            command=self._toggle_password,
        )
        self.btn_eye.grid(row=0, column=1, padx=(6, 0))

        # Pesan error inline
        self.lbl_error = ctk.CTkLabel(
            form,
            text="",
            font=font_sans(10),
            text_color=Theme.DANGER,
            wraplength=320,
            justify="left",
        )
        self.lbl_error.pack(anchor="w", pady=(0, 6))

        primary_button(form, "Masuk ke Studio LuluCraft  →", self._do_login, height=40).pack(fill="x", pady=(0, 12))

        # Box demo akun agar dosen/penguji langsung mudah mencoba
        demo = ctk.CTkFrame(card, fg_color=Theme.BG_WARM_ALT, corner_radius=10, border_width=1, border_color=Theme.BORDER)
        demo.pack(fill="x", padx=32, pady=(0, 20))

        ctk.CTkLabel(
            demo,
            text="AKUN DEMO (KLIK UNTUK ISI OTOMATIS)",
            font=font_sans(9, "bold"),
            text_color=Theme.TEXT_MUTED,
        ).pack(pady=(8, 5))

        btn_row = ctk.CTkFrame(demo, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 10))
        btn_row.grid_columnconfigure(0, weight=1)
        btn_row.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            btn_row,
            text="Owner / Admin",
            height=32,
            corner_radius=7,
            fg_color=Theme.OLIVE_SOFT,
            hover_color="#D7DEC9",
            text_color=Theme.OLIVE,
            font=font_sans(10, "bold"),
            cursor="hand2",
            command=lambda: self._fill_demo("admin", "admin123"),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))

        ctk.CTkButton(
            btn_row,
            text="Kasir / Staf",
            height=32,
            corner_radius=7,
            fg_color=Theme.TERRACOTTA_SOFT,
            hover_color="#E8D1C4",
            text_color=Theme.TERRACOTTA,
            font=font_sans(10, "bold"),
            cursor="hand2",
            command=lambda: self._fill_demo("kasir", "kasir123"),
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        self.ent_user.bind("<Return>", lambda _e: self.ent_pw.focus_set())
        self.ent_pw.bind("<Return>", lambda _e: self._do_login())
        self.after(180, lambda: self.ent_user.focus_set())

    def sync_fullscreen_button(self, is_fullscreen: bool) -> None:
        if self._btn_fs is not None:
            self._btn_fs.configure(
                text="🗗 Normal (F11)" if is_fullscreen else "⛶ Fullscreen (F11)"
            )

    def _toggle_password(self) -> None:
        self._show_pw = not self._show_pw
        self.ent_pw.configure(show="" if self._show_pw else "•")
        self.btn_eye.configure(text="Semb." if self._show_pw else "Lihat")

    def _fill_demo(self, username: str, password: str) -> None:
        self.ent_user.delete(0, "end")
        self.ent_user.insert(0, username)
        self.ent_pw.delete(0, "end")
        self.ent_pw.insert(0, password)
        self.lbl_error.configure(text="")

    def _do_login(self) -> None:
        username = self.ent_user.get()
        password = self.ent_pw.get()
        try:
            user = self._auth.login(username, password)
        except ValueError as err:
            self.lbl_error.configure(text=f"• {err}")
            return
        self.lbl_error.configure(text="")
        self._on_success(user)
