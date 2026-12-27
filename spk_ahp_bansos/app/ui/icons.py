"""Ikon vektor sederhana yang digambar langsung di tk.Canvas.

Tidak memerlukan file gambar eksternal sehingga aplikasi ringan dan
tetap tampil rapi di semua ukuran.
"""

import math
import tkinter as tk


class Ikon(tk.Canvas):
    """Widget kanvas kecil yang menggambar ikon garis (grid 24x24)."""

    def __init__(self, master, nama: str, ukuran: int = 20, warna: str = "#FFFFFF", bg: str = "#FFFFFF"):
        super().__init__(master, width=ukuran, height=ukuran, bg=bg,
                         highlightthickness=0, bd=0, takefocus=0)
        self._ukuran = ukuran
        self.gambar(nama, warna, bg)

    def gambar(self, nama: str, warna: str, bg: str | None = None):
        if bg is not None:
            self.configure(bg=bg)
        self.delete("all")
        k = self._ukuran / 24.0
        lw = max(1.5, 2.0 * k)
        self._warna = warna
        self._bg = self.cget("bg")
        self._k = k
        self._lw = lw

        penggambar = getattr(self, f"_ikon_{nama}", None)
        if penggambar is None:
            self._ikon_default()
        else:
            penggambar()

    # ----------------------------------------------------------- primitif
    def _garis(self, *koordinat):
        k = self._k
        self.create_line(*[v * k for v in koordinat], fill=self._warna, width=self._lw,
                         capstyle=tk.ROUND, joinstyle=tk.ROUND)

    def _lingkaran(self, cx, cy, r, isi=False):
        k = self._k
        opsi = {"fill": self._warna, "outline": ""} if isi else {"fill": "", "outline": self._warna, "width": self._lw}
        self.create_oval((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k, **opsi)

    def _busur(self, x1, y1, x2, y2, mulai, luas):
        k = self._k
        self.create_arc(x1 * k, y1 * k, x2 * k, y2 * k, start=mulai, extent=luas,
                        style=tk.ARC, outline=self._warna, width=self._lw)

    def _poligon(self, *titik, isi=True, tutup=True):
        k = self._k
        koordinat = [v * k for v in titik]
        if isi:
            self.create_polygon(koordinat, fill=self._warna, outline=self._warna, width=1)
        else:
            if tutup:
                koordinat = koordinat + [koordinat[0], koordinat[1]]
            self.create_line(koordinat, fill=self._warna, width=self._lw,
                             capstyle=tk.ROUND, joinstyle=tk.ROUND)

    # -------------------------------------------------------------- ikon
    def _ikon_default(self):
        self._lingkaran(12, 12, 8)

    def _ikon_home(self):
        self._garis(3.2, 11.2, 12, 3.6, 20.8, 11.2)
        self._garis(5.8, 9.4, 5.8, 20.2, 18.2, 20.2, 18.2, 9.4)
        self._garis(9.8, 20.2, 9.8, 14.2, 14.2, 14.2, 14.2, 20.2)

    def _ikon_kriteria(self):
        k = self._k
        for y, kx in ((6.2, 8.6), (12.0, 15.4), (17.8, 10.4)):
            self._garis(3.4, y, 20.6, y)
            self._lingkaran(kx, y, 2.7, isi=True)
            # lubang kecil di tengah knop agar terlihat seperti slider
            self.create_oval((kx - 1.0) * k, (y - 1.0) * k, (kx + 1.0) * k, (y + 1.0) * k,
                             fill=self._bg, outline="")

    def _ikon_alternatif(self):
        self._lingkaran(9.2, 8.0, 3.5)
        self._busur(2.6, 13.2, 15.8, 26.4, 20, 140)
        self._lingkaran(17.2, 8.6, 2.6)
        self._busur(14.2, 14.6, 22.6, 23.0, -10, 100)

    def _ikon_ahp(self):
        self._garis(12, 4.6, 12, 18.2)
        self._garis(7.4, 20.4, 16.6, 20.4)
        self._garis(9.6, 17.0, 14.4, 17.0)
        self._garis(4.0, 7.4, 20.0, 7.4)
        self._garis(4.0, 7.4, 1.8, 12.2)
        self._garis(4.0, 7.4, 6.2, 12.2)
        self._busur(0.4, 10.6, 7.6, 15.6, 180, 180)
        self._garis(20.0, 7.4, 17.8, 12.2)
        self._garis(20.0, 7.4, 22.2, 12.2)
        self._busur(16.4, 10.6, 23.6, 15.6, 180, 180)
        self._lingkaran(12, 4.3, 1.3, isi=True)

    def _ikon_hasil(self):
        self._garis(7.4, 3.8, 8.6, 10.2, 10.6, 13.0, 13.4, 13.0, 15.4, 10.2, 16.6, 3.8)
        self._garis(7.4, 3.8, 16.6, 3.8)
        self._busur(3.0, 4.8, 8.4, 10.8, 90, 180)
        self._busur(15.6, 4.8, 21.0, 10.8, -90, 180)
        self._garis(12, 13.0, 12, 17.2)
        self._garis(9.4, 17.4, 14.6, 17.4)
        self._garis(8.2, 20.4, 15.8, 20.4)

    def _ikon_pengaturan(self):
        self._lingkaran(12, 12, 6.2)
        self._lingkaran(12, 12, 2.4)
        for sudut in range(0, 360, 45):
            a = math.radians(sudut)
            self._garis(12 + 7.4 * math.cos(a), 12 + 7.4 * math.sin(a),
                        12 + 10.1 * math.cos(a), 12 + 10.1 * math.sin(a))

    def _ikon_keluar(self):
        self._garis(10.2, 4.4, 5.0, 4.4, 5.0, 19.6, 10.2, 19.6)
        self._garis(9.4, 12, 20.2, 12)
        self._garis(16.2, 8, 20.2, 12, 16.2, 16)

    def _ikon_dummy(self):
        self._poligon(10, 2.6, 12.6, 9.4, 19.4, 12, 12.6, 14.6, 10, 21.4, 7.4, 14.6, 0.6, 12, 7.4, 9.4,
                      isi=False, tutup=True)
        self._garis(18.8, 2.4, 18.8, 6.4)
        self._garis(16.8, 4.4, 20.8, 4.4)

    def _ikon_plus(self):
        self._garis(12, 5, 12, 19)
        self._garis(5, 12, 19, 12)

    def _ikon_cari(self):
        self._lingkaran(10.4, 10.4, 6.2)
        self._garis(15.2, 15.2, 20.2, 20.2)

    def _ikon_unduh(self):
        self._garis(12, 3.6, 12, 15.0)
        self._garis(7.8, 11.0, 12, 15.2, 16.2, 11.0)
        self._garis(4.6, 16.2, 4.6, 20.0, 19.4, 20.0, 19.4, 16.2)

    def _ikon_centang(self):
        self._garis(4.6, 12.4, 9.8, 17.8, 19.4, 6.8)

    def _ikon_peringatan(self):
        self._poligon(12, 3.2, 21.6, 20.0, 2.4, 20.0, isi=False, tutup=True)
        self._garis(12, 9.4, 12, 14.2)
        self._lingkaran(12, 17.2, 1.2, isi=True)

    def _ikon_hati(self):
        k = self._k
        self.create_oval(4.0 * k, 4.6 * k, 11.9 * k, 12.5 * k, fill=self._warna, outline="")
        self.create_oval(12.1 * k, 4.6 * k, 20.0 * k, 12.5 * k, fill=self._warna, outline="")
        self.create_polygon(4.6 * k, 10.8 * k, 19.4 * k, 10.8 * k, 12.0 * k, 19.8 * k,
                            fill=self._warna, outline=self._warna)

    def _ikon_target(self):
        self._lingkaran(12, 12, 8.2)
        self._lingkaran(12, 12, 4.6)
        self._lingkaran(12, 12, 1.4, isi=True)

    def _ikon_reset(self):
        self._busur(4.4, 4.4, 19.6, 19.6, 60, 280)
        self._poligon(15.2, 2.4, 20.0, 6.2, 15.0, 8.2, isi=True)

    def _ikon_info(self):
        self._lingkaran(12, 12, 8.6)
        self._garis(12, 10.8, 12, 16.6)
        self._lingkaran(12, 7.6, 1.15, isi=True)

    def _ikon_panah(self):
        self._garis(4, 12, 19, 12)
        self._garis(14, 7, 19, 12, 14, 17)

    def _ikon_simpan(self):
        self._garis(5, 4.4, 16.2, 4.4, 19.6, 7.8, 19.6, 19.6, 4.4, 19.6, 4.4, 4.4)
        self._garis(8, 4.4, 8, 9.2, 15.2, 9.2, 15.2, 4.4)
        self._garis(8, 19.6, 8, 13.6, 16, 13.6, 16, 19.6)
