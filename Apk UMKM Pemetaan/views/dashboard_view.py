"""Halaman Dashboard Utama — Ringkasan KPI, Grafik Visual, Mini-Peta, & Data Terbaru."""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Optional

import customtkinter as ctk

import config
from models.umkm import UMKM
from services.stats_service import StatsService
from utils.scrolling import make_scrollable_frame
from utils.validators import format_rupiah
from views.base_view import BaseView
from views.components.charts import ChartCard
from views.components.map_widget import SmartMapPanel
from views.components.widgets import CardFrame, SectionHeader, StatCard, StyledTreeview
from views.umkm_detail_modal import UMKMDetailModal

if TYPE_CHECKING:
    from views.main_window import MainWindow


class DashboardView(BaseView):
    """Dashboard eksekutif Kota Pematangsiantar dengan scroll halus dan filter global."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._recent_items: dict[str, UMKM] = {}
        self._last_filtered: List[UMKM] = []

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.scroll = make_scrollable_frame(self, fg_color="transparent")
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)
        self.scrollable_frame = self.scroll

        c = self.theme.colors

        # Bar filter cepat global
        self.filter_bar = CardFrame(self.scroll, self.theme)
        self.filter_bar.grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 12))
        self.filter_bar.grid_columnconfigure(0, weight=1)

        self._welcome_lbl = ctk.CTkLabel(
            self.filter_bar,
            text="Ringkasan Sebaran UMKM Kota Pematangsiantar",
            font=(config.FONT_FAMILY, 13, "bold"),
            text_color=c["text"],
        )
        self._welcome_lbl.grid(row=0, column=0, sticky="w", padx=16, pady=12)

        controls = ctk.CTkFrame(self.filter_bar, fg_color="transparent")
        controls.grid(row=0, column=1, sticky="e", padx=14, pady=8)

        self.opt_kec = ctk.CTkOptionMenu(
            controls, values=["Semua Kecamatan"], width=170, height=34, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=lambda _v: self.refresh(),
        )
        self.opt_kec.pack(side="left", padx=4)

        self.opt_kat = ctk.CTkOptionMenu(
            controls, values=["Semua Kategori"], width=180, height=34, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=lambda _v: self.refresh(),
        )
        self.opt_kat.pack(side="left", padx=4)

        ctk.CTkButton(
            controls, text="↻ Segarkan", width=96, height=34, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"],
            font=(config.FONT_FAMILY, 11, "bold"), command=self.refresh,
        ).pack(side="left", padx=(6, 0))

        # Baris KPI Cards (5 kartu responsif)
        kpi_grid = ctk.CTkFrame(self.scroll, fg_color="transparent")
        kpi_grid.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        for i in range(5):
            kpi_grid.grid_columnconfigure(i, weight=1, uniform="kpi")

        self.card_total = StatCard(kpi_grid, self.theme, "TOTAL UMKM", "0", "Terdata di sistem", "#0D9488", "🏪")
        self.card_total.grid(row=0, column=0, sticky="ew", padx=(4, 6))
        self.card_aktif = StatCard(kpi_grid, self.theme, "UMKM AKTIF", "0", "Beroperasi normal", "#10B981", "✅")
        self.card_aktif.grid(row=0, column=1, sticky="ew", padx=6)
        self.card_kec = StatCard(kpi_grid, self.theme, "KECAMATAN", "0", "Dari 8 kecamatan", "#3B82F6", "📍")
        self.card_kec.grid(row=0, column=2, sticky="ew", padx=6)
        self.card_kar = StatCard(kpi_grid, self.theme, "TENAGA KERJA", "0", "Estimasi terserap", "#8B5CF6", "👥")
        self.card_kar.grid(row=0, column=3, sticky="ew", padx=6)
        self.card_omzet = StatCard(kpi_grid, self.theme, "OMZET / BULAN", "Rp 0", "Akumulasi estimasi", "#F59E0B", "💰")
        self.card_omzet.grid(row=0, column=4, sticky="ew", padx=(6, 4))

        # Baris Grafik 1: Bar Kecamatan & Donut Kategori
        charts_row1 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        charts_row1.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        charts_row1.grid_columnconfigure((0, 1), weight=1, uniform="ch1")

        self.chart_kec = ChartCard(
            charts_row1, self.theme,
            "Distribusi UMKM per Kecamatan",
            "Jumlah unit usaha di 8 kecamatan Kota Pematangsiantar",
            figsize=(5.6, 3.0),
        )
        self.chart_kec.grid(row=0, column=0, sticky="nsew", padx=(4, 6))

        self.chart_kat = ChartCard(
            charts_row1, self.theme,
            "Proporsi per Kategori Usaha",
            "Komposisi sektor usaha terdaftar",
            figsize=(5.6, 3.0),
        )
        self.chart_kat.grid(row=0, column=1, sticky="nsew", padx=(6, 4))

        # Baris Grafik 2: Tren Bulanan & Skala Usaha
        charts_row2 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        charts_row2.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        charts_row2.grid_columnconfigure((0, 1), weight=1, uniform="ch2")

        self.chart_trend = ChartCard(
            charts_row2, self.theme,
            "Tren Pendataan UMKM Bulanan",
            "Pertambahan data survei sepanjang tahun berjalan",
            figsize=(5.6, 2.7),
        )
        self.chart_trend.grid(row=0, column=0, sticky="nsew", padx=(4, 6))

        self.chart_skala = ChartCard(
            charts_row2, self.theme,
            "Klasifikasi Skala Usaha",
            "Perbandingan usaha Mikro, Kecil, dan Menengah",
            figsize=(5.6, 2.7),
        )
        self.chart_skala.grid(row=0, column=1, sticky="nsew", padx=(6, 4))

        # Mini Peta + Daftar UMKM Terbaru
        bottom_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        bottom_row.grid(row=4, column=0, sticky="ew", pady=(0, 16))
        bottom_row.grid_columnconfigure(0, weight=5)
        bottom_row.grid_columnconfigure(1, weight=6)

        self.map_card = CardFrame(bottom_row, self.theme)
        self.map_card.grid(row=0, column=0, sticky="nsew", padx=(4, 6))
        m_head = ctk.CTkFrame(self.map_card, fg_color="transparent")
        m_head.pack(fill="x", padx=16, pady=(12, 6))
        self._map_hdr = SectionHeader(m_head, self.theme, "Pratinjau Peta Sebaran", "Klik titik untuk melihat detail usaha")
        self._map_hdr.pack(side="left")
        ctk.CTkButton(
            m_head, text="Buka Peta Penuh →", width=130, height=30, corner_radius=8,
            fg_color=c["accent"], hover_color=c["accent_hover"], font=(config.FONT_FAMILY, 10, "bold"),
            command=lambda: self.app.navigate("map"),
        ).pack(side="right")

        tile = self.app.settings_repo.get("map_tile", "OpenStreetMap")
        self.mini_map = SmartMapPanel(
            self.map_card, self.theme, height=295, tile_name=tile,
            on_marker_click=self._open_detail_modal,
        )
        self.mini_map.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.recent_card = CardFrame(bottom_row, self.theme)
        self.recent_card.grid(row=0, column=1, sticky="nsew", padx=(6, 4))
        r_head = ctk.CTkFrame(self.recent_card, fg_color="transparent")
        r_head.pack(fill="x", padx=16, pady=(12, 6))
        self._rec_hdr = SectionHeader(r_head, self.theme, "UMKM Terbaru Terdata", "Klik 2x baris untuk membuka detail lengkap")
        self._rec_hdr.pack(side="left")
        ctk.CTkButton(
            r_head, text="Kelola Data →", width=116, height=30, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"], font=(config.FONT_FAMILY, 10, "bold"),
            command=lambda: self.app.navigate("umkm"),
        ).pack(side="right")

        self.recent_table = StyledTreeview(
            self.recent_card,
            self.theme,
            columns=[
                ("kode", "Kode", 68, "center"),
                ("nama", "Nama Usaha", 180, "w"),
                ("kategori", "Kategori", 130, "w"),
                ("kecamatan", "Kecamatan", 120, "w"),
                ("status", "Status", 95, "center"),
            ],
            show_horizontal=False,
            height=8,
            on_double_click=self._open_selected_recent,
        )
        self.recent_table.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    @property
    def page_title(self) -> str:
        return "Dashboard Analitik"

    @property
    def page_subtitle(self) -> str:
        return "Ringkasan statistik & pemetaan UMKM Kota Pematangsiantar"

    def _sync_filter_options(self) -> None:
        kec_names = ["Semua Kecamatan"] + [w.nama for w in self.app.wilayah_repo.get_all()]
        cur_kec = self.opt_kec.get()
        self.opt_kec.configure(values=kec_names)
        if cur_kec not in kec_names:
            self.opt_kec.set("Semua Kecamatan")

        kat_names = ["Semua Kategori"] + [k.nama for k in self.app.kategori_repo.get_all()]
        cur_kat = self.opt_kat.get()
        self.opt_kat.configure(values=kat_names)
        if cur_kat not in kat_names:
            self.opt_kat.set("Semua Kategori")

    def refresh(self) -> None:
        self._sync_filter_options()
        kec_sel = self.opt_kec.get()
        kat_sel = self.opt_kat.get()

        kec_id: Optional[int] = None
        if kec_sel != "Semua Kecamatan":
            w = self.app.wilayah_repo.get_by_name(kec_sel)
            kec_id = w.id if w else None

        kat_id: Optional[int] = None
        if kat_sel != "Semua Kategori":
            k = self.app.kategori_repo.get_by_name(kat_sel)
            kat_id = k.id if k else None

        items = self.app.umkm_repo.search(kategori_id=kat_id, kecamatan_id=kec_id, order_by="u.tanggal_input DESC")
        self._last_filtered = items
        stats = StatsService.compute(items)

        pct_aktif = (stats.total_aktif / stats.total_umkm * 100) if stats.total_umkm else 0.0
        self.card_total.update_data(str(stats.total_umkm), f"{stats.total_verifikasi} perlu verifikasi")
        self.card_aktif.update_data(str(stats.total_aktif), f"{pct_aktif:.0f}% dari total terdata")
        self.card_kec.update_data(str(stats.total_kecamatan), "Dari 8 kecamatan Siantar")
        self.card_kar.update_data(f"{stats.total_karyawan:,}".replace(",", "."), "Tenaga kerja lokal")
        self.card_omzet.update_data(format_rupiah(stats.total_omzet, compact=True), f"Rata2 {format_rupiah(stats.rata_omzet, compact=True)}")

        self.chart_kec.plot_bar_kecamatan(stats.per_kecamatan)
        self.chart_kat.plot_donut_kategori(stats.per_kategori)
        self.chart_trend.plot_trend_bulanan(stats.tren_bulanan)
        self.chart_skala.plot_skala_horizontal(stats.per_skala)

        # Mini map
        self.mini_map.display_umkm(items, show_labels=False)

        # Tabel terbaru
        self._recent_items.clear()
        rows = []
        for u in items[:10]:
            iid = str(u.id)
            self._recent_items[iid] = u
            tag = "aktif" if u.status == "Aktif" else ("verifikasi" if u.status == "Perlu Verifikasi" else "nonaktif")
            rows.append((iid, (u.kode, u.nama_usaha, u.kategori_nama, u.kecamatan_nama, u.status), (tag,)))
        self.recent_table.set_rows(rows)

    def _open_selected_recent(self) -> None:
        iid = self.recent_table.get_selected_iid()
        if iid and iid in self._recent_items:
            self._open_detail_modal(self._recent_items[iid])

    def _open_detail_modal(self, umkm: UMKM) -> None:
        UMKMDetailModal(self, self.app, umkm)

    def apply_theme(self) -> None:
        c = self.theme.colors
        self.filter_bar.apply_theme()
        self._welcome_lbl.configure(text_color=c["text"])
        self.opt_kec.configure(fg_color=c["surface_alt"], text_color=c["text"])
        self.opt_kat.configure(fg_color=c["surface_alt"], text_color=c["text"])
        for card in (self.card_total, self.card_aktif, self.card_kec, self.card_kar, self.card_omzet):
            card.apply_theme()
        self.map_card.apply_theme()
        self.recent_card.apply_theme()
        self._map_hdr.apply_theme()
        self._rec_hdr.apply_theme()
        self.recent_table.apply_theme()
        self.mini_map.apply_theme()
        # Gambar ulang grafik agar sinkron warna tema
        if self._last_filtered or self.app.umkm_repo.count_all() > 0:
            stats = StatsService.compute(self._last_filtered)
            self.chart_kec.plot_bar_kecamatan(stats.per_kecamatan)
            self.chart_kat.plot_donut_kategori(stats.per_kategori)
            self.chart_trend.plot_trend_bulanan(stats.tren_bulanan)
            self.chart_skala.plot_skala_horizontal(stats.per_skala)
