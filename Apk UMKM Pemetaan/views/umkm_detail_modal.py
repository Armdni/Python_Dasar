"""Modal Detail lengkap UMKM beserta analisis UMKM terdekat (Haversine)."""

from __future__ import annotations

import webbrowser
from typing import TYPE_CHECKING

import customtkinter as ctk

import config
from models.umkm import UMKM
from services.geo_service import GeoService
from utils.image_utils import load_resized_image
from utils.scrolling import make_scrollable_frame
from utils.validators import format_rupiah

if TYPE_CHECKING:
    from views.main_window import MainWindow


class UMKMDetailModal(ctk.CTkToplevel):
    """Menampilkan profil lengkap UMKM, foto usaha, tombol peta & UMKM terdekat."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow", umkm: UMKM) -> None:
        super().__init__(master)
        self.app = app
        self.theme = app.theme
        self.umkm = umkm
        c = self.theme.colors

        self.title(f"Detail UMKM — {umkm.nama_usaha}")
        self.geometry("680x620")
        self.minsize(560, 480)
        self.configure(fg_color=c["bg"])
        self.grab_set()
        self.transient(master.winfo_toplevel())

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        scroll = make_scrollable_frame(self, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew", padx=16, pady=12)
        scroll.grid_columnconfigure(0, weight=1)

        # Header profil dengan foto
        top = ctk.CTkFrame(scroll, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=14)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        top.grid_columnconfigure(1, weight=1)

        pil = load_resized_image(umkm.foto_path, (210, 145), rounded=True)
        if pil is not None:
            self._img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(210, 145))
            ctk.CTkLabel(top, image=self._img, text="").grid(row=0, column=0, rowspan=4, padx=14, pady=14)

        badge_row = ctk.CTkFrame(top, fg_color="transparent")
        badge_row.grid(row=0, column=1, sticky="w", padx=(0, 14), pady=(14, 2))
        ctk.CTkLabel(
            badge_row, text=f"  {umkm.kategori_nama}  ", fg_color=umkm.kategori_warna or c["primary"],
            text_color="#FFFFFF", corner_radius=8, font=(config.FONT_FAMILY, 10, "bold"), height=22,
        ).pack(side="left", padx=(0, 6))
        status_col = {"Aktif": c["success"], "Perlu Verifikasi": c["warning"], "Tidak Aktif": c["danger"]}.get(umkm.status, c["info"])
        ctk.CTkLabel(
            badge_row, text=f"  {umkm.status}  ", fg_color=status_col,
            text_color="#FFFFFF", corner_radius=8, font=(config.FONT_FAMILY, 10, "bold"), height=22,
        ).pack(side="left")

        ctk.CTkLabel(
            top, text=umkm.nama_usaha, font=(config.FONT_FAMILY, 19, "bold"),
            text_color=c["text"], anchor="w", wraplength=380, justify="left",
        ).grid(row=1, column=1, sticky="w", padx=(0, 14), pady=(4, 2))
        ctk.CTkLabel(
            top, text=f"Kode: {umkm.kode} • Skala {umkm.skala_usaha} • Berdiri {umkm.tahun_berdiri}",
            font=(config.FONT_FAMILY, 11), text_color=c["text_muted"], anchor="w",
        ).grid(row=2, column=1, sticky="w", padx=(0, 14))
        ctk.CTkLabel(
            top, text=f"Pemilik: {umkm.nama_pemilik}",
            font=(config.FONT_FAMILY, 12, "bold"), text_color=c["primary"], anchor="w",
        ).grid(row=3, column=1, sticky="nw", padx=(0, 14), pady=(4, 14))

        # Grid detail informasi
        info_card = ctk.CTkFrame(scroll, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=14)
        info_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        info_card.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(info_card, text="Informasi Lengkap Usaha", font=(config.FONT_FAMILY, 13, "bold"), text_color=c["text"]).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(12, 6))

        rows = [
            ("Kecamatan", f"Kec. {umkm.kecamatan_nama}"),
            ("Kelurahan", umkm.kelurahan or "-"),
            ("Alamat", umkm.alamat),
            ("No. HP / WA", umkm.no_hp or "-"),
            ("Jam Operasional", umkm.jam_operasional or "-"),
            ("Koordinat", umkm.koordinat_text),
            ("Estimasi Omzet/Bulan", format_rupiah(umkm.omzet_bulanan)),
            ("Jumlah Karyawan", f"{umkm.jumlah_karyawan} orang"),
            ("Nomor NIB", umkm.nib or "Belum terdaftar"),
            ("Tanggal Pendataan", umkm.tanggal_input or "-"),
        ]
        for idx, (lbl, val) in enumerate(rows):
            r = 1 + (idx // 2)
            col = idx % 2
            box = ctk.CTkFrame(info_card, fg_color=c["surface_alt"], corner_radius=8)
            box.grid(row=r, column=col, sticky="ew", padx=(16 if col == 0 else 6, 6 if col == 0 else 16), pady=4)
            ctk.CTkLabel(box, text=lbl, font=(config.FONT_FAMILY, 9, "bold"), text_color=c["text_muted"]).pack(anchor="w", padx=10, pady=(6, 0))
            ctk.CTkLabel(box, text=val, font=(config.FONT_FAMILY, 11), text_color=c["text"], wraplength=260, justify="left").pack(anchor="w", padx=10, pady=(0, 6))

        if umkm.deskripsi:
            desc_box = ctk.CTkFrame(info_card, fg_color=c["surface_alt"], corner_radius=8)
            desc_box.grid(row=7, column=0, columnspan=2, sticky="ew", padx=16, pady=(6, 14))
            ctk.CTkLabel(desc_box, text="Deskripsi Usaha", font=(config.FONT_FAMILY, 9, "bold"), text_color=c["text_muted"]).pack(anchor="w", padx=10, pady=(6, 2))
            ctk.CTkLabel(desc_box, text=umkm.deskripsi, font=(config.FONT_FAMILY, 11), text_color=c["text"], wraplength=560, justify="left").pack(anchor="w", padx=10, pady=(0, 8))

        # UMKM Terdekat (Haversine)
        near_card = ctk.CTkFrame(scroll, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=14)
        near_card.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkLabel(
            near_card,
            text="📍 5 UMKM Terdekat (Perhitungan Rumus Haversine)",
            font=(config.FONT_FAMILY, 13, "bold"),
            text_color=c["text"],
        ).pack(anchor="w", padx=16, pady=(12, 6))

        nearest = GeoService.find_nearest(umkm, app.umkm_repo.get_all(), limit=5)
        for neighbor, dist in nearest:
            item_row = ctk.CTkFrame(near_card, fg_color=c["surface_alt"], corner_radius=8)
            item_row.pack(fill="x", padx=16, pady=3)
            ctk.CTkLabel(
                item_row,
                text=f"●  {neighbor.nama_usaha} ({neighbor.kategori_nama})",
                font=(config.FONT_FAMILY, 11),
                text_color=c["text"],
                anchor="w",
            ).pack(side="left", padx=10, pady=7)
            ctk.CTkLabel(
                item_row,
                text=GeoService.format_distance(dist),
                font=(config.FONT_FAMILY, 10, "bold"),
                text_color=c["primary"],
            ).pack(side="right", padx=10, pady=7)
        ctk.CTkFrame(near_card, fg_color="transparent", height=8).pack()

        # Footer aksi
        footer = ctk.CTkFrame(self, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=0)
        footer.grid(row=1, column=0, sticky="ew")
        ctk.CTkButton(
            footer, text="🗺 Fokus di Peta Aplikasi", height=36, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"],
            command=self._focus_map,
        ).pack(side="left", padx=(16, 6), pady=12)
        ctk.CTkButton(
            footer, text="🧭 Rute Google Maps", height=36, corner_radius=8,
            fg_color=c["accent"], hover_color=c["accent_hover"],
            command=lambda: webbrowser.open(GeoService.google_maps_directions_url(umkm.latitude, umkm.longitude)),
        ).pack(side="left", padx=6, pady=12)
        ctk.CTkButton(
            footer, text="Tutup", height=36, width=96, corner_radius=8,
            fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"],
            command=self.destroy,
        ).pack(side="right", padx=16, pady=12)

        app.scroll_controller.register_frame(scroll)

    def _focus_map(self) -> None:
        target = self.umkm
        self.destroy()
        self.app.focus_umkm_on_map(target)
