"""Halaman Penilaian AHP: matriks perbandingan berpasangan + uji konsistensi."""

import tkinter as tk

import customtkinter as ctk

from app.config import WARNA
from app.core.ahp import AHPSPK, BATAS_CR
from app.ui.icons import Ikon
from app.ui.theme import fmt, font
from app.ui.widgets import GrafikBatang, Kartu, Lencana, Tombol


class HalamanAHP(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.layanan = app.layanan
        self._kriteria = []
        self._vars = {}       # (i, j) dengan i < j -> StringVar pilihan skala
        self._balik = {}      # (i, j) dengan i > j -> CTkLabel nilai kebalikan
        self._terakhir_konsisten = True

        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0,
            scrollbar_button_color="#CBD9E4", scrollbar_button_hover_color="#B5C8D7",
        )
        self.scroll.pack(fill="both", expand=True)
        self.scroll.grid_columnconfigure(0, weight=1)

    def on_show(self, **kwargs):
        for anak in self.scroll.winfo_children():
            anak.destroy()
        self._vars.clear()
        self._balik.clear()
        self._bangun()

    # ------------------------------------------------------------- kerangka
    def _bangun(self):
        self._kriteria = self.layanan.daftar_kriteria()
        matriks = self.layanan.ambil_matriks_ahp()
        n = len(self._kriteria)

        # ---------------- judul ------------------------------------------
        kepala = ctk.CTkFrame(self.scroll, fg_color="transparent")
        kepala.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 4))
        kepala.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kepala, text="Penilaian Perbandingan Berpasangan (AHP)", font=font(20, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(kepala, text="Bandingkan tingkat kepentingan antar kriteria memakai skala Saaty 1–9; "
                                   "konsistensi diuji otomatis.",
                     font=font(12), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w")
        kanan = ctk.CTkFrame(kepala, fg_color="transparent")
        kanan.grid(row=0, column=1, rowspan=2, sticky="e")
        Tombol(kanan, "Isi Matriks Contoh", perintah=self._isi_contoh, jenis="biru", lebar=165
               ).grid(row=0, column=0, padx=(0, 8))
        Tombol(kanan, "Reset (Semua = 1)", perintah=self._reset, jenis="redup", lebar=150).grid(row=0, column=1)

        # ---------------- panduan singkat --------------------------------
        panduan = ctk.CTkFrame(self.scroll, fg_color=WARNA["teal_muda"], corner_radius=16)
        panduan.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        panduan.grid_columnconfigure(1, weight=1)
        bubble = ctk.CTkFrame(panduan, width=36, height=36, corner_radius=12, fg_color="#CDEDF0")
        bubble.grid(row=0, column=0, padx=(14, 10), pady=10)
        bubble.grid_propagate(False)
        Ikon(bubble, "info", 18, WARNA["teal_tua"], "#CDEDF0").place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(
            panduan,
            text="Cara mengisi: bandingkan kriteria pada BARIS terhadap kriteria pada KOLOM.  "
                 "1 = sama penting · 3 = sedikit lebih penting · 5 = lebih penting · 7 = sangat penting · "
                 "9 = mutlak lebih penting.  Sel di bawah diagonal terisi otomatis (nilai kebalikan).",
            font=font(11), text_color=WARNA["teks"], anchor="w", justify="left", wraplength=760,
        ).grid(row=0, column=1, sticky="w", padx=(0, 14), pady=10)

        # ---------------- kartu matriks ----------------------------------
        kartu_matriks = Kartu(self.scroll)
        kartu_matriks.grid(row=2, column=0, sticky="ew", padx=6, pady=8)
        kartu_matriks.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kartu_matriks, text="Matriks Perbandingan Kriteria", font=font(14, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(kartu_matriks, text="Contoh: baris Pendapatan bernilai 3 pada kolom Desil berarti "
                                          "Pendapatan dinilai 3 kali lebih penting daripada Desil.",
                     font=font(11), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 8))

        kanvas_gulir = ctk.CTkScrollableFrame(
            kartu_matriks, orientation="horizontal", height=48 + n * 38 + 30,
            fg_color="transparent", scrollbar_button_color="#D5E1EA",
            scrollbar_button_hover_color="#BFD0DE",
        )
        kanvas_gulir.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))

        kisi = ctk.CTkFrame(kanvas_gulir, fg_color="transparent")
        kisi.grid(row=0, column=0, padx=4, pady=4)

        # pojok + header kolom
        ctk.CTkLabel(kisi, text="Baris ↓   Kolom →", width=150, height=40, font=font(10, "bold"),
                     text_color=WARNA["teks_lembut"], anchor="w").grid(row=0, column=0, sticky="w", padx=(4, 8))
        for j, k in enumerate(self._kriteria):
            ctk.CTkLabel(kisi, text=k.singkat, width=62, height=44, font=font(10, "bold"),
                         text_color=WARNA["teks"], wraplength=62, justify="center"
                         ).grid(row=0, column=j + 1, padx=2, pady=(0, 4))

        nilai_awal = {}
        if matriks is not None:
            for i in range(n):
                for j in range(i + 1, n):
                    nilai_awal[(i, j)] = AHPSPK.label_skala(matriks[i][j])

        for i, k in enumerate(self._kriteria):
            ctk.CTkLabel(kisi, text=k.nama, width=150, height=34, font=font(12, "bold"),
                         text_color=WARNA["teks"], anchor="w").grid(row=i + 1, column=0, sticky="w", padx=(4, 8), pady=3)
            for j in range(n):
                sel = (i + 1, j + 1)
                if j > i:
                    var = tk.StringVar(value=nilai_awal.get((i, j), "1"))
                    self._vars[(i, j)] = var
                    menu = ctk.CTkOptionMenu(
                        kisi, values=AHPSPK.SKALA, variable=var, width=62, height=32, corner_radius=9,
                        font=font(11, "bold"), fg_color="#F1F6FA", button_color="#D7E6F0",
                        button_hover_color="#C4D9E7", text_color=WARNA["teks"],
                        dropdown_fg_color="#FFFFFF", dropdown_hover_color=WARNA["teal_muda"],
                        dropdown_text_color=WARNA["teks"], dropdown_font=font(12),
                        command=lambda _nilai: self._berubah(),
                    )
                    menu.grid(row=sel[0], column=sel[1], padx=2, pady=3)
                elif j == i:
                    ctk.CTkLabel(kisi, text="1", width=62, height=32, corner_radius=9,
                                 fg_color=WARNA["teal_muda"], text_color=WARNA["teal_tua"],
                                 font=font(12, "bold")).grid(row=sel[0], column=sel[1], padx=2, pady=3)
                else:
                    label = ctk.CTkLabel(kisi, text="—", width=62, height=32, corner_radius=9,
                                         fg_color="#F7FAFC", text_color=WARNA["teks_lembut"], font=font(11))
                    label.grid(row=sel[0], column=sel[1], padx=2, pady=3)
                    self._balik[(i, j)] = label

        # ---------------- kartu status konsistensi ------------------------
        self._kartu_status = Kartu(self.scroll)
        self._kartu_status.grid(row=3, column=0, sticky="ew", padx=6, pady=8)
        self._kartu_status.grid_columnconfigure(0, weight=1)

        # ---------------- kartu bobot prioritas ---------------------------
        self._kartu_bobot = Kartu(self.scroll)
        self._kartu_bobot.grid(row=4, column=0, sticky="ew", padx=6, pady=(8, 4))
        self._kartu_bobot.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.scroll, text="", height=8).grid(row=5, column=0)

        # tampilan awal (pratinjau tanpa menyimpan)
        self._perbarui(matriks)

    # ------------------------------------------------------ perhitungan
    def _matriks_sekarang(self) -> list:
        n = len(self._kriteria)
        matriks = [[1.0] * n for _ in range(n)]
        for (i, j), var in self._vars.items():
            nilai = AHPSPK.parse_skala(var.get())
            matriks[i][j] = nilai
            matriks[j][i] = 1.0 / nilai
        return matriks

    def _perbarui(self, matriks=None):
        if matriks is None:
            matriks = self._matriks_sekarang()
        hasil = self.layanan.uji_konsistensi(matriks)
        for (i, j), label in self._balik.items():
            label.configure(text=AHPSPK.label_skala(matriks[i][j]))
        self._terakhir_konsisten = hasil["konsisten"]
        self._perbarui_status(hasil)
        self._perbarui_bobot(hasil)

    def _berubah(self):
        """Dipanggil setiap kali pengguna mengubah satu sel matriks."""
        matriks = self._matriks_sekarang()
        hasil = self.layanan.uji_konsistensi(matriks)
        self.layanan.simpan_matriks_ahp(matriks)
        if hasil["konsisten"]:
            self.layanan.terapkan_bobot(hasil["bobot"], "ahp")
        self._perbarui(matriks)

    # --------------------------------------------------- kartu konsistensi
    def _perbarui_status(self, hasil: dict):
        for anak in self._kartu_status.winfo_children():
            anak.destroy()
        n = hasil["n"]
        if n <= 2:
            judul, sub = "Konsistensi Otomatis Terpenuhi", "Matriks berukuran 2×2 atau kurang selalu dianggap konsisten."
            bubble, ikon, warna_ikon = WARNA["hijau_muda"], "centang", WARNA["hijau_teks"]
        elif hasil["konsisten"]:
            judul = "Matriks Konsisten"
            sub = f"Nilai CR = {fmt(hasil['cr'])} ≤ {fmt(BATAS_CR, 2)} — bobot prioritas valid dan langsung diterapkan."
            bubble, ikon, warna_ikon = WARNA["hijau_muda"], "centang", WARNA["hijau_teks"]
        else:
            judul = "Matriks Tidak Konsisten"
            sub = (f"Nilai CR = {fmt(hasil['cr'])} > {fmt(BATAS_CR, 2)} — perbaiki nilai perbandingan. "
                   "Bobot kriteria belum diperbarui.")
            bubble, ikon, warna_ikon = WARNA["merah_muda"], "peringatan", WARNA["merah_teks"]

        kiri = ctk.CTkFrame(self._kartu_status, fg_color="transparent")
        kiri.grid(row=0, column=0, sticky="w", padx=18, pady=16)
        bulat = ctk.CTkFrame(kiri, width=52, height=52, corner_radius=18, fg_color=bubble)
        bulat.grid(row=0, column=0, rowspan=2, padx=(0, 12))
        bulat.grid_propagate(False)
        Ikon(bulat, ikon, 26, warna_ikon, bubble).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(kiri, text=judul, font=font(15, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(kiri, text=sub, font=font(11), text_color=WARNA["teks_lembut"], anchor="w",
                     wraplength=520, justify="left").grid(row=1, column=1, sticky="w")

        metrik = ctk.CTkFrame(self._kartu_status, fg_color="transparent")
        metrik.grid(row=0, column=1, sticky="e", padx=(10, 16), pady=14)
        angka = [
            ("λ maks", fmt(hasil["lambda_max"], 3) if hasil["lambda_max"] is not None else "—", WARNA["teks"]),
            ("CI", fmt(hasil["ci"], 4), WARNA["teks"]),
            ("RI", fmt(hasil["ri"], 2), WARNA["teks"]),
            ("CR", fmt(hasil["cr"], 3), WARNA["hijau_teks"] if hasil["konsisten"] else WARNA["merah_teks"]),
        ]
        for idx, (label, nilai, warna_nilai) in enumerate(angka):
            kotak = ctk.CTkFrame(metrik, width=92, height=62, corner_radius=14, fg_color="#F7FAFC")
            kotak.grid(row=0, column=idx, padx=4)
            kotak.grid_propagate(False)
            ctk.CTkLabel(kotak, text=label, font=font(10, "bold"), text_color=WARNA["teks_lembut"]
                         ).place(relx=0.5, y=14, anchor="center")
            ctk.CTkLabel(kotak, text=nilai, font=font(14, "bold"), text_color=warna_nilai
                         ).place(relx=0.5, y=39, anchor="center")

        ctk.CTkLabel(
            self._kartu_status,
            text="Rumus: CI = (λ maks − n) / (n − 1)   ·   CR = CI / RI   ·   Matriks dinyatakan konsisten bila CR ≤ 0,10.",
            font=font(10), text_color=WARNA["teks_redup"], anchor="w",
        ).grid(row=1, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 10))

    # ------------------------------------------------------- kartu bobot
    def _perbarui_bobot(self, hasil: dict):
        for anak in self._kartu_bobot.winfo_children():
            anak.destroy()
        ctk.CTkLabel(self._kartu_bobot, text="Bobot Prioritas Kriteria (Hasil AHP)", font=font(14, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 0))

        sumber = self.layanan.sumber_bobot()
        if not hasil["konsisten"]:
            catatan = "Bobot belum diterapkan karena matriks tidak konsisten."
            warna_catatan = WARNA["merah_teks"]
        elif sumber == "ahp":
            catatan = "Bobot aktif saat ini bersumber dari perhitungan AHP dan tersimpan otomatis."
            warna_catatan = WARNA["teks_lembut"]
        else:
            catatan = "Bobot aktif saat ini diatur manual. Ubah salah satu sel untuk menerapkan bobot hasil AHP."
            warna_catatan = WARNA["oranye_teks"]
        ctk.CTkLabel(self._kartu_bobot, text=catatan, font=font(11), text_color=warna_catatan,
                     anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 8))

        data = []
        for k, bobot in zip(self._kriteria, hasil["bobot"]):
            data.append((k.nama, bobot * 100, f"{fmt(bobot * 100, 1)}%"))
        GrafikBatang(self._kartu_bobot, data, bg=WARNA["kartu"], warna=WARNA["teal"],
                     tinggi_baris=32, lebar_label=140, ukuran_font=10
                     ).grid(row=2, column=0, sticky="ew", padx=(16, 16), pady=(0, 14))

        total = sum(hasil["bobot"]) * 100
        Lencana(self._kartu_bobot, f"Total bobot {fmt(total, 1)}%", WARNA["teal_tua"],
                WARNA["teal_muda"]).grid(row=0, column=1, sticky="e", padx=(0, 18), pady=(16, 0))
        self._kartu_bobot.grid_columnconfigure(1, weight=0)

    # -------------------------------------------------------------- aksi
    def _isi_contoh(self):
        matriks = self.layanan.matriks_contoh()
        for (i, j), var in self._vars.items():
            var.set(AHPSPK.label_skala(matriks[i][j]))
        self._berubah()
        self.app.toast("Matriks contoh diterapkan — bobot AHP diperbarui.")

    def _reset(self):
        for var in self._vars.values():
            var.set("1")
        self._berubah()
        self.app.toast("Semua perbandingan disetel 1 (sama penting).", "info")
