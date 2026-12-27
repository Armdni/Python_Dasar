"""Top bar: judul halaman, tanggal, tombol layar penuh, dan identitas pengguna."""
from datetime import date

import customtkinter as ctk

from ..config import short_name, tanggal_indonesia
from .theme import BG, BORDER, CARD, MUTED, PRIMARY, SOFT, TEXT, font
from .widgets import avatar


class TopBar(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, height=82, fg_color=BG, corner_radius=0)
        self.app = app
        self.grid_propagate(False)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w", padx=(26, 10))
        self.title_lbl = ctk.CTkLabel(left, text="Dashboard", font=font(21, "bold"), text_color=TEXT, anchor="w")
        self.title_lbl.pack(anchor="w")
        self.sub_lbl = ctk.CTkLabel(left, text="", font=font(11), text_color=MUTED, anchor="w")
        self.sub_lbl.pack(anchor="w", pady=(2, 0))

        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e", padx=(10, 26))

        date_chip = ctk.CTkFrame(right, fg_color=CARD, corner_radius=11, border_width=1, border_color=BORDER)
        date_chip.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(date_chip, text=f"📅  {tanggal_indonesia(date.today())}", font=font(11, "bold"),
                     text_color=TEXT).pack(padx=13, pady=8)

        self.fs_btn = ctk.CTkButton(right, text="🖥  Layar Penuh", command=app.toggle_fullscreen, width=136,
                                    height=36, corner_radius=11, font=font(11, "bold"), fg_color=CARD,
                                    hover_color=SOFT, text_color=PRIMARY, border_width=1, border_color=BORDER)
        self.fs_btn.pack(side="left", padx=(0, 10))

        user = app.user
        user_chip = ctk.CTkFrame(right, fg_color=CARD, corner_radius=11, border_width=1, border_color=BORDER)
        user_chip.pack(side="left")
        avatar(user_chip, user.initials, size=28, bg=SOFT, fg=PRIMARY, font_size=10).pack(
            side="left", padx=(8, 7), pady=6)
        info = ctk.CTkFrame(user_chip, fg_color="transparent")
        info.pack(side="left", padx=(0, 12))
        ctk.CTkLabel(info, text=short_name(user.full_name, 16), font=font(11, "bold"), text_color=TEXT,
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(info, text=user.role_label, font=font(10), text_color=MUTED, anchor="w").pack(anchor="w")

        ctk.CTkFrame(self, height=1, fg_color=BORDER).grid(row=1, column=0, columnspan=2, sticky="ew")

    def set_page(self, title, subtitle):
        self.title_lbl.configure(text=title)
        self.sub_lbl.configure(text=subtitle)

    def set_fullscreen(self, active):
        if active:
            self.fs_btn.configure(text="✕  Keluar Fullscreen", width=160)
        else:
            self.fs_btn.configure(text="🖥  Layar Penuh", width=136)
