"""Halaman Hasil Ranking: perangkingan alternatif + ekspor laporan."""

import tkinter as tk
from tkinter import filedialog

import customtkinter as ctk

from app.config import WARNA
from app.services.ekspor import ekspor_ranking_csv
from app.services.spk_service import ValidasiError
from app.ui.theme import fmt, font, warna_peringkat
from app.ui.widgets import (GrafikBatang, Kartu, KondisiKosong, Lencana, Tombol)


class HalamanHasil(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.layanan = app.layanan
        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0,
            scrollbar_button_color="#CBD9E4", scrollbar_button_hover_color="#B5C8D7",
        )
        self.scroll.pack(fill="both", expand=True)
        self.scroll.grid_columnconfigure(0, weight=1)

    def on_show(self, **kwargs):
        for anak in self.scroll.winfo_children():
            anak.destroy()
        self._bangun()

    def _bangun(self):
        layanan = self.layanan
        hasil = layanan.hitung_ranking()
        status = layanan.status_konsistensi()
        sumber = layanan.sumber_bobot()

        # ---------------- judul -------------------------------------------
        kepala = ctk.CTkFrame(self.scroll, fg_color="transparent")
        kepala.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 4))
        kepala.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kepala, text="Hasil Perangkingan Penerima Bantuan", font=font(20, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(kepala, text="Urutan calon penerima berdasarkan skor akhir AHP. Peringkat teratas "
                                   "direkomendasikan sebagai penerima sesuai kuota.",
                     font=font(12), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w")
        Tombol(kepala, "Ekspor Laporan CSV", perintah=self._ekspor, jenis="biru", lebar=170
               ).grid(row=0, column=1, rowspan=2, sticky="e")

        # ---------------- panel kendali -----------------------------------
        panel = Kartu(self.scroll, corner_radius=16)
        panel.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        panel.grid_columnconfigure(5, weight=1)

        ctk.CTkLabel(panel, text="Kuota Penerima", font=font(11), text_color=WARNA["teks_lembut"]
                     ).grid(row=0, column=0, padx=(16, 8), pady=12)
        self._var_kuota = tk.StringVar(value=str(layanan.kuota()))
        entry_kuota = ctk.CTkEntry(panel, textvariable=self._var_kuota, width=64, height=34, corner_radius=10,
                                   justify="center", font=font(13, "bold"), fg_color="#F5F9FC",
                                   border_color=WARNA["garis"], text_color=WARNA["teks"])
        entry_kuota.grid(row=0, column=1, pady=12)
        entry_kuota.bind("<Return>", lambda _e: self._terapkan_kuota())
        Tombol(panel, "Terapkan", perintah=self._terapkan_kuota, jenis="redup", lebar=88, tinggi=34, ukuran_font=11
               ).grid(row=0, column=2, padx=(8, 14), pady=12)

        ctk.CTkFrame(panel, width=1, height=24, fg_color=WARNA["garis"]).grid(row=0, column=3, padx=(0, 14))

        # lencana info
        info = ctk.CTkFrame(panel, fg_color="transparent")
        info.grid(row=0, column=4, sticky="w", pady=12)
        Lencana(info, "Metode AHP", WARNA["biru_tua"], WARNA["biru_muda"]).pack(side="left", padx=(0, 6))
        Lencana(info, f"{len(hasil.ranking)} Alternatif", WARNA["teks"], WARNA["latar_bar"]).pack(side="left", padx=(0, 6))
        Lencana(info, f"{hasil.jumlah_layak} Layak", WARNA["hijau_teks"], WARNA["hijau_muda"]).pack(side="left", padx=(0, 6))
        Lencana(info, "Bobot: AHP" if sumber == "ahp" else "Bobot: Manual",
                WARNA["teal_tua"] if sumber == "ahp" else WARNA["oranye_teks"],
                WARNA["teal_muda"] if sumber == "ahp" else WARNA["oranye_muda"]).pack(side="left", padx=(0, 6))
        if status is None:
            Lencana(info, "CR: belum diuji", WARNA["teks_lembut"], WARNA["latar_bar"]).pack(side="left")
        elif status["konsisten"]:
            Lencana(info, f"CR {fmt(status['cr'])} · Konsisten", WARNA["hijau_teks"], WARNA["hijau_muda"]).pack(side="left")
        else:
            Lencana(info, f"CR {fmt(status['cr'])} · Tidak konsisten", WARNA["merah_teks"], WARNA["merah_muda"]).pack(side="left")

        if status is not None and not status["konsisten"]:
            peringatan = ctk.CTkFrame(self.scroll, fg_color=WARNA["merah_muda"], corner_radius=14)
            peringatan.grid(row=2, column=0, sticky="ew", padx=6, pady=(0, 6))
            ctk.CTkLabel(
                peringatan, text="Matriks perbandingan AHP tidak konsisten (CR > 0,10). Hasil di bawah masih memakai "
                                 "bobot terakhir yang valid — perbaiki matriks di halaman Penilaian AHP.",
                font=font(11, "bold"), text_color=WARNA["merah_teks"], anchor="w", wraplength=880, justify="left",
            ).pack(anchor="w", padx=16, pady=10)

        # ---------------- kondisi kosong ----------------------------------
        if not hasil.ranking:
            kartu = Kartu(self.scroll, corner_radius=20)
            kartu.grid(row=3, column=0, sticky="ew", padx=6, pady=4)
            kosong = KondisiKosong(kartu, "hasil", "Belum ada hasil perangkingan",
                                   "Hasil akan muncul otomatis setelah data calon penerima ditambahkan.")
            kosong.pack(fill="x", padx=14, pady=14)
            Tombol(kosong.kotak_tombol, "Isi Data Dummy", perintah=self.app.aksi_dummy, jenis="kuning", lebar=150
                   ).grid(row=0, column=0, padx=4)
            Tombol(kosong.kotak_tombol, "Kelola Data Alternatif", perintah=lambda: self.app.buka("alternatif"),
                   lebar=190).grid(row=0, column=1, padx=4)
            ctk.CTkLabel(self.scroll, text="", height=8).grid(row=4, column=0)
            return

        # ---------------- tabel ranking -----------------------------------
        kartu = Kartu(self.scroll)
        kartu.grid(row=3, column=0, sticky="ew", padx=6, pady=8)
        kartu.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu, text="Tabel Perangkingan", font=font(14, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu, text="Skor akhir = Σ (bobot kriteria × skor alternatif). Persentase = kontribusi "
                                 "terhadap total skor seluruh alternatif.",
                     font=font(11), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))

        header = ctk.CTkFrame(kartu, fg_color="transparent")
        header.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 2))
        header.grid_columnconfigure(1, weight=1)
        gaya = dict(font=font(10, "bold"), text_color=WARNA["teks_lembut"])
        ctk.CTkLabel(header, text="PERINGKAT", width=84, **gaya).grid(row=0, column=0, padx=(6, 10))
        ctk.CTkLabel(header, text="NAMA & NIK", anchor="w", **gaya).grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(header, text="SKOR AKHIR", width=96, **gaya).grid(row=0, column=2, padx=(0, 12))
        ctk.CTkLabel(header, text="KONTRIBUSI", width=200, anchor="w", **gaya).grid(row=0, column=3, sticky="w", padx=(0, 12))
        ctk.CTkLabel(header, text="STATUS", width=96, **gaya).grid(row=0, column=4, padx=(0, 6))

        daftar = ctk.CTkFrame(kartu, fg_color="transparent")
        daftar.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 14))
        daftar.grid_columnconfigure(0, weight=1)
        for idx, baris in enumerate(hasil.ranking):
            self._baris_ranking(daftar, idx, baris, hasil).grid(row=idx, column=0, sticky="ew", pady=3)

        # ---------------- grafik skor -------------------------------------
        kartu_grafik = Kartu(self.scroll)
        kartu_grafik.grid(row=4, column=0, sticky="ew", padx=6, pady=(8, 4))
        kartu_grafik.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu_grafik, text="Grafik Skor Akhir (10 Teratas)", font=font(14, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu_grafik, text="Semakin panjang batang, semakin tinggi prioritas penerima bantuan.",
                     font=font(11), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 8))
        data_grafik = []
        for baris in hasil.ranking[:10]:
            nama = baris.alternatif.nama
            if len(nama) > 17:
                nama = nama[:15] + "…"
            data_grafik.append((nama, baris.skor, fmt(baris.skor, 3)))
        GrafikBatang(kartu_grafik, data_grafik, bg=WARNA["kartu"], warna=WARNA["teal"],
                     tinggi_baris=32, lebar_label=150, ukuran_font=10
                     ).grid(row=2, column=0, sticky="ew", padx=(16, 16), pady=(0, 14))

        ctk.CTkLabel(self.scroll, text="", height=8).grid(row=5, column=0)

    # ---------------------------------------------------------------- baris
    def _baris_ranking(self, master, idx: int, baris, hasil) -> ctk.CTkFrame:
        latar = "#F3FAF7" if baris.layak else "#F7FAFC"
        frame = ctk.CTkFrame(master, fg_color=latar, corner_radius=14)
        frame.grid_columnconfigure(1, weight=1)

        bg_rank, fg_rank = warna_peringkat(baris.peringkat)
        ctk.CTkLabel(frame, text=f"#{baris.peringkat}", width=66, height=32, corner_radius=11,
                     fg_color=bg_rank, text_color=fg_rank, font=font(12, "bold")
                     ).grid(row=0, column=0, padx=(10, 12), pady=10)

        identitas = ctk.CTkFrame(frame, fg_color="transparent")
        identitas.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(identitas, text=baris.alternatif.nama, font=font(13, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).pack(anchor="w")
        ctk.CTkLabel(identitas, text=f"NIK {baris.alternatif.nik}", font=font(10), text_color=WARNA["teks_lembut"],
                     anchor="w").pack(anchor="w")

        ctk.CTkLabel(frame, text=fmt(baris.skor, 3), width=96, font=font(14, "bold"),
                     text_color=WARNA["teal_tua"]).grid(row=0, column=2, padx=(0, 12))

        kontribusi = ctk.CTkFrame(frame, fg_color="transparent", width=200, height=30)
        kontribusi.grid(row=0, column=3, sticky="w", padx=(0, 12))
        kontribusi.grid_propagate(False)
        progress = ctk.CTkProgressBar(kontribusi, width=118, height=8, corner_radius=4,
                                      fg_color="#E3ECF2", progress_color=WARNA["teal"] if baris.layak else WARNA["biru"])
        progress.place(x=0, rely=0.5, anchor="w")
        progress.set(max(0.0, min(1.0, baris.skor / 5.0)))
        ctk.CTkLabel(kontribusi, text=f"{fmt(baris.persentase, 2)}%", font=font(11, "bold"),
                     text_color=WARNA["teks_lembut"], anchor="w").place(x=126, rely=0.5, anchor="w")

        if baris.layak:
            Lencana(frame, "Layak", WARNA["hijau_teks"], WARNA["hijau_muda"]).grid(row=0, column=4, padx=(0, 12))
        else:
            Lencana(frame, "Cadangan", WARNA["teks_lembut"], "#E8EFF5").grid(row=0, column=4, padx=(0, 12))
        return frame

    # ---------------------------------------------------------------- aksi
    def _terapkan_kuota(self):
        try:
            self.layanan.atur_kuota(self._var_kuota.get().strip())
        except ValidasiError as galat:
            self.app.toast(str(galat), "error")
            return
        self.on_show()
        self.app.toast(f"Kuota penerima disetel menjadi {self.layanan.kuota()} orang.")

    def _ekspor(self):
        hasil = self.layanan.hitung_ranking()
        if not hasil.ranking:
            self.app.toast("Belum ada data untuk diekspor.", "info")
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Laporan Hasil Perangkingan", defaultextension=".csv",
            initialfile="hasil_ranking_bansos.csv", filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        try:
            ekspor_ranking_csv(path, self.layanan, hasil)
            self.app.toast("Laporan hasil perangkingan berhasil diekspor ke CSV.")
        except OSError as galat:
            self.app.toast(f"Gagal mengekspor: {galat}", "error")
