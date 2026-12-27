"""Jendela utama aplikasi PeduliBoard beserta router halaman."""

import sys
import tkinter as tk

import customtkinter as ctk

from app.config import APP_NAME, APP_SUBTITLE, DATA_DIR, DB_PATH, WARNA
from app.services.spk_service import SPKService
from app.ui.icons import Ikon
from app.ui.pages.ahp import HalamanAHP
from app.ui.pages.alternatif import HalamanAlternatif
from app.ui.pages.dashboard import HalamanDashboard
from app.ui.pages.hasil import HalamanHasil
from app.ui.pages.kriteria import HalamanKriteria
from app.ui.pages.pengaturan import HalamanPengaturan
from app.ui.sidebar import Sidebar
from app.ui.theme import font
from app.ui.widgets import konfirmasi

HALAMAN = {
    "dashboard": HalamanDashboard,
    "kriteria": HalamanKriteria,
    "alternatif": HalamanAlternatif,
    "ahp": HalamanAHP,
    "hasil": HalamanHasil,
    "pengaturan": HalamanPengaturan,
}


class Aplikasi(ctk.CTk):
    """Kelas utama (root window) aplikasi desktop SPK AHP Penerima Bansos."""

    def __init__(self):
        super().__init__()
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        ctk.set_appearance_mode("light")

        self.title(f"{APP_NAME} — {APP_SUBTITLE}")
        self.configure(fg_color=WARNA["latar"])
        self.geometry("1360x820")
        self.minsize(1120, 700)

        self._layar_penuh = False
        self._toast = None
        self._halaman = {}
        self._halaman_aktif = None

        self.layanan = SPKService(DB_PATH)
        self._pasang_ikon()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, self)
        self.sidebar.grid(row=0, column=0, sticky="nsw")

        self.utama = ctk.CTkFrame(self, fg_color="transparent")
        self.utama.grid(row=0, column=1, sticky="nsew")
        self.utama.grid_columnconfigure(0, weight=1)
        self.utama.grid_rowconfigure(1, weight=1)

        self._bangun_header()

        self.konten = ctk.CTkFrame(self.utama, fg_color="transparent")
        self.konten.grid(row=1, column=0, sticky="nsew", padx=22, pady=(0, 16))
        self.konten.grid_columnconfigure(0, weight=1)
        self.konten.grid_rowconfigure(0, weight=1)

        self.bind("<F11>", self._toggle_layar_penuh)
        self.bind("<Escape>", self._keluar_layar_penuh)
        self.protocol("WM_DELETE_WINDOW", self._tutup)

        self.buka("dashboard")
        self.after(60, self._maksimalkan)

    # ------------------------------------------------------------- header
    def _bangun_header(self):
        header = ctk.CTkFrame(self.utama, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 12))
        header.grid_columnconfigure(0, weight=1)

        kiri = ctk.CTkFrame(header, fg_color="transparent")
        kiri.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(kiri, text="Halo, Admin!", font=font(23, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).pack(anchor="w")
        self._label_tanggal = ctk.CTkLabel(kiri, text="", font=font(11), text_color=WARNA["teks_lembut"], anchor="w")
        self._label_tanggal.pack(anchor="w")

        kanan = ctk.CTkFrame(header, fg_color="transparent")
        kanan.grid(row=0, column=1, sticky="e")

        # kotak pencarian warga
        kotak_cari = ctk.CTkFrame(kanan, fg_color="#FFFFFF", corner_radius=19, width=270, height=42,
                                  border_width=1, border_color=WARNA["garis"])
        kotak_cari.pack(side="left", padx=(0, 12))
        kotak_cari.grid_propagate(False)
        kotak_cari.grid_rowconfigure(0, weight=1)
        kotak_cari.grid_columnconfigure(1, weight=1)
        Ikon(kotak_cari, "cari", 16, WARNA["teks_lembut"], "#FFFFFF").grid(row=0, column=0, padx=(14, 8))
        self._entry_cari = ctk.CTkEntry(kotak_cari, placeholder_text="Cari nama atau NIK warga...",
                                        fg_color="transparent", border_width=0, font=font(12),
                                        text_color=WARNA["teks"], height=32, width=100)
        self._entry_cari.grid(row=0, column=1, sticky="ew", padx=(0, 12))
        self._entry_cari.bind("<Return>", self._cari_warga)

        # chip profil
        profil = ctk.CTkFrame(kanan, fg_color="#FFFFFF", corner_radius=21, border_width=1,
                              border_color=WARNA["garis"])
        profil.pack(side="left")
        ctk.CTkLabel(profil, text="AD", width=34, height=34, corner_radius=17, fg_color=WARNA["teal_muda"],
                     text_color=WARNA["teal_tua"], font=font(12, "bold")).pack(side="left", padx=(5, 8), pady=4)
        teks_profil = ctk.CTkFrame(profil, fg_color="transparent")
        teks_profil.pack(side="left", padx=(0, 14), pady=4)
        ctk.CTkLabel(teks_profil, text="Admin Desa", font=font(12, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).pack(anchor="w")
        ctk.CTkLabel(teks_profil, text="Operator SPK", font=font(10), text_color=WARNA["teks_lembut"], anchor="w"
                     ).pack(anchor="w")

    def perbarui_header(self):
        try:
            teks = (f"{self.layanan.waktu_sekarang()}   ·   "
                    f"{self.layanan.jumlah_alternatif()} calon penerima terdaftar")
            self._label_tanggal.configure(text=teks)
        except tk.TclError:
            pass

    def _cari_warga(self, _event=None):
        teks = self._entry_cari.get().strip()
        halaman = self._halaman.get("alternatif")
        if halaman is None:
            halaman = HALAMAN["alternatif"](self.konten, self)
            self._halaman["alternatif"] = halaman
        halaman.set_cari(teks)
        self.buka("alternatif")

    # ------------------------------------------------------------- router
    def buka(self, nama: str):
        if nama not in self._halaman:
            self._halaman[nama] = HALAMAN[nama](self.konten, self)
        for kunci, frame in self._halaman.items():
            if kunci != nama:
                frame.grid_forget()
        halaman = self._halaman[nama]
        halaman.grid(row=0, column=0, sticky="nsew")
        self._halaman_aktif = nama
        self.sidebar.set_aktif(nama)
        halaman.on_show()
        self.perbarui_header()

    def aksi_dummy(self):
        jumlah = self.layanan.isi_data_dummy()
        halaman = self._halaman.get(self._halaman_aktif)
        if halaman is not None:
            halaman.on_show()
        self.perbarui_header()
        if jumlah > 0:
            self.toast(f"{jumlah} data dummy berhasil ditambahkan.")
        else:
            self.toast("Semua data dummy sudah terdaftar.", "info")

    # -------------------------------------------------------------- toast
    def toast(self, pesan: str, jenis: str = "sukses"):
        pilihan = {
            "sukses": ("#2F8F9B", "centang"),
            "info": (WARNA["biru_tua"], "info"),
            "error": ("#C9504C", "peringatan"),
        }
        warna, ikon = pilihan.get(jenis, pilihan["sukses"])
        if self._toast is not None:
            try:
                self._toast.destroy()
            except tk.TclError:
                pass
        frame = ctk.CTkFrame(self.utama, fg_color=warna, corner_radius=16)
        Ikon(frame, ikon, 16, "#FFFFFF", warna).pack(side="left", padx=(14, 8), pady=10)
        ctk.CTkLabel(frame, text=pesan, font=font(12, "bold"), text_color="#FFFFFF").pack(
            side="left", padx=(0, 16), pady=10)
        frame.place(relx=0.5, rely=1.0, y=-24, anchor="s")
        frame.lift()
        self._toast = frame
        self.after(3200, lambda f=frame: self._hapus_toast(f))

    def _hapus_toast(self, frame):
        try:
            frame.destroy()
        except tk.TclError:
            pass
        if self._toast is frame:
            self._toast = None

    # ---------------------------------------------------- jendela & layar
    def _maksimalkan(self):
        try:
            if sys.platform.startswith("win"):
                self.state("zoomed")
            else:
                self.attributes("-zoomed", True)
        except tk.TclError:
            try:
                self.state("zoomed")
            except tk.TclError:
                pass

    def _toggle_layar_penuh(self, _event=None):
        self._layar_penuh = not self._layar_penuh
        try:
            self.attributes("-fullscreen", self._layar_penuh)
        except tk.TclError:
            pass

    def _keluar_layar_penuh(self, _event=None):
        if self._layar_penuh:
            self._layar_penuh = False
            try:
                self.attributes("-fullscreen", False)
            except tk.TclError:
                pass

    def konfirmasi_keluar(self):
        if konfirmasi(self, "Keluar dari Aplikasi?",
                      "Pastikan seluruh perubahan sudah tersimpan. Aplikasi akan ditutup.", "Ya, Keluar"):
            self._tutup()

    def _tutup(self):
        try:
            self.layanan.tutup()
        finally:
            self.destroy()

    # -------------------------------------------------------- ikon jendela
    def _pasang_ikon(self):
        try:
            from PIL import Image, ImageDraw, ImageTk
            gambar = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            kanvas = ImageDraw.Draw(gambar)
            kanvas.rounded_rectangle((2, 2, 62, 62), radius=16, fill=WARNA["teal"])
            kanvas.ellipse((14, 16, 35, 37), fill="white")
            kanvas.ellipse((29, 16, 50, 37), fill="white")
            kanvas.polygon([(17, 30), (47, 30), (32, 52)], fill="white")
            self._ikon_jendela = ImageTk.PhotoImage(gambar)
            self.iconphoto(True, self._ikon_jendela)
        except Exception:
            pass
