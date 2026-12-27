"""Halaman Dashboard: ringkasan kondisi SPK dalam satu layar."""

import customtkinter as ctk

from app.config import WARNA
from app.ui.icons import Ikon
from app.ui.theme import fmt, font, warna_peringkat
from app.ui.widgets import (GrafikBatang, Kartu, KartuStatistik, KondisiKosong,
                            Lencana, Tombol)


class HalamanDashboard(ctk.CTkFrame):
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

    # ------------------------------------------------------------------ UI
    def _bangun(self):
        layanan = self.layanan
        kriteria = layanan.daftar_kriteria()
        alternatif = layanan.daftar_alternatif()
        hasil = layanan.hitung_ranking()
        status = layanan.status_konsistensi()
        sumber = layanan.sumber_bobot()

        # ---------- baris 1: banner + ringkasan bobot --------------------
        baris1 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        baris1.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 8))
        baris1.grid_columnconfigure(0, weight=3, uniform="dua")
        baris1.grid_columnconfigure(1, weight=2, uniform="dua")

        self._kartu_sambutan(baris1, len(alternatif)).grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._kartu_bobot(baris1, kriteria, hasil).grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # ---------- baris 2: kartu statistik ------------------------------
        baris2 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        baris2.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        for kolom in range(4):
            baris2.grid_columnconfigure(kolom, weight=1, uniform="stat")

        jml_benefit = sum(1 for k in kriteria if k.tipe == "Benefit")
        jumlah_kriteria = len(kriteria)
        if status is None:
            nilai_cr, sub_cr = "—", "Matriks belum diisi"
            bubble_cr, ikon_cr, warna_ikon_cr = WARNA["latar_bar"], "ahp", WARNA["teks_lembut"]
        elif status["konsisten"]:
            nilai_cr = fmt(status["cr"])
            sub_cr = "Konsisten (CR ≤ 0,10)"
            bubble_cr, ikon_cr, warna_ikon_cr = WARNA["hijau_muda"], "centang", WARNA["hijau_teks"]
        else:
            nilai_cr = fmt(status["cr"])
            sub_cr = "Tidak konsisten, revisi"
            bubble_cr, ikon_cr, warna_ikon_cr = WARNA["merah_muda"], "peringatan", WARNA["merah_teks"]

        kartu_stat = [
            ("Calon Penerima", str(len(alternatif)), "Data alternatif terdaftar",
             "alternatif", WARNA["teal_muda"], WARNA["teal_tua"]),
            ("Kriteria Penilaian", str(jumlah_kriteria),
             f"{jml_benefit} Benefit · {jumlah_kriteria - jml_benefit} Cost",
             "kriteria", WARNA["biru_muda"], WARNA["biru_tua"]),
            ("Kuota Penerima", f"{layanan.kuota()} orang",
             "Dapat diubah di Pengaturan", "target", WARNA["kuning_muda"], WARNA["oranye_teks"]),
            ("Konsistensi AHP", nilai_cr, sub_cr, ikon_cr, bubble_cr, warna_ikon_cr),
        ]
        for kolom, (judul, nilai, sub, ikon, bubble, warna_ikon) in enumerate(kartu_stat):
            KartuStatistik(baris2, judul, nilai, sub, ikon, bubble, warna_ikon).grid(
                row=0, column=kolom, sticky="nsew", padx=6)

        # ---------- baris 3: peringkat teratas + grafik bobot -------------
        baris3 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        baris3.grid(row=2, column=0, sticky="ew", padx=6, pady=(8, 12))
        baris3.grid_columnconfigure(0, weight=3, uniform="bawah")
        baris3.grid_columnconfigure(1, weight=2, uniform="bawah")
        self._kartu_peringkat(baris3, hasil, alternatif).grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._kartu_grafik(baris3, kriteria, hasil).grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(self.scroll, text="", height=8).grid(row=3, column=0)

    # ------------------------------------------------------------ banner
    def _kartu_sambutan(self, master, jumlah_warga: int) -> ctk.CTkFrame:
        kartu = ctk.CTkFrame(master, fg_color=WARNA["teal"], corner_radius=22)
        kartu.grid_columnconfigure(0, weight=1)
        kiri = ctk.CTkFrame(kartu, fg_color="transparent", height=230)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(20, 4), pady=18)
        kiri.grid_propagate(False)
        isi = ctk.CTkFrame(kiri, fg_color="transparent")
        isi.place(relx=0, rely=0.5, anchor="w")
        ctk.CTkLabel(isi, text="Selamat datang di PeduliBoard!", font=font(19, "bold"),
                     text_color="#FFFFFF", anchor="w").pack(anchor="w")
        ctk.CTkLabel(
            isi,
            text="Sistem Pendukung Keputusan penerima bantuan sosial dengan metode AHP. "
                 "Tentukan prioritas warga secara objektif, transparan, dan akuntabel.",
            font=font(12), text_color="#E8F8F9", justify="left", anchor="w",
            wraplength=290,
        ).pack(anchor="w", pady=(6, 14))
        tombol_baris = ctk.CTkFrame(isi, fg_color="transparent")
        tombol_baris.pack(anchor="w")
        Tombol(tombol_baris, "Mulai Penilaian AHP", perintah=lambda: self.app.buka("ahp"),
               jenis="putih", lebar=170).grid(row=0, column=0, padx=(0, 8))
        if jumlah_warga == 0:
            Tombol(tombol_baris, "Isi Data Dummy", perintah=self.app.aksi_dummy,
                   jenis="kuning", lebar=150).grid(row=0, column=1)

        # dekorasi kanan: lingkaran lembut + ikon hati
        dekor = ctk.CTkFrame(kartu, fg_color="transparent", width=170, height=160)
        dekor.grid(row=0, column=1, sticky="e", padx=(0, 10), pady=8)
        dekor.grid_propagate(False)
        kanvas = ctk.CTkCanvas(dekor, width=170, height=150, bg=WARNA["teal"], highlightthickness=0)
        kanvas.place(relx=0.5, rely=0.5, anchor="center")
        kanvas.create_oval(28, 12, 168, 152, fill="#5EC3CE", outline="")
        kanvas.create_oval(52, 38, 142, 128, fill="#73CCD5", outline="")
        Ikon(dekor, "hati", 52, "#FFFFFF", "#73CCD5").place(relx=0.555, rely=0.555, anchor="center")
        kanvas.create_oval(18, 22, 30, 34, fill="#8AD8DF", outline="")
        kanvas.create_oval(12, 102, 20, 110, fill="#8AD8DF", outline="")
        return kartu

    # ------------------------------------------------------ ringkasan bobot
    def _kartu_bobot(self, master, kriteria, hasil) -> ctk.CTkFrame:
        kartu = ctk.CTkFrame(master, fg_color=WARNA["biru"], corner_radius=22)
        kartu.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu, text="Ringkasan Bobot Kriteria", font=font(15, "bold"),
                     text_color="#FFFFFF", anchor="w").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu, text="5 kriteria dengan pengaruh terbesar", font=font(11),
                     text_color="#EEF4FE", anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 8))

        urut = sorted(kriteria, key=lambda k: -k.bobot)
        teratas = urut[:5]
        maks = teratas[0].bobot if teratas else 1
        wadah = ctk.CTkFrame(kartu, fg_color="transparent")
        wadah.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 8))
        wadah.grid_columnconfigure(0, weight=1)
        for idx, k in enumerate(teratas):
            baris = ctk.CTkFrame(wadah, fg_color="transparent")
            baris.grid(row=idx, column=0, sticky="ew", pady=3)
            baris.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(baris, text=k.nama, font=font(12), text_color="#FFFFFF", anchor="w"
                         ).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(baris, text=f"{fmt(k.bobot * 100, 1)}%", font=font(12, "bold"),
                         text_color="#FFFFFF", anchor="e").grid(row=0, column=1, sticky="e")
            progress = ctk.CTkProgressBar(baris, height=6, corner_radius=3, fg_color="#A9C5F6",
                                          progress_color="#FFFFFF")
            progress.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))
            progress.set((k.bobot / maks) if maks else 0)
        return kartu

    # --------------------------------------------------- peringkat teratas
    def _kartu_peringkat(self, master, hasil, alternatif) -> ctk.CTkFrame:
        kartu = Kartu(master)
        kartu.grid_columnconfigure(0, weight=1)
        kepala = ctk.CTkFrame(kartu, fg_color="transparent")
        kepala.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 4))
        kepala.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kepala, text="Peringkat Teratas", font=font(15, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(kepala, text="Berdasarkan skor akhir AHP saat ini", font=font(11),
                     text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w")
        ctk.CTkButton(kepala, text="Lihat semua", width=90, height=28, corner_radius=10,
                      fg_color=WARNA["teal_muda"], hover_color="#D2EFEF", text_color=WARNA["teal_tua"],
                      font=font(11, "bold"), command=lambda: self.app.buka("hasil")
                      ).grid(row=0, column=1, rowspan=2, sticky="e")

        if not hasil.ranking:
            kosong = KondisiKosong(kartu, "alternatif", "Belum ada calon penerima",
                                   "Tambahkan data warga atau isi data dummy untuk mencoba aplikasi.")
            kosong.grid(row=1, column=0, sticky="ew", padx=14, pady=(4, 14))
            Tombol(kosong.kotak_tombol, "Isi Data Dummy", perintah=self.app.aksi_dummy, jenis="kuning", lebar=150
                   ).grid(row=0, column=0, padx=4)
            Tombol(kosong.kotak_tombol, "Tambah Warga", perintah=lambda: self.app.buka("alternatif"),
                   lebar=140).grid(row=0, column=1, padx=4)
            return kartu

        daftar = ctk.CTkFrame(kartu, fg_color="transparent")
        daftar.grid(row=1, column=0, sticky="ew", padx=20, pady=(4, 16))
        daftar.grid_columnconfigure(0, weight=1)
        for idx, baris in enumerate(hasil.ranking[:5]):
            baris_frame = ctk.CTkFrame(daftar, fg_color="#F7FAFC", corner_radius=14)
            baris_frame.grid(row=idx, column=0, sticky="ew", pady=4)
            baris_frame.grid_columnconfigure(1, weight=1)
            bg_rank, fg_rank = warna_peringkat(baris.peringkat)
            ctk.CTkLabel(baris_frame, text=str(baris.peringkat), width=34, height=34, corner_radius=17,
                         fg_color=bg_rank, text_color=fg_rank, font=font(13, "bold")
                         ).grid(row=0, column=0, rowspan=2, padx=(10, 10), pady=9)
            ctk.CTkLabel(baris_frame, text=baris.alternatif.nama, font=font(13, "bold"),
                         text_color=WARNA["teks"], anchor="w").grid(row=0, column=1, sticky="w", pady=(8, 0))
            ctk.CTkLabel(baris_frame, text=f"NIK {baris.alternatif.nik}", font=font(10),
                         text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=1, sticky="w", pady=(0, 8))
            if baris.layak:
                Lencana(baris_frame, "Layak", WARNA["hijau_teks"], WARNA["hijau_muda"]).grid(
                    row=0, column=2, rowspan=2, padx=(4, 10))
            ctk.CTkLabel(baris_frame, text=fmt(baris.skor, 2), font=font(14, "bold"),
                         text_color=WARNA["teal_tua"]).grid(row=0, column=3, rowspan=2, padx=(8, 14))
        return kartu

    # -------------------------------------------------------- grafik bobot
    def _kartu_grafik(self, master, kriteria, hasil) -> ctk.CTkFrame:
        kartu = Kartu(master)
        kartu.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu, text="Sebaran Bobot Kriteria", font=font(15, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu, text="Hasil perhitungan AHP (%)", font=font(11),
                     text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 6))
        data = [(k.nama, hasil.bobot.get(k.key, k.bobot), f"{fmt(hasil.bobot.get(k.key, k.bobot) * 100, 1)}%")
                for k in kriteria]
        GrafikBatang(kartu, data, bg=WARNA["kartu"], warna=WARNA["teal"], tinggi_baris=31,
                     lebar_label=118, ukuran_font=10).grid(row=2, column=0, sticky="ew", padx=(14, 14), pady=(0, 14))
        return kartu
