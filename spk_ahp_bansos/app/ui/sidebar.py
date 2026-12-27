"""Sidebar navigasi bergaya modern (teal lembut, pil aktif putih)."""

import customtkinter as ctk

from app.config import APP_VERSION, WARNA
from app.ui.icons import Ikon
from app.ui.theme import font

MENU = [
    ("dashboard", "Dashboard", "home"),
    ("kriteria", "Data Kriteria", "kriteria"),
    ("alternatif", "Data Alternatif", "alternatif"),
    ("ahp", "Penilaian AHP", "ahp"),
    ("hasil", "Hasil Ranking", "hasil"),
    ("pengaturan", "Pengaturan", "pengaturan"),
]


class TombolNav(ctk.CTkFrame):
    """Item navigasi dengan status aktif / hover."""

    def __init__(self, master, teks: str, ikon: str, perintah):
        super().__init__(master, fg_color=WARNA["teal"], corner_radius=12, height=46)
        self.pack_propagate(False)
        self._nama_ikon = ikon
        self._aktif = False
        self._hover = False
        self._perintah = perintah

        self._ikon = Ikon(self, ikon, 20, "#FFFFFF", WARNA["teal"])
        self._ikon.pack(side="left", padx=(16, 12))
        self._label = ctk.CTkLabel(self, text=teks, font=font(13, "bold"), text_color="#FFFFFF",
                                   fg_color=WARNA["teal"], anchor="w")
        self._label.pack(side="left", fill="x", expand=True)

        for widget in (self, self._ikon, self._label):
            widget.bind("<Button-1>", self._klik)
            widget.bind("<Enter>", self._masuk)
            widget.bind("<Leave>", self._keluar)
            try:
                widget.configure(cursor="hand2")
            except (ValueError, TypeError):
                pass

    def atur_aktif(self, aktif: bool):
        self._aktif = aktif
        self._terapkan()

    def _klik(self, _event=None):
        self._perintah()

    def _masuk(self, _event=None):
        self._hover = True
        self._terapkan()

    def _keluar(self, _event=None):
        self._hover = False
        self._terapkan()

    def _terapkan(self):
        if self._aktif:
            bg, fg = "#FFFFFF", WARNA["teal_tua"]
        elif self._hover:
            bg, fg = "#5FC5D0", "#FFFFFF"
        else:
            bg, fg = WARNA["teal"], "#FFFFFF"
        self.configure(fg_color=bg)
        self._label.configure(fg_color=bg, text_color=fg)
        self._ikon.gambar(self._nama_ikon, fg, bg)


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=WARNA["teal"], corner_radius=0, width=238)
        self.app = app
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self.tombol = {}

        # ---------------- logo --------------------------------------------
        logo = ctk.CTkFrame(self, fg_color="transparent")
        logo.grid(row=0, column=0, sticky="ew", padx=18, pady=(22, 6))
        logo.grid_columnconfigure(1, weight=1)
        mark = ctk.CTkFrame(logo, width=42, height=42, corner_radius=14, fg_color="#FFFFFF")
        mark.grid(row=0, column=0, rowspan=2, padx=(0, 10))
        mark.grid_propagate(False)
        Ikon(mark, "hati", 22, WARNA["teal"], "#FFFFFF").place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(logo, text="PeduliBoard", font=font(18, "bold"), text_color="#FFFFFF", anchor="w"
                     ).grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(logo, text="SPK AHP · Bantuan Sosial", font=font(10), text_color="#D8F2F4", anchor="w"
                     ).grid(row=1, column=1, sticky="w")

        ctk.CTkLabel(self, text="MENU UTAMA", font=font(10, "bold"), text_color="#C4EAED", anchor="w"
                     ).grid(row=1, column=0, sticky="w", padx=24, pady=(16, 6))

        # ---------------- menu --------------------------------------------
        wadah_menu = ctk.CTkFrame(self, fg_color="transparent")
        wadah_menu.grid(row=2, column=0, sticky="ew", padx=14)
        for kunci, teks, ikon in MENU:
            tombol = TombolNav(wadah_menu, teks, ikon, lambda k=kunci: self.app.buka(k))
            tombol.pack(fill="x", pady=3)
            self.tombol[kunci] = tombol

        # ---------------- kotak demo cepat --------------------------------
        demo = ctk.CTkFrame(self, fg_color="#5CC2CC", corner_radius=16)
        demo.grid(row=4, column=0, sticky="ew", padx=16, pady=(10, 8))
        ctk.CTkLabel(demo, text="Demo Cepat", font=font(12, "bold"), text_color="#FFFFFF", anchor="w"
                     ).pack(anchor="w", padx=14, pady=(12, 0))
        ctk.CTkLabel(demo, text="Isi 18 warga contoh sekali klik untuk mencoba aplikasi.",
                     font=font(10), text_color="#EAF9FA", anchor="w", justify="left", wraplength=170
                     ).pack(anchor="w", padx=14, pady=(2, 8))
        ctk.CTkButton(demo, text="Isi Data Dummy", command=self.app.aksi_dummy, height=32, corner_radius=10,
                      fg_color=WARNA["kuning"], hover_color="#F0BA5A", text_color="#5B4300",
                      font=font(11, "bold")).pack(fill="x", padx=12, pady=(0, 12))

        # ---------------- keluar + versi ----------------------------------
        self._tombol_keluar = TombolNav(self, "Keluar Aplikasi", "keluar", self.app.konfirmasi_keluar)
        self._tombol_keluar.grid(row=5, column=0, sticky="ew", padx=14, pady=(2, 4))
        ctk.CTkLabel(self, text=f"v{APP_VERSION} · Python OOP", font=font(10), text_color="#C4EAED"
                     ).grid(row=6, column=0, pady=(0, 14))

    def set_aktif(self, kunci: str):
        for nama, tombol in self.tombol.items():
            tombol.atur_aktif(nama == kunci)
