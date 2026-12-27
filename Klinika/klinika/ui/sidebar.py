"""Sidebar navigasi kiri: merek Klinika, menu per peran, dan kartu pengguna."""
import customtkinter as ctk

from ..config import short_name
from .theme import BORDER, CARD, DANGER, DANGER_BG, DANGER_HOVER, MUTED, PRIMARY, SOFT, SOFT_2, TEXT, font
from .widgets import MicroscopeLogo, avatar


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, width=256, fg_color=CARD, corner_radius=0)
        self.app = app
        self.grid_propagate(False)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.grid(row=0, column=0, sticky="nsew")
        ctk.CTkFrame(self, width=1, fg_color=BORDER).place(relx=1.0, rely=0.0, relheight=1.0, anchor="ne")

        # --- merek
        brand = ctk.CTkFrame(inner, fg_color="transparent")
        brand.pack(fill="x", padx=18, pady=(20, 4))
        logo_holder = ctk.CTkFrame(brand, fg_color=SOFT, corner_radius=14)
        logo_holder.pack(side="left")
        MicroscopeLogo(logo_holder, size=40, bg=SOFT, main=PRIMARY, light="#9CC2FF", dark="#0B2B5B").pack(
            padx=5, pady=5)
        titles = ctk.CTkFrame(brand, fg_color="transparent")
        titles.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(titles, text="Klinika", font=font(20, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(titles, text="Clinic Management", font=font(10), text_color=MUTED, anchor="w").pack(fill="x")

        ctk.CTkLabel(inner, text="MENU UTAMA", font=font(10, "bold"), text_color=MUTED, anchor="w").pack(
            fill="x", padx=24, pady=(18, 6))

        # --- navigasi
        nav = ctk.CTkFrame(inner, fg_color="transparent")
        nav.pack(fill="x", padx=12)
        self._buttons = {}
        for key in app.visible_pages():
            meta = app.page_meta(key)
            btn = ctk.CTkButton(
                nav, text=f"  {meta['icon']}   {meta['label']}", anchor="w", height=42, corner_radius=11,
                fg_color="transparent", hover_color=SOFT_2, text_color=MUTED, font=font(13),
                command=lambda k=key: self.app.navigate(k),
            )
            btn.pack(fill="x", pady=3)
            self._buttons[key] = btn

        # --- kartu jam layanan (di atas kartu pengguna)
        hours = ctk.CTkFrame(inner, fg_color=SOFT, corner_radius=12)
        hours.pack(side="bottom", fill="x", padx=14, pady=(0, 10))
        ctk.CTkLabel(hours, text="🕗  Jam Layanan", font=font(11, "bold"), text_color=PRIMARY, anchor="w").pack(
            fill="x", padx=12, pady=(9, 0))
        ctk.CTkLabel(hours, text="Senin – Sabtu · 08.00 – 20.00", font=font(11), text_color=MUTED, anchor="w").pack(
            fill="x", padx=12, pady=(0, 9))

        # --- kartu pengguna
        user = app.user
        card = ctk.CTkFrame(inner, fg_color=SOFT_2, corner_radius=14, border_width=1, border_color=BORDER)
        card.pack(side="bottom", fill="x", padx=14, pady=(0, 14))
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(10, 6))
        avatar(top, user.initials, size=36, bg=SOFT, fg=PRIMARY, font_size=12).pack(side="left")
        info = ctk.CTkFrame(top, fg_color="transparent")
        info.pack(side="left", padx=(9, 0), fill="x", expand=True)
        ctk.CTkLabel(info, text=short_name(user.full_name, 17), font=font(12, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(info, text=user.role_label, font=font(11), text_color=PRIMARY, anchor="w").pack(fill="x")
        ctk.CTkButton(card, text="⏻  Keluar", height=34, corner_radius=9, font=font(12, "bold"),
                      fg_color=DANGER_BG, hover_color=DANGER_HOVER, text_color=DANGER,
                      command=self.app.logout).pack(fill="x", padx=10, pady=(0, 10))

    def set_active(self, key):
        for page_key, btn in self._buttons.items():
            if page_key == key:
                btn.configure(fg_color=SOFT, hover_color=SOFT, text_color=PRIMARY, font=font(13, "bold"))
            else:
                btn.configure(fg_color="transparent", hover_color=SOFT_2, text_color=MUTED, font=font(13))
