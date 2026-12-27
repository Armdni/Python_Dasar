"""Komponen UI yang dapat digunakan ulang (reusable widgets)."""

import tkinter as tk

import customtkinter as ctk

from app.config import FONT_KELUARGA, WARNA
from app.ui.icons import Ikon
from app.ui.theme import font


# ---------------------------------------------------------------------------
# Kartu & lencana
# ---------------------------------------------------------------------------
class Kartu(ctk.CTkFrame):
    """Kartu putih bersudut membulat dengan garis tepi lembut."""

    def __init__(self, master, **kwargs):
        kwargs.setdefault("fg_color", WARNA["kartu"])
        kwargs.setdefault("corner_radius", 20)
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", WARNA["garis"])
        super().__init__(master, **kwargs)


class Lencana(ctk.CTkLabel):
    """Label pil berwarna untuk status / tipe."""

    def __init__(self, master, teks: str, warna_teks: str, warna_latar: str, ukuran: int = 11):
        lebar = max(44, int(len(teks) * ukuran * 0.68) + 24)
        super().__init__(master, text=teks, fg_color=warna_latar, text_color=warna_teks,
                         corner_radius=11, height=23, width=lebar, font=font(ukuran, "bold"))


class Avatar(ctk.CTkLabel):
    """Lingkaran inisial untuk profil / peringkat."""

    def __init__(self, master, teks: str, ukuran: int = 42, warna_latar: str = WARNA["biru_muda"],
                 warna_teks: str = WARNA["biru_tua"], ukuran_font: int = 14):
        super().__init__(master, text=teks, width=ukuran, height=ukuran, corner_radius=ukuran // 2,
                         fg_color=warna_latar, text_color=warna_teks, font=font(ukuran_font, "bold"))


class Tombol(ctk.CTkButton):
    """Tombol standar aplikasi dengan gaya konsisten."""

    def __init__(self, master, teks: str, perintah=None, jenis: str = "utama",
                 tinggi: int = 38, lebar: int = 0, ukuran_font: int = 12, radius: int = 11):
        gaya = {
            "utama": (WARNA["teal"], WARNA["teal_hover"], "#FFFFFF"),
            "biru": (WARNA["biru_muda"], "#D9E8FD", WARNA["biru_tua"]),
            "kuning": (WARNA["kuning"], "#F0BA5A", "#5B4300"),
            "redup": (WARNA["latar_bar"], "#DCE7EF", WARNA["teks"]),
            "bahaya": (WARNA["merah_muda"], "#FADADA", WARNA["merah_teks"]),
            "putih": ("#FFFFFF", "#EAF7F8", WARNA["teal_tua"]),
        }[jenis]
        kwargs = dict(text=teks, command=perintah, fg_color=gaya[0], hover_color=gaya[1],
                      text_color=gaya[2], height=tinggi, corner_radius=radius,
                      font=font(ukuran_font, "bold"))
        if lebar:
            kwargs["width"] = lebar
        super().__init__(master, **kwargs)


# ---------------------------------------------------------------------------
# Kartu statistik
# ---------------------------------------------------------------------------
class KartuStatistik(Kartu):
    def __init__(self, master, judul: str, nilai: str, sub: str, ikon: str,
                 warna_bubble: str, warna_ikon: str, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(1, weight=1)
        bubble = ctk.CTkFrame(self, width=48, height=48, corner_radius=15, fg_color=warna_bubble)
        bubble.grid(row=0, column=0, rowspan=3, padx=(16, 12), pady=16)
        bubble.grid_propagate(False)
        Ikon(bubble, ikon, 22, warna_ikon, warna_bubble).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(self, text=judul, font=font(11), text_color=WARNA["teks_lembut"], anchor="w"
                     ).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=(14, 0))
        ctk.CTkLabel(self, text=nilai, font=font(21, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=1, column=1, sticky="w", padx=(0, 12))
        ctk.CTkLabel(self, text=sub, font=font(11), text_color=WARNA["teks_lembut"], anchor="w"
                     ).grid(row=2, column=1, sticky="w", padx=(0, 12), pady=(0, 14))


# ---------------------------------------------------------------------------
# Grafik batang horizontal (Canvas murni, tanpa library tambahan)
# ---------------------------------------------------------------------------
def kotak_bulat(canvas: tk.Canvas, x1, y1, x2, y2, r, **kwargs):
    """Menggambar persegi panjang bersudut membulat menggunakan polygon halus."""
    if x2 < x1:
        x1, x2 = x2, x1
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    titik = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
             x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(titik, smooth=True, **kwargs)


class GrafikBatang(tk.Canvas):
    """Grafik batang horizontal responsif.

    data: list of (label, nilai_bar, teks_nilai)
    """

    def __init__(self, master, data: list, bg: str = "#FFFFFF", warna: str = WARNA["teal"],
                 warna_track: str = WARNA["latar_bar"], tinggi_baris: int = 34,
                 lebar_label: int = 132, ukuran_font: int = 10, **kwargs):
        self._data = list(data)
        self._warna = warna
        self._track = warna_track
        self._tinggi_baris = tinggi_baris
        self._lebar_label = lebar_label
        self._ukuran_font = ukuran_font
        tinggi = max(tinggi_baris, len(self._data) * tinggi_baris + 6)
        super().__init__(master, height=tinggi, bg=bg, highlightthickness=0, bd=0, **kwargs)
        self.bind("<Configure>", lambda _e: self._gambar())

    def _gambar(self):
        self.delete("all")
        lebar = self.winfo_width()
        if lebar <= 1:
            lebar = max(self.winfo_reqwidth(), 320)
        if not self._data:
            return
        maks = max((d[1] for d in self._data), default=1) or 1
        teks_lembut = WARNA["teks_lembut"]
        teks_gelap = WARNA["teks"]
        for idx, (label, nilai, teks) in enumerate(self._data):
            y_tengah = 4 + idx * self._tinggi_baris + self._tinggi_baris / 2
            self.create_text(2, y_tengah, text=label, anchor="w", fill=teks_lembut,
                             font=(FONT_KELUARGA, self._ukuran_font))
            x0 = self._lebar_label
            x1 = max(x0 + 40, lebar - 58)
            y1, y2 = y_tengah - 5, y_tengah + 5
            kotak_bulat(self, x0, y1, x1, y2, 5, fill=self._track, outline="")
            proporsi = max(0.0, min(1.0, float(nilai) / maks))
            if proporsi > 0:
                lebar_isi = max(10, proporsi * (x1 - x0))
                kotak_bulat(self, x0, y1, min(x1, x0 + lebar_isi), y2, 5, fill=self._warna, outline="")
            self.create_text(lebar - 4, y_tengah, text=teks, anchor="e", fill=teks_gelap,
                             font=(FONT_KELUARGA, self._ukuran_font, "bold"))


# ---------------------------------------------------------------------------
# Kondisi kosong (empty state)
# ---------------------------------------------------------------------------
class KondisiKosong(ctk.CTkFrame):
    def __init__(self, master, ikon: str, judul: str, sub: str, latar: str = WARNA["kartu"]):
        super().__init__(master, fg_color=latar, corner_radius=20)
        self.grid_columnconfigure(0, weight=1)
        bubble = ctk.CTkFrame(self, width=84, height=84, corner_radius=28, fg_color=WARNA["teal_muda"])
        bubble.grid(row=0, column=0, pady=(34, 12))
        bubble.grid_propagate(False)
        Ikon(bubble, ikon, 38, WARNA["teal"], WARNA["teal_muda"]).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(self, text=judul, font=font(16, "bold"), text_color=WARNA["teks"]).grid(row=1, column=0)
        ctk.CTkLabel(self, text=sub, font=font(12), text_color=WARNA["teks_lembut"]).grid(row=2, column=0, pady=(4, 12))
        self.kotak_tombol = ctk.CTkFrame(self, fg_color="transparent")
        self.kotak_tombol.grid(row=3, column=0, pady=(0, 30))


# ---------------------------------------------------------------------------
# Dialog dasar (modal, terpusat di atas jendela induk)
# ---------------------------------------------------------------------------
class DialogDasar(ctk.CTkToplevel):
    def __init__(self, parent, judul: str, lebar: int, tinggi: int):
        super().__init__(parent)
        self.withdraw()
        self.title(judul)
        self.configure(fg_color=WARNA["latar"])
        self.resizable(False, False)
        try:
            self.transient(parent)
        except tk.TclError:
            pass
        self._induk = parent.winfo_toplevel()
        self._lebar = lebar
        self._tinggi = tinggi
        self.hasil = None

    def tampilkan(self):
        """Menampilkan dialog secara modal dan menunggu hingga ditutup."""
        self.update_idletasks()
        layar_w = self.winfo_screenwidth()
        layar_h = self.winfo_screenheight()
        lebar = min(self._lebar, layar_w - 40)
        tinggi = min(self._tinggi, layar_h - 80)
        induk = self._induk
        try:
            x = induk.winfo_rootx() + (induk.winfo_width() - lebar) // 2
            y = induk.winfo_rooty() + (induk.winfo_height() - tinggi) // 2
        except tk.TclError:
            x = (layar_w - lebar) // 2
            y = (layar_h - tinggi) // 2
        x = max(10, min(x, layar_w - lebar - 10))
        y = max(10, min(y, layar_h - tinggi - 40))
        self.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        self.deiconify()
        self.lift()
        self.after(80, self._aktifkan)
        self.wait_window(self)

    def _aktifkan(self):
        try:
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass

    def tutup(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()


class DialogKonfirmasi(DialogDasar):
    """Dialog konfirmasi Ya/Tidak bergaya modern."""

    def __init__(self, parent, judul: str, pesan: str, teks_ya: str = "Ya, Lanjutkan",
                 bahaya: bool = True):
        super().__init__(parent, judul, 430, 300)
        self._bahaya = bahaya
        self.grid_columnconfigure(0, weight=1)
        warna_bubble = WARNA["merah_muda"] if bahaya else WARNA["teal_muda"]
        warna_ikon = WARNA["merah_teks"] if bahaya else WARNA["teal_tua"]
        bubble = ctk.CTkFrame(self, width=64, height=64, corner_radius=22, fg_color=warna_bubble)
        bubble.grid(row=0, column=0, pady=(28, 10))
        bubble.grid_propagate(False)
        Ikon(bubble, "peringatan" if bahaya else "info", 30, warna_ikon, warna_bubble).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(self, text=judul, font=font(17, "bold"), text_color=WARNA["teks"]).grid(row=1, column=0)
        ctk.CTkLabel(self, text=pesan, font=font(12), text_color=WARNA["teks_lembut"],
                     wraplength=360, justify="center").grid(row=2, column=0, padx=28, pady=(6, 16))
        baris = ctk.CTkFrame(self, fg_color="transparent")
        baris.grid(row=3, column=0, pady=(0, 22))
        ctk.CTkButton(baris, text="Batal", width=130, height=40, corner_radius=12,
                      fg_color=WARNA["latar_bar"], hover_color="#DCE7EF", text_color=WARNA["teks"],
                      font=font(13, "bold"), command=self._batal).grid(row=0, column=0, padx=6)
        warna = WARNA["merah_teks"] if bahaya else WARNA["teal"]
        hover = "#C7433F" if bahaya else WARNA["teal_hover"]
        ctk.CTkButton(baris, text=teks_ya, width=160, height=40, corner_radius=12,
                      fg_color=warna, hover_color=hover, text_color="#FFFFFF",
                      font=font(13, "bold"), command=self._ya).grid(row=0, column=1, padx=6)

    def _ya(self):
        self.hasil = True
        self.tutup()

    def _batal(self):
        self.hasil = False
        self.tutup()


def konfirmasi(parent, judul: str, pesan: str, teks_ya: str = "Ya, Lanjutkan", bahaya: bool = True) -> bool:
    dialog = DialogKonfirmasi(parent, judul, pesan, teks_ya, bahaya)
    dialog.tampilkan()
    return bool(dialog.hasil)
