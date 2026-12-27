"""Halaman Pengolahan Data Kriteria (10 kriteria + tipe + bobot)."""

import customtkinter as ctk

from app.config import WARNA
from app.services.spk_service import ValidasiError
from app.ui.icons import Ikon
from app.ui.theme import fmt, font, warna_tipe
from app.ui.widgets import DialogDasar, Kartu, Lencana, Tombol, konfirmasi


class DialogKriteria(DialogDasar):
    """Form ubah kriteria: nama, tipe Benefit/Cost, bobot, dan deskripsi."""

    def __init__(self, parent, layanan, kriteria):
        super().__init__(parent, f"Ubah Kriteria — {kriteria.nama}", 540, 612)
        self._layanan = layanan
        self._kriteria = kriteria

        wadah = ctk.CTkFrame(self, fg_color=WARNA["kartu"], corner_radius=20,
                             border_width=1, border_color=WARNA["garis"])
        wadah.pack(fill="both", expand=True, padx=16, pady=16)
        wadah.pack_propagate(False)
        isi = ctk.CTkFrame(wadah, fg_color="transparent")
        isi.pack(fill="both", expand=True, padx=22, pady=20)
        isi.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(isi, text=f"Kriteria ke-{kriteria.urutan + 1}", font=font(11, "bold"),
                     text_color=WARNA["teal_tua"], anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(isi, text=kriteria.nama, font=font(19, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=1, column=0, sticky="w", pady=(0, 12))

        ctk.CTkLabel(isi, text="Nama Kriteria", font=font(12, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=2, column=0, sticky="w")
        self._entry_nama = ctk.CTkEntry(isi, height=40, corner_radius=11, font=font(13),
                                        fg_color="#F5F9FC", border_color=WARNA["garis"],
                                        text_color=WARNA["teks"])
        self._entry_nama.insert(0, kriteria.nama)
        self._entry_nama.grid(row=3, column=0, sticky="ew", pady=(4, 12))

        ctk.CTkLabel(isi, text="Tipe Kriteria", font=font(12, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=4, column=0, sticky="w")
        self._seg_tipe = ctk.CTkSegmentedButton(
            isi, values=["Benefit", "Cost"], height=38, corner_radius=11, font=font(12, "bold"),
            selected_color=WARNA["teal"], selected_hover_color=WARNA["teal_hover"],
            unselected_color=WARNA["latar_bar"], unselected_hover_color="#DCE7EF",
            text_color=WARNA["teks"],
        )
        self._seg_tipe.set(kriteria.tipe)
        self._seg_tipe.grid(row=5, column=0, sticky="ew", pady=(4, 4))
        ctk.CTkLabel(
            isi, text="Benefit: nilai dasar makin besar → skor makin tinggi.  Cost: nilai dasar makin besar → skor makin rendah.",
            font=font(10), text_color=WARNA["teks_lembut"], anchor="w", justify="left", wraplength=450,
        ).grid(row=6, column=0, sticky="w", pady=(0, 12))

        ctk.CTkLabel(isi, text="Bobot Kriteria (%)", font=font(12, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=7, column=0, sticky="w")
        self._entry_bobot = ctk.CTkEntry(isi, height=40, corner_radius=11, font=font(13),
                                         fg_color="#F5F9FC", border_color=WARNA["garis"],
                                         text_color=WARNA["teks"], placeholder_text="Contoh: 12,5")
        self._entry_bobot.insert(0, fmt(kriteria.bobot * 100, 1))
        self._entry_bobot.grid(row=8, column=0, sticky="ew", pady=(4, 2))
        ctk.CTkLabel(
            isi, text="Sisa bobot otomatis dibagikan proporsional ke kriteria lain agar total tetap 100%.",
            font=font(10), text_color=WARNA["teks_lembut"], anchor="w",
        ).grid(row=9, column=0, sticky="w", pady=(0, 12))

        ctk.CTkLabel(isi, text="Deskripsi", font=font(12, "bold"), text_color=WARNA["teks"], anchor="w"
                     ).grid(row=10, column=0, sticky="w")
        self._entry_deskripsi = ctk.CTkEntry(isi, height=40, corner_radius=11, font=font(13),
                                             fg_color="#F5F9FC", border_color=WARNA["garis"],
                                             text_color=WARNA["teks"])
        self._entry_deskripsi.insert(0, kriteria.deskripsi)
        self._entry_deskripsi.grid(row=11, column=0, sticky="ew", pady=(4, 6))

        self._label_galat = ctk.CTkLabel(isi, text="", font=font(11, "bold"),
                                         text_color=WARNA["merah_teks"], anchor="w", wraplength=450)
        self._label_galat.grid(row=12, column=0, sticky="w", pady=(0, 6))

        baris_tombol = ctk.CTkFrame(isi, fg_color="transparent")
        baris_tombol.grid(row=13, column=0, sticky="e", pady=(2, 0))
        Tombol(baris_tombol, "Batal", perintah=self.tutup, jenis="redup", lebar=104).grid(row=0, column=0, padx=(0, 8))
        Tombol(baris_tombol, "Simpan Perubahan", perintah=self._simpan, lebar=170).grid(row=0, column=1)

    def _simpan(self):
        try:
            nama = self._entry_nama.get().strip()
            deskripsi = self._entry_deskripsi.get().strip()
            teks_bobot = self._entry_bobot.get().strip().replace(",", ".")
            try:
                persen = float(teks_bobot)
            except ValueError:
                raise ValidasiError("Bobot harus berupa angka (contoh: 12,5).")
            if not (0 < persen < 100):
                raise ValidasiError("Bobot harus lebih dari 0% dan kurang dari 100%.")

            k = self._kriteria
            k.nama = nama
            k.tipe = self._seg_tipe.get()
            k.deskripsi = deskripsi
            self._layanan.simpan_kriteria(k)
            self._layanan.atur_bobot_manual(k.key, persen / 100.0)
        except (ValidasiError, ValueError) as galat:
            self._label_galat.configure(text=str(galat))
            return
        self.hasil = True
        self.tutup()


class HalamanKriteria(ctk.CTkFrame):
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
        kriteria = self.layanan.daftar_kriteria()
        sumber = self.layanan.sumber_bobot()

        # ---------------- judul halaman -----------------------------------
        kepala = ctk.CTkFrame(self.scroll, fg_color="transparent")
        kepala.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 4))
        kepala.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(kepala, text="Pengolahan Data Kriteria", font=font(20, "bold"),
                     text_color=WARNA["teks"], anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(kepala, text="Kelola 10 kriteria penilaian penerima bantuan sosial beserta tipe dan bobotnya.",
                     font=font(12), text_color=WARNA["teks_lembut"], anchor="w").grid(row=1, column=0, sticky="w")
        kanan = ctk.CTkFrame(kepala, fg_color="transparent")
        kanan.grid(row=0, column=1, rowspan=2, sticky="e")
        Tombol(kanan, "Reset Bobot Merata", perintah=self._reset_merata, jenis="redup", lebar=165
               ).grid(row=0, column=0, padx=(0, 8))
        Tombol(kanan, "Hitung Bobot via AHP", perintah=lambda: self.app.buka("ahp"), lebar=170).grid(row=0, column=1)

        # ---------------- info sumber bobot -------------------------------
        info = ctk.CTkFrame(self.scroll, fg_color=WARNA["teal_muda"], corner_radius=16)
        info.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        info.grid_columnconfigure(1, weight=1)
        bubble = ctk.CTkFrame(info, width=36, height=36, corner_radius=12, fg_color="#CDEDF0")
        bubble.grid(row=0, column=0, rowspan=2, padx=(14, 10), pady=10)
        bubble.grid_propagate(False)
        Ikon(bubble, "info", 18, WARNA["teal_tua"], "#CDEDF0").place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(info, text="Total bobot saat ini", font=font(11), text_color=WARNA["teal_tua"], anchor="w"
                     ).grid(row=0, column=1, sticky="w", pady=(10, 0))
        total = sum(k.bobot for k in kriteria)
        ctk.CTkLabel(
            info,
            text=f"{fmt(total * 100, 1)}%  ·  Sumber bobot: {'Perhitungan AHP' if sumber == 'ahp' else 'Diatur manual'}",
            font=font(13, "bold"), text_color=WARNA["teks"], anchor="w",
        ).grid(row=1, column=1, sticky="w", pady=(0, 10))
        Lencana(info, "AHP" if sumber == "ahp" else "Manual",
                WARNA["teal_tua"] if sumber == "ahp" else WARNA["oranye_teks"],
                "#CDEDF0" if sumber == "ahp" else WARNA["oranye_muda"]).grid(row=0, column=2, rowspan=2, padx=(10, 16))

        # ---------------- header tabel ------------------------------------
        header = ctk.CTkFrame(self.scroll, fg_color="transparent")
        header.grid(row=2, column=0, sticky="ew", padx=6, pady=(8, 2))
        header.grid_columnconfigure(4, weight=1)
        gaya_judul = dict(font=font(10, "bold"), text_color=WARNA["teks_lembut"])
        ctk.CTkLabel(header, text="NO", width=34, anchor="center", **gaya_judul
                     ).grid(row=0, column=0, padx=(12, 12))
        ctk.CTkLabel(header, text="KRITERIA", width=190, anchor="w", **gaya_judul
                     ).grid(row=0, column=1, sticky="w", padx=(0, 8))
        ctk.CTkLabel(header, text="TIPE", width=86, anchor="w", **gaya_judul
                     ).grid(row=0, column=2, sticky="w", padx=(0, 10))
        ctk.CTkLabel(header, text="BOBOT", width=170, anchor="w", **gaya_judul
                     ).grid(row=0, column=3, sticky="w", padx=(0, 10))
        ctk.CTkLabel(header, text="DESKRIPSI", anchor="w", **gaya_judul
                     ).grid(row=0, column=4, sticky="w", padx=(0, 12))
        ctk.CTkLabel(header, text="AKSI", width=66, anchor="center", **gaya_judul
                     ).grid(row=0, column=5, padx=(0, 12))

        # ---------------- daftar kriteria ----------------------------------
        for idx, k in enumerate(kriteria):
            self._baris_kriteria(idx, k).grid(row=3 + idx, column=0, sticky="ew", padx=6, pady=4)

        ctk.CTkLabel(self.scroll, text="", height=8).grid(row=3 + len(kriteria), column=0)

    def _baris_kriteria(self, idx: int, k) -> Kartu:
        baris = Kartu(self.scroll, corner_radius=16)
        baris.grid_columnconfigure(4, weight=1)

        ctk.CTkLabel(baris, text=f"{idx + 1:02d}", width=34, height=34, corner_radius=12,
                     fg_color=WARNA["latar_bar"], text_color=WARNA["teks_lembut"], font=font(12, "bold")
                     ).grid(row=0, column=0, padx=(12, 12), pady=12)
        ctk.CTkLabel(baris, text=k.nama, width=190, font=font(13, "bold"), text_color=WARNA["teks"],
                     anchor="w").grid(row=0, column=1, sticky="w", padx=(0, 8))

        wadah_tipe = ctk.CTkFrame(baris, width=86, height=24, fg_color="transparent")
        wadah_tipe.grid(row=0, column=2, sticky="w", padx=(0, 10))
        wadah_tipe.grid_propagate(False)
        warna_teks, warna_latar = warna_tipe(k.tipe)
        Lencana(wadah_tipe, k.tipe, warna_teks, warna_latar).place(x=0, rely=0.5, anchor="w")

        bobot_frame = ctk.CTkFrame(baris, fg_color="transparent", width=170, height=24)
        bobot_frame.grid(row=0, column=3, sticky="w", padx=(0, 10))
        bobot_frame.grid_propagate(False)
        ctk.CTkLabel(bobot_frame, text=f"{fmt(k.bobot * 100, 1)}%", width=56, font=font(13, "bold"),
                     text_color=WARNA["teks"], anchor="w").place(x=0, rely=0.5, anchor="w")
        progress = ctk.CTkProgressBar(bobot_frame, width=92, height=7, corner_radius=4,
                                      fg_color=WARNA["latar_bar"], progress_color=WARNA["teal"])
        progress.place(x=62, rely=0.5, anchor="w")
        progress.set(max(0.0, min(1.0, k.bobot)))

        ctk.CTkLabel(baris, text=k.deskripsi, font=font(11), text_color=WARNA["teks_lembut"],
                     anchor="w", justify="left", wraplength=300).grid(row=0, column=4, sticky="w", padx=(0, 12))

        Tombol(baris, "Ubah", perintah=lambda key=k.key: self._ubah(key), jenis="biru",
               lebar=66, tinggi=32, ukuran_font=11).grid(row=0, column=5, padx=(0, 12))
        return baris

    # ------------------------------------------------------------- aksi
    def _ubah(self, key: str):
        kriteria = self.layanan.ambil_kriteria(key)
        dialog = DialogKriteria(self, self.layanan, kriteria)
        dialog.tampilkan()
        if dialog.hasil:
            self.on_show()
            self.app.toast(f"Kriteria {kriteria.nama} berhasil diperbarui.")

    def _reset_merata(self):
        ok = konfirmasi(
            self, "Reset Bobot Merata?",
            "Seluruh kriteria akan diberi bobot sama besar (10%). Pengaturan bobot manual sebelumnya akan diganti.",
            "Ya, Reset", bahaya=False,
        )
        if ok:
            self.layanan.reset_bobot_merata()
            self.on_show()
            self.app.toast("Bobot seluruh kriteria disetel merata (10%).")
