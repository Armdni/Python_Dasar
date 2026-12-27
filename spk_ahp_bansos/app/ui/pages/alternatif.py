"""Halaman Data Alternatif (calon penerima manfaat): CRUD + dummy + ekspor."""

import tkinter as tk
from tkinter import filedialog

import customtkinter as ctk

from app.config import WARNA
from app.models.alternatif import Alternatif
from app.services.ekspor import ekspor_alternatif_csv
from app.services.spk_service import ValidasiError
from app.ui.icons import Ikon
from app.ui.theme import font, rupiah
from app.ui.widgets import (DialogDasar, Kartu, KondisiKosong, Tombol, konfirmasi)


# ===========================================================================
# Dialog form tambah / ubah alternatif
# ===========================================================================
class DialogAlternatif(DialogDasar):
    def __init__(self, parent, layanan, alternatif: Alternatif | None = None):
        self._baru = alternatif is None
        judul = "Tambah Calon Penerima" if self._baru else f"Ubah Data — {alternatif.nama}"
        super().__init__(parent, judul, 740, 800)
        self._layanan = layanan
        self._alternatif = alternatif
        self._kriteria = layanan.daftar_kriteria()
        self._input = {}

        luar = ctk.CTkFrame(self, fg_color="transparent")
        luar.pack(fill="both", expand=True, padx=16, pady=(16, 14))
        luar.grid_columnconfigure(0, weight=1)
        luar.grid_rowconfigure(0, weight=1)

        gulir = ctk.CTkScrollableFrame(
            luar, fg_color=WARNA["kartu"], corner_radius=20, border_width=1,
            border_color=WARNA["garis"], scrollbar_button_color="#D5E1EA",
            scrollbar_button_hover_color="#BFD0DE",
        )
        gulir.grid(row=0, column=0, sticky="nsew")
        gulir.grid_columnconfigure(0, weight=1)

        isi = ctk.CTkFrame(gulir, fg_color="transparent")
        isi.grid(row=0, column=0, sticky="ew", padx=18, pady=16)
        isi.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(isi, text="Identitas Calon Penerima", font=font(14, "bold"),
                     text_color=WARNA["teal_tua"], anchor="w").grid(row=0, column=0, sticky="w")
        identitas = ctk.CTkFrame(isi, fg_color="transparent")
        identitas.grid(row=1, column=0, sticky="ew", pady=(8, 14))
        identitas.grid_columnconfigure(0, weight=1)
        identitas.grid_columnconfigure(1, weight=2)

        self._entry_nik = self._buat_entry(identitas, "NIK (16 digit)", "Contoh: 3201016805740001")
        self._entry_nik.master.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self._entry_nama = self._buat_entry(identitas, "Nama Lengkap", "Contoh: Siti Aminah")
        self._entry_nama.master.grid(row=0, column=1, sticky="ew")
        if not self._baru:
            self._entry_nik.insert(0, alternatif.nik)
            self._entry_nama.insert(0, alternatif.nama)

        ctk.CTkFrame(isi, height=1, fg_color=WARNA["garis"]).grid(row=2, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(isi, text="Data Kriteria Penilaian", font=font(14, "bold"),
                     text_color=WARNA["teal_tua"], anchor="w").grid(row=3, column=0, sticky="w")
        ctk.CTkLabel(
            isi, text="Isi data warga sesuai kondisi sebenarnya. Skor 1–5 tiap kriteria dihitung otomatis "
                      "mengikuti tipe Benefit/Cost yang berlaku.",
            font=font(11), text_color=WARNA["teks_lembut"], anchor="w", justify="left", wraplength=630,
        ).grid(row=4, column=0, sticky="w", pady=(2, 10))

        kisi = ctk.CTkFrame(isi, fg_color="transparent")
        kisi.grid(row=5, column=0, sticky="ew")
        kisi.grid_columnconfigure(0, weight=1, uniform="form")
        kisi.grid_columnconfigure(1, weight=1, uniform="form")
        for idx, k in enumerate(self._kriteria):
            blok = ctk.CTkFrame(kisi, fg_color="transparent")
            blok.grid(row=idx // 2, column=idx % 2, sticky="ew",
                      padx=(0, 10) if idx % 2 == 0 else (10, 0), pady=(0, 10))
            label = k.nama + (f" ({k.satuan})" if k.satuan else "")
            ctk.CTkLabel(blok, text=label, font=font(11, "bold"), text_color=WARNA["teks"], anchor="w"
                         ).pack(anchor="w", pady=(0, 4))
            nilai_lama = None if self._baru else alternatif.ambil(k.key)
            if k.jenis == "angka":
                entry = ctk.CTkEntry(blok, height=38, corner_radius=11, font=font(12),
                                     fg_color="#F5F9FC", border_color=WARNA["garis"],
                                     text_color=WARNA["teks"],
                                     placeholder_text=f"Contoh: {k.spesifikasi['contoh']}")
                entry.pack(fill="x")
                if nilai_lama is not None:
                    entry.insert(0, str(nilai_lama))
                self._input[k.key] = entry
            else:
                var = tk.StringVar(value=nilai_lama if nilai_lama else k.label_pilihan[0])
                menu = ctk.CTkOptionMenu(
                    blok, values=k.label_pilihan, variable=var, height=38, corner_radius=11,
                    font=font(12), fg_color="#F5F9FC", button_color="#DCE9F2",
                    button_hover_color="#C9DBE8", text_color=WARNA["teks"],
                    dropdown_fg_color="#FFFFFF", dropdown_hover_color=WARNA["teal_muda"],
                    dropdown_text_color=WARNA["teks"], dropdown_font=font(12),
                )
                menu.pack(fill="x")
                self._input[k.key] = var

        # ---------------- footer: galat + tombol --------------------------
        kaki = ctk.CTkFrame(luar, fg_color="transparent")
        kaki.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        kaki.grid_columnconfigure(0, weight=1)
        self._label_galat = ctk.CTkLabel(kaki, text="", font=font(11, "bold"),
                                         text_color=WARNA["merah_teks"], anchor="w", wraplength=380)
        self._label_galat.grid(row=0, column=0, sticky="w")
        Tombol(kaki, "Batal", perintah=self.tutup, jenis="redup", lebar=104).grid(row=0, column=1, padx=(8, 8))
        Tombol(kaki, "Simpan Data", perintah=self._simpan, lebar=150).grid(row=0, column=2)

    def _buat_entry(self, master, label: str, placeholder: str) -> ctk.CTkEntry:
        blok = ctk.CTkFrame(master, fg_color="transparent")
        ctk.CTkLabel(blok, text=label, font=font(11, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).pack(anchor="w", pady=(0, 4))
        entry = ctk.CTkEntry(blok, height=38, corner_radius=11, font=font(12),
                             fg_color="#F5F9FC", border_color=WARNA["garis"],
                             text_color=WARNA["teks"], placeholder_text=placeholder)
        entry.pack(fill="x")
        return entry

    def _simpan(self):
        try:
            nik = self._entry_nik.get().strip()
            nama = self._entry_nama.get().strip()
            data = {}
            for k in self._kriteria:
                widget = self._input[k.key]
                if isinstance(widget, tk.StringVar):
                    data[k.key] = widget.get()
                else:
                    teks = widget.get().strip()
                    if teks == "":
                        raise ValidasiError(f"{k.nama} wajib diisi.")
                    try:
                        data[k.key] = self._layanan.parse_angka(teks)
                    except ValidasiError:
                        raise ValidasiError(f"{k.nama} harus berupa angka yang valid.")
            alternatif = Alternatif(
                id=None if self._baru else self._alternatif.id,
                nik=nik, nama=nama, data=data,
            )
            self._layanan.simpan_alternatif(alternatif, baru=self._baru)
        except ValidasiError as galat:
            self._label_galat.configure(text=str(galat))
            return
        except ValueError as galat:
            self._label_galat.configure(text=str(galat))
            return
        self.hasil = True
        self.tutup()


# ===========================================================================
# Halaman
# ===========================================================================
class HalamanAlternatif(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.layanan = app.layanan
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_: self._muat_daftar())
        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0,
            scrollbar_button_color="#CBD9E4", scrollbar_button_hover_color="#B5C8D7",
        )
        self.scroll.pack(fill="both", expand=True)
        self.scroll.grid_columnconfigure(0, weight=1)

    def on_show(self, **kwargs):
        self._bangun()
        self._muat_daftar()

    def set_cari(self, teks: str):
        self.var_cari.set(teks)
        entry = getattr(self, "_entry_cari", None)
        if entry is not None and entry.winfo_exists():
            entry.delete(0, "end")
            if teks:
                entry.insert(0, teks)

    def _on_cari_ubah(self, _event=None):
        self.var_cari.set(self._entry_cari.get())

    # ------------------------------------------------------------- kerangka
    def _bangun(self):
        for anak in self.scroll.winfo_children():
            anak.destroy()

        kepala = ctk.CTkFrame(self.scroll, fg_color="transparent")
        kepala.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 4))
        kepala.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kepala, text="Data Calon Penerima", font=font(20, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(kepala, text="Kelola data alternatif penerima bantuan: tambah, ubah, hapus, dan lihat data.",
                     font=font(12), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w")
        kanan = ctk.CTkFrame(kepala, fg_color="transparent")
        kanan.grid(row=0, column=1, rowspan=2, sticky="e")
        Tombol(kanan, "Ekspor CSV", perintah=self._ekspor, jenis="redup", lebar=112).grid(row=0, column=0, padx=(0, 8))
        Tombol(kanan, "Isi Data Dummy", perintah=self._isi_dummy, jenis="kuning", lebar=150
               ).grid(row=0, column=1, padx=(0, 8))
        Tombol(kanan, "+  Tambah Warga", perintah=self._tambah, lebar=160).grid(row=0, column=2)

        # toolbar pencarian
        toolbar = Kartu(self.scroll, corner_radius=16)
        toolbar.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        toolbar.grid_columnconfigure(1, weight=1)
        kotak_cari = ctk.CTkFrame(toolbar, fg_color="#F5F9FC", corner_radius=12, height=38, width=300)
        kotak_cari.grid(row=0, column=0, sticky="w", padx=(12, 10), pady=10)
        kotak_cari.grid_propagate(False)
        kotak_cari.grid_rowconfigure(0, weight=1)
        kotak_cari.grid_columnconfigure(1, weight=1)
        Ikon(kotak_cari, "cari", 16, WARNA["teks_lembut"], "#F5F9FC").grid(row=0, column=0, padx=(12, 8))
        self._entry_cari = ctk.CTkEntry(kotak_cari, placeholder_text="Cari nama atau NIK...",
                                        fg_color="transparent", border_width=0, font=font(12),
                                        text_color=WARNA["teks"], height=32, width=100)
        self._entry_cari.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self._entry_cari.bind("<KeyRelease>", self._on_cari_ubah)
        if self.var_cari.get():
            self._entry_cari.insert(0, self.var_cari.get())
        self._label_jumlah = ctk.CTkLabel(toolbar, text="", font=font(11, "bold"),
                                          text_color=WARNA["teks_lembut"], anchor="e")
        self._label_jumlah.grid(row=0, column=2, sticky="e", padx=(10, 16))

        # wadah daftar (diisi ulang oleh _muat_daftar)
        self._wadah = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self._wadah.grid(row=2, column=0, sticky="ew", padx=6)
        self._wadah.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.scroll, text="", height=8).grid(row=3, column=0)

    # --------------------------------------------------------------- daftar
    def _muat_daftar(self):
        if not hasattr(self, "_wadah") or not self._wadah.winfo_exists():
            return
        for anak in self._wadah.winfo_children():
            anak.destroy()
        layanan = self.layanan
        total = layanan.jumlah_alternatif()
        daftar = layanan.daftar_alternatif(self.var_cari.get())
        self._label_jumlah.configure(text=f"Menampilkan {len(daftar)} dari {total} calon penerima")

        if total == 0:
            kartu = Kartu(self._wadah, corner_radius=20)
            kartu.grid(row=0, column=0, sticky="ew", pady=4)
            kosong = KondisiKosong(kartu, "alternatif", "Belum ada data calon penerima",
                                   "Tambahkan data warga satu per satu, atau isi 18 data dummy sekali klik untuk mencoba aplikasi.")
            kosong.pack(fill="x", padx=14, pady=14)
            Tombol(kosong.kotak_tombol, "Isi Data Dummy", perintah=self._isi_dummy, jenis="kuning", lebar=150
                   ).grid(row=0, column=0, padx=4)
            Tombol(kosong.kotak_tombol, "+  Tambah Warga", perintah=self._tambah, lebar=160).grid(row=0, column=1, padx=4)
            return

        # header kolom
        header = ctk.CTkFrame(self._wadah, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=4, pady=(2, 2))
        self._susun_kolom(header, [
            ("NIK", 142, "w"), ("NAMA", 0, "w"), ("UMUR", 48, "w"), ("PEKERJAAN", 134, "w"),
            ("PENDAPATAN", 104, "w"), ("TANGGUNGAN", 82, "w"), ("AKSI", 128, "center"),
        ], header=True)

        if not daftar:
            kosong = Kartu(self._wadah, corner_radius=16)
            kosong.grid(row=1, column=0, sticky="ew", pady=4)
            ctk.CTkLabel(kosong, text=f'Tidak ada data yang cocok dengan pencarian "{self.var_cari.get()}".',
                         font=font(12), text_color=WARNA["teks_lembut"]).pack(pady=22)
            return

        for idx, alt in enumerate(daftar):
            self._baris(self._wadah, alt).grid(row=1 + idx, column=0, sticky="ew", pady=3)

    def _susun_kolom(self, baris, kolom: list, header: bool = False):
        """Menyusun widget ke kolom dengan lebar tetap yang sama untuk header & baris."""
        for i, (teks, lebar, anchor) in enumerate(kolom):
            if header:
                kwargs = {"width": lebar} if lebar else {}
                ctk.CTkLabel(baris, text=teks, font=font(10, "bold"), text_color=WARNA["teks_lembut"],
                             anchor=anchor, **kwargs).grid(
                    row=0, column=i, sticky="w" if anchor == "w" else "", padx=(12, 6) if i == 0 else (0, 8))
            if lebar == 0:
                baris.grid_columnconfigure(i, weight=1)

    def _baris(self, master, alt: Alternatif) -> Kartu:
        baris = Kartu(master, corner_radius=14)
        baris.grid_columnconfigure(1, weight=1)
        padding = (12, 6)
        ctk.CTkLabel(baris, text=alt.nik, width=142, font=font(11), text_color=WARNA["teks_lembut"],
                     anchor="w").grid(row=0, column=0, sticky="w", padx=padding, pady=11)
        ctk.CTkLabel(baris, text=alt.nama, font=font(13, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=1, sticky="w", padx=(0, 8))
        ctk.CTkLabel(baris, text=f"{alt.ambil('umur')} th", width=48, font=font(12), text_color=WARNA["teks"],
                     anchor="w").grid(row=0, column=2, sticky="w", padx=(0, 8))
        ctk.CTkLabel(baris, text=str(alt.ambil("pekerjaan")), width=134, font=font(11),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=3, sticky="w", padx=(0, 8))
        ctk.CTkLabel(baris, text=rupiah(alt.ambil("pendapatan")), width=104, font=font(11),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=4, sticky="w", padx=(0, 8))
        ctk.CTkLabel(baris, text=f"{alt.ambil('tanggungan')} org", width=82, font=font(11),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=5, sticky="w", padx=(0, 8))

        aksi = ctk.CTkFrame(baris, fg_color="transparent")
        aksi.grid(row=0, column=6, padx=(0, 10))
        Tombol(aksi, "Ubah", perintah=lambda a=alt: self._ubah(a), jenis="biru",
               lebar=56, tinggi=30, ukuran_font=11).grid(row=0, column=0, padx=(0, 6))
        Tombol(aksi, "Hapus", perintah=lambda a=alt: self._hapus(a), jenis="bahaya",
               lebar=56, tinggi=30, ukuran_font=11).grid(row=0, column=1)
        return baris

    # ---------------------------------------------------------------- aksi
    def _tambah(self):
        dialog = DialogAlternatif(self, self.layanan)
        dialog.tampilkan()
        if dialog.hasil:
            self._muat_daftar()
            self.app.toast("Data calon penerima berhasil ditambahkan.")
            self.app.perbarui_header()

    def _ubah(self, alternatif: Alternatif):
        dialog = DialogAlternatif(self, self.layanan, alternatif)
        dialog.tampilkan()
        if dialog.hasil:
            self._muat_daftar()
            self.app.toast(f"Data {alternatif.nama} berhasil diperbarui.")

    def _hapus(self, alternatif: Alternatif):
        ok = konfirmasi(
            self, "Hapus Data Calon Penerima?",
            f"Data {alternatif.nama} (NIK {alternatif.nik}) akan dihapus permanen dari daftar.",
            "Ya, Hapus",
        )
        if ok:
            self.layanan.hapus_alternatif(alternatif.id)
            self._muat_daftar()
            self.app.toast(f"Data {alternatif.nama} telah dihapus.", "info")
            self.app.perbarui_header()

    def _isi_dummy(self):
        jumlah = self.layanan.isi_data_dummy()
        self._muat_daftar()
        self.app.perbarui_header()
        if jumlah > 0:
            self.app.toast(f"{jumlah} data dummy berhasil ditambahkan.")
        else:
            self.app.toast("Semua data dummy sudah terdaftar.", "info")

    def _ekspor(self):
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Data Calon Penerima", defaultextension=".csv",
            initialfile="data_calon_penerima.csv", filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        try:
            ekspor_alternatif_csv(path, self.layanan)
            self.app.toast("Data calon penerima berhasil diekspor ke CSV.")
        except OSError as galat:
            self.app.toast(f"Gagal mengekspor: {galat}", "error")
