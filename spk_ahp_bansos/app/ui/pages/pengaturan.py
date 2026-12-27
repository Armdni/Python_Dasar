"""Halaman Pengaturan: identitas laporan, kuota, data aplikasi, dan tentang."""

import customtkinter as ctk

from app.config import APP_NAME, APP_SUBTITLE, APP_VERSION, WARNA
from app.services.spk_service import ValidasiError
from app.ui.icons import Ikon
from app.ui.theme import font
from app.ui.widgets import Kartu, Tombol, konfirmasi


class HalamanPengaturan(ctk.CTkFrame):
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

        kepala = ctk.CTkFrame(self.scroll, fg_color="transparent")
        kepala.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 4))
        ctk.CTkLabel(kepala, text="Pengaturan Aplikasi", font=font(20, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).pack(anchor="w")
        ctk.CTkLabel(kepala, text="Atur identitas laporan, kuota penerima, dan kelola data aplikasi.",
                     font=font(12), text_color=WARNA["teks_lembut"], anchor="w").pack(anchor="w")

        # ---------------- baris atas: dua kartu ---------------------------
        atas = ctk.CTkFrame(self.scroll, fg_color="transparent")
        atas.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        atas.grid_columnconfigure(0, weight=1, uniform="set")
        atas.grid_columnconfigure(1, weight=1, uniform="set")

        # kartu identitas laporan
        kartu_id = Kartu(atas)
        kartu_id.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        kartu_id.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu_id, text="Identitas Laporan", font=font(15, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu_id, text="Tampil pada kop laporan hasil ekspor CSV.", font=font(11),
                     text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 8))
        ctk.CTkLabel(kartu_id, text="Nama Instansi / Desa", font=font(11, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=2, column=0, sticky="w", padx=20)
        self._entry_instansi = ctk.CTkEntry(kartu_id, height=38, corner_radius=11, font=font(12),
                                            fg_color="#F5F9FC", border_color=WARNA["garis"], text_color=WARNA["teks"])
        self._entry_instansi.insert(0, layanan.instansi())
        self._entry_instansi.grid(row=3, column=0, sticky="ew", padx=20, pady=(4, 10))
        ctk.CTkLabel(kartu_id, text="Nama Kepala / Penanggung Jawab", font=font(11, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=4, column=0, sticky="w", padx=20)
        self._entry_kepala = ctk.CTkEntry(kartu_id, height=38, corner_radius=11, font=font(12),
                                          fg_color="#F5F9FC", border_color=WARNA["garis"], text_color=WARNA["teks"])
        self._entry_kepala.insert(0, layanan.kepala())
        self._entry_kepala.grid(row=5, column=0, sticky="ew", padx=20, pady=(4, 12))
        Tombol(kartu_id, "Simpan Identitas", perintah=self._simpan_identitas, lebar=160).grid(
            row=6, column=0, sticky="w", padx=20, pady=(0, 18))

        # kartu kuota
        kartu_kuota = Kartu(atas)
        kartu_kuota.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        kartu_kuota.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu_kuota, text="Preferensi SPK", font=font(15, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu_kuota, text="Jumlah penerima manfaat yang direkomendasikan (peringkat teratas).",
                     font=font(11), text_color=WARNA["teks_lembut"], anchor="w").grid(
            row=1, column=0, sticky="w", padx=20, pady=(0, 10))
        baris_kuota = ctk.CTkFrame(kartu_kuota, fg_color="transparent")
        baris_kuota.grid(row=2, column=0, sticky="w", padx=20)
        ctk.CTkLabel(baris_kuota, text="Kuota Penerima", font=font(12, "bold"), text_color=WARNA["teks"]
                     ).grid(row=0, column=0, padx=(0, 10))
        self._entry_kuota = ctk.CTkEntry(baris_kuota, width=80, height=38, corner_radius=11, justify="center",
                                         font=font(13, "bold"), fg_color="#F5F9FC", border_color=WARNA["garis"],
                                         text_color=WARNA["teks"])
        self._entry_kuota.insert(0, str(layanan.kuota()))
        self._entry_kuota.grid(row=0, column=1, padx=(0, 8))
        ctk.CTkLabel(baris_kuota, text="orang", font=font(12), text_color=WARNA["teks_lembut"]).grid(row=0, column=2)
        Tombol(kartu_kuota, "Simpan Kuota", perintah=self._simpan_kuota, lebar=160).grid(
            row=3, column=0, sticky="w", padx=20, pady=(12, 18))

        # ---------------- kartu data aplikasi -----------------------------
        kartu_data = Kartu(self.scroll)
        kartu_data.grid(row=2, column=0, sticky="ew", padx=6, pady=8)
        kartu_data.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu_data, text="Data Aplikasi", font=font(15, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        jumlah = layanan.jumlah_alternatif()
        ctk.CTkLabel(kartu_data,
                     text=f"Saat ini terdaftar {jumlah} calon penerima. Data dummy berisi 18 warga contoh untuk "
                          "demonstrasi dan pengujian aplikasi.",
                     font=font(11), text_color=WARNA["teks_lembut"], anchor="w").grid(
            row=1, column=0, sticky="w", padx=20, pady=(0, 10))
        tombol_data = ctk.CTkFrame(kartu_data, fg_color="transparent")
        tombol_data.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 18))
        Tombol(tombol_data, "Isi Data Dummy", perintah=self._isi_dummy, jenis="kuning", lebar=150).grid(row=0, column=0, padx=(0, 8))
        Tombol(tombol_data, "Hapus Semua Data Warga", perintah=self._hapus_warga, jenis="bahaya", lebar=190
               ).grid(row=0, column=1, padx=(0, 8))
        Tombol(tombol_data, "Reset Aplikasi", perintah=self._reset, jenis="bahaya", lebar=140).grid(row=0, column=2)

        # ---------------- kartu tentang -----------------------------------
        kartu_tentang = Kartu(self.scroll)
        kartu_tentang.grid(row=3, column=0, sticky="ew", padx=6, pady=(8, 4))
        kartu_tentang.grid_columnconfigure(1, weight=1)
        bubble = ctk.CTkFrame(kartu_tentang, width=54, height=54, corner_radius=18, fg_color=WARNA["teal_muda"])
        bubble.grid(row=0, column=0, rowspan=2, padx=(20, 14), pady=(18, 0), sticky="n")
        bubble.grid_propagate(False)
        Ikon(bubble, "hati", 26, WARNA["teal_tua"], WARNA["teal_muda"]).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(kartu_tentang, text=f"{APP_NAME} v{APP_VERSION} — {APP_SUBTITLE}", font=font(14, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=1, sticky="w", pady=(18, 0))
        ctk.CTkLabel(kartu_tentang, text="Aplikasi desktop Sistem Pendukung Keputusan berbasis Python berorientasi objek "
                                         "dengan metode Analytical Hierarchy Process (AHP).",
                     font=font(11), text_color=WARNA["teks_lembut"], anchor="w", justify="left"
                     ).grid(row=1, column=1, sticky="w", pady=(2, 10))

        langkah = [
            "Menyusun hierarki: tujuan → 10 kriteria penilaian → alternatif calon penerima.",
            "Mengisi matriks perbandingan berpasangan antar kriteria dengan skala Saaty 1–9.",
            "Menguji konsistensi matriks: λ maks, CI, dan CR. Matriks valid bila CR ≤ 0,10.",
            "Menghitung bobot prioritas kriteria dari matriks yang konsisten.",
            "Menilai setiap alternatif dengan skor 1–5 tiap kriteria sesuai tipe Benefit/Cost.",
            "Menghitung skor akhir terbobot dan merangking calon penerima sesuai kuota.",
        ]
        wadah_langkah = ctk.CTkFrame(kartu_tentang, fg_color="transparent")
        wadah_langkah.grid(row=2, column=0, columnspan=2, sticky="ew", padx=(20, 20), pady=(4, 18))
        for idx, teks in enumerate(langkah, start=1):
            baris = ctk.CTkFrame(wadah_langkah, fg_color="transparent")
            baris.pack(fill="x", pady=3)
            ctk.CTkLabel(baris, text=str(idx), width=24, height=24, corner_radius=12,
                         fg_color=WARNA["teal_muda"], text_color=WARNA["teal_tua"], font=font(11, "bold")
                         ).pack(side="left", padx=(0, 10))
            ctk.CTkLabel(baris, text=teks, font=font(12), text_color=WARNA["teks"], anchor="w").pack(side="left")

        ctk.CTkLabel(self.scroll, text="", height=8).grid(row=4, column=0)

    # ---------------------------------------------------------------- aksi
    def _simpan_identitas(self):
        try:
            self.layanan.simpan_identitas(self._entry_instansi.get(), self._entry_kepala.get())
        except ValidasiError as galat:
            self.app.toast(str(galat), "error")
            return
        self.app.toast("Identitas laporan berhasil disimpan.")

    def _simpan_kuota(self):
        try:
            self.layanan.atur_kuota(self._entry_kuota.get().strip())
        except ValidasiError as galat:
            self.app.toast(str(galat), "error")
            return
        self.on_show()
        self.app.toast(f"Kuota penerima disetel menjadi {self.layanan.kuota()} orang.")

    def _isi_dummy(self):
        jumlah = self.layanan.isi_data_dummy()
        self.on_show()
        self.app.perbarui_header()
        if jumlah > 0:
            self.app.toast(f"{jumlah} data dummy berhasil ditambahkan.")
        else:
            self.app.toast("Semua data dummy sudah terdaftar.", "info")

    def _hapus_warga(self):
        ok = konfirmasi(self, "Hapus Semua Data Warga?",
                        "Seluruh data calon penerima akan dihapus permanen. Kriteria dan matriks AHP tidak berubah.",
                        "Ya, Hapus Semua")
        if ok:
            self.layanan.hapus_semua_alternatif()
            self.on_show()
            self.app.perbarui_header()
            self.app.toast("Semua data calon penerima telah dihapus.", "info")

    def _reset(self):
        ok = konfirmasi(self, "Reset Aplikasi?",
                        "Semua data calon penerima, matriks AHP, dan perubahan bobot/kriteria akan dikembalikan "
                        "ke kondisi awal. Tindakan ini tidak dapat dibatalkan.", "Ya, Reset Aplikasi")
        if ok:
            self.layanan.reset_aplikasi()
            self.on_show()
            self.app.perbarui_header()
            self.app.toast("Aplikasi berhasil direset ke kondisi awal.")
