"""Halaman dashboard: ringkasan KPI, grafik, peta, dan aktivitas terbaru."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog
from typing import Any, Optional

import customtkinter as ctk

from ..theme import C, font
from ..utils import (export_laporan_excel, format_angka, format_persen,
                     format_rupiah_ringkas, greeting, tanggal_panjang,
                     time_ago, timestamp_nama, truncate)
from .components import (BarChartCanvas, DonutChartCanvas, LineChartCanvas,
                         MapCanvas, SparklineCanvas, make_avatar, make_card,
                         make_pill)

LOG_PALETTE = [C["primary"], C["blue"], C["orange"], C["purple"], C["green"]]


class DashboardPage(ctk.CTkScrollableFrame):
    """Ringkasan menyeluruh sebaran UMKM Kota Pematangsiantar."""

    def __init__(self, master: Any, app: Any, kecamatan_id: Optional[int] = None) -> None:
        super().__init__(
            master, fg_color=C["page_bg"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        self.app = app
        self.ctx = app.ctx
        self.kecamatan_id = int(kecamatan_id) if kecamatan_id else None
        self.kecamatan_list = self.ctx.wilayah_repo.list_kecamatan()
        self._kec_map = {k.nama: k.id for k in self.kecamatan_list}
        self.data = self.ctx.dashboard.ringkasan(self.kecamatan_id)
        self._build()

    # ------------------------------------------------------------------ layout
    def _build(self) -> None:
        self._build_banner()
        self._build_kpi()
        self._build_charts()
        self._build_map_row()
        self._build_trend_row()

    def _build_banner(self) -> None:
        banner = ctk.CTkFrame(self, fg_color=C["primary"], corner_radius=18, height=110)
        banner.pack(fill="x")
        banner.pack_propagate(False)
        inner = ctk.CTkFrame(banner, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=22, pady=16)

        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)
        nama_depan = (self.app.user.nama.split() or ["Pengguna"])[0]
        ctk.CTkLabel(left, text=f"{greeting()}, {nama_depan}!", font=font(20, "bold"),
                     text_color="#FFFFFF", anchor="w").pack(anchor="w")
        if self.data["kecamatan_terpilih"]:
            sub = (f"Ringkasan UMKM Kecamatan {self.data['kecamatan_terpilih']} · "
                   f"{tanggal_panjang()}")
        else:
            sub = (f"Berikut ringkasan sebaran UMKM Kota Pematangsiantar · "
                   f"{tanggal_panjang()}")
        ctk.CTkLabel(left, text=sub, font=font(11), text_color="#D9F6F5",
                     anchor="w").pack(anchor="w", pady=(4, 0))

        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right")

        self.filter_var = ctk.StringVar(
            value=self.data["kecamatan_terpilih"] or "Semua Kecamatan")
        ctk.CTkOptionMenu(
            right, variable=self.filter_var, values=["Semua Kecamatan"] + [k.nama for k in self.kecamatan_list],
            width=186, height=38, corner_radius=10, fg_color="#1B918F",
            button_color="#17827F", button_hover_color="#116967", text_color="#FFFFFF",
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(11, "bold"), dropdown_font=font(11),
            dynamic_resizing=False, command=self._on_filter,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            right, text="Unduh Laporan", width=140, height=38, corner_radius=10,
            fg_color=C["yellow"], hover_color=C["yellow_dark"], text_color=C["navy"],
            font=font(11, "bold"), command=self._download,
        ).pack(side="left")

    def _kpi(self, parent: Any, column: int, glyph: str, badge_bg: str, badge_fg: str,
             title: str, value: str, sub: str, sub_color: Optional[str] = None,
             spark: Optional[list[int]] = None, progress: Optional[float] = None) -> None:
        card = make_card(parent)
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 7, 0))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=14)
        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(fill="x")
        make_avatar(top, glyph, badge_bg, size=38, font_size=14, text_color=badge_fg).pack(side="left")
        ctk.CTkLabel(top, text=title, font=font(10, "bold"), text_color=C["muted"],
                     anchor="w").pack(side="left", padx=(10, 0))
        ctk.CTkLabel(inner, text=value, font=font(23, "bold"), text_color=C["navy"],
                     anchor="w").pack(anchor="w", pady=(10, 0))
        bottom = ctk.CTkFrame(inner, fg_color="transparent")
        bottom.pack(fill="x", pady=(2, 0))
        ctk.CTkLabel(bottom, text=sub, font=font(9), text_color=sub_color or C["muted"],
                     anchor="w").pack(side="left")
        if spark is not None:
            line = SparklineCanvas(bottom, width=68, height=28)
            line.pack(side="right")
            line.set_data(spark)
        elif progress is not None:
            bar = ctk.CTkProgressBar(bottom, width=68, height=7, corner_radius=4,
                                     fg_color="#E7F5EF", progress_color=C["green"])
            bar.pack(side="right")
            bar.set(max(0.0, min(1.0, progress)))

    def _build_kpi(self) -> None:
        d = self.data
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 0))
        for col in range(4):
            row.grid_columnconfigure(col, weight=1, uniform="kpi")

        total = d["total"]
        aktif = d["aktif"]
        rasio = (aktif / total * 100) if total else 0.0
        delta = d["delta"]
        delta_text = f"{format_persen(delta)} vs {d['tahun'] - 1}"

        self._kpi(row, 0, "▦", C["primary_soft"], C["primary_dark"], "Total UMKM",
                  format_angka(total), f"{format_angka(aktif)} aktif · {format_angka(d['nonaktif'])} nonaktif",
                  spark=d["sparkline"])
        self._kpi(row, 1, "✓", C["green_soft"], C["green_text"], "UMKM Aktif",
                  format_angka(aktif), f"{rasio:.1f}% dari total usaha".replace(".", ","),
                  progress=aktif / total if total else 0.0)
        self._kpi(row, 2, "+", C["yellow_soft"], C["yellow_text"], f"UMKM Baru {d['tahun']}",
                  format_angka(d["baru"]), delta_text,
                  sub_color=C["green_text"] if delta >= 0 else C["red_text"])
        self._kpi(row, 3, "Rp", C["pink_soft"], C["pink_text"], "Omzet / Bulan",
                  format_rupiah_ringkas(d["omzet"]),
                  f"{format_angka(d['karyawan'])} karyawan terdata")

    @staticmethod
    def _card_head(card: Any, title: str, subtitle: str) -> ctk.CTkFrame:
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 4))
        box = ctk.CTkFrame(head, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text=title, font=font(14, "bold"), text_color=C["navy"],
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text=subtitle, font=font(10), text_color=C["muted"],
                     anchor="w").pack(anchor="w")
        return head

    def _build_charts(self) -> None:
        d = self.data
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 0))
        row.grid_columnconfigure(0, weight=5, uniform="chart")
        row.grid_columnconfigure(1, weight=4, uniform="chart")

        # Grafik batang per kecamatan
        bar_card = make_card(row)
        bar_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        head = self._card_head(bar_card, "Sebaran UMKM per Kecamatan",
                               "Jumlah usaha yang terdata pada setiap kecamatan")
        make_pill(head, f"{d['kecamatan_terdata']} kecamatan", C["primary_soft"],
                  C["primary_dark"], font_size=9).pack(side="right")
        bar = BarChartCanvas(bar_card, height=258)
        bar.pack(fill="x", padx=10, pady=(2, 10))
        bar.set_data([
            {"label": k["nama"].replace("Siantar ", "S. "), "full": k["nama"],
             "value": k["jumlah"]}
            for k in d["per_kecamatan"]
        ])

        # Donat kategori
        donut_card = make_card(row)
        donut_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        head = self._card_head(donut_card, "Komposisi Kategori Usaha",
                               "Distribusi UMKM berdasarkan sektor usaha")
        make_pill(head, f"{d['kategori_terdata']} kategori", C["yellow_soft"],
                  C["yellow_text"], font_size=9).pack(side="right")
        donut = DonutChartCanvas(donut_card, height=258)
        donut.pack(fill="x", padx=10, pady=(2, 10))
        donut.set_data([
            {"label": k["nama"], "value": k["jumlah"], "color": k["warna"]}
            for k in d["per_kategori"]
        ])

    def _build_map_row(self) -> None:
        filters = {"kecamatan_id": self.kecamatan_id} if self.kecamatan_id else None
        points = self.ctx.umkm.list(filters, limit=200)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 0))
        row.grid_columnconfigure(0, weight=3, uniform="map")
        row.grid_columnconfigure(1, weight=2, uniform="map")

        # Peta ringkas
        map_card = make_card(row)
        map_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        head = self._card_head(map_card, "Peta Sebaran UMKM",
                               "Klik titik pada peta untuk membuka lokasi di halaman peta")
        ctk.CTkButton(
            head, text="Lihat Peta Lengkap", width=140, height=32, corner_radius=9,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(10, "bold"),
            command=lambda: self.app.navigate("peta", kecamatan_id=self.kecamatan_id),
        ).pack(side="right")
        canvas = MapCanvas(map_card, points=points, height=318, on_select=self._on_map_select)
        canvas.pack(fill="both", expand=True, padx=14, pady=(2, 14))

        # UMKM terbaru
        list_card = make_card(row)
        list_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self._card_head(list_card, "UMKM Terbaru", "Data usaha yang terakhir didata")
        body = ctk.CTkFrame(list_card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=(2, 10))
        if not self.data["terbaru"]:
            ctk.CTkLabel(body, text="Belum ada data UMKM.", font=font(11),
                         text_color=C["muted"]).pack(pady=24)
        for u in self.data["terbaru"]:
            item = ctk.CTkFrame(body, fg_color=C["card_alt"], corner_radius=10)
            item.pack(fill="x", pady=4)
            make_avatar(item, u.inisial, u.kategori_warna or C["primary"], size=34,
                        font_size=11).pack(side="left", padx=(10, 10), pady=7)
            text_box = ctk.CTkFrame(item, fg_color="transparent")
            text_box.pack(side="left", fill="x", expand=True, pady=6)
            ctk.CTkLabel(text_box, text=truncate(u.nama_usaha, 26), font=font(11, "bold"),
                         text_color=C["navy"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(text_box, text=truncate(f"{u.kategori_nama} · {u.kecamatan_nama}", 32),
                         font=font(9), text_color=C["muted"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(item, text=time_ago(u.created_at), font=font(9),
                         text_color=C["muted"]).pack(side="right", padx=(4, 10))
        ctk.CTkButton(
            body, text="Lihat Semua Data UMKM", height=32, corner_radius=9,
            fg_color="transparent", hover_color=C["primary_soft"],
            text_color=C["primary_dark"], font=font(10, "bold"),
            command=lambda: self.app.navigate("umkm"),
        ).pack(fill="x", pady=(4, 0))

    def _build_trend_row(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 6))
        row.grid_columnconfigure(0, weight=3, uniform="trend")
        row.grid_columnconfigure(1, weight=2, uniform="trend")

        # Tren 5 tahun
        trend_card = make_card(row)
        trend_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        head = self._card_head(trend_card, "Tren Pendataan UMKM",
                               "Jumlah UMKM yang didata dalam 5 tahun terakhir")
        tren = self.data["tren"]
        if tren:
            make_pill(head, f"{tren[0][0]}–{tren[-1][0]}", C["yellow_soft"],
                      C["yellow_text"], font_size=9).pack(side="right")
        line = LineChartCanvas(trend_card, height=248)
        line.pack(fill="both", expand=True, padx=12, pady=(2, 12))
        line.set_data([
            {"label": str(tahun), "full": f"Tahun {tahun}", "value": jumlah}
            for tahun, jumlah in tren
        ])

        # Aktivitas terbaru
        log_card = make_card(row)
        log_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self._card_head(log_card, "Aktivitas Terbaru", "Catatan aktivitas pengguna aplikasi")
        body = ctk.CTkFrame(log_card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=(2, 12))
        if not self.data["logs"]:
            ctk.CTkLabel(body, text="Belum ada aktivitas.", font=font(11),
                         text_color=C["muted"]).pack(pady=24)
        for index, log in enumerate(self.data["logs"]):
            item = ctk.CTkFrame(body, fg_color=C["card_alt"], corner_radius=10)
            item.pack(fill="x", pady=4)
            make_avatar(item, (log.username or "S")[:1].upper(),
                        LOG_PALETTE[index % len(LOG_PALETTE)], size=34, font_size=11).pack(
                side="left", padx=(10, 10), pady=7)
            text_box = ctk.CTkFrame(item, fg_color="transparent")
            text_box.pack(side="left", fill="x", expand=True, pady=6)
            ctk.CTkLabel(text_box, text=truncate(f"{log.username} · {log.aksi}", 30),
                         font=font(11, "bold"), text_color=C["navy"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(text_box, text=truncate(log.keterangan or "-", 34),
                         font=font(9), text_color=C["muted"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(item, text=time_ago(log.waktu), font=font(9),
                         text_color=C["muted"]).pack(side="right", padx=(4, 10))

    # ----------------------------------------------------------------- events
    def _on_filter(self, value: str) -> None:
        self.app.navigate("dashboard", kecamatan_id=self._kec_map.get(value))

    def _on_map_select(self, point: Any) -> None:
        if point is None or getattr(point, "id", None) is None:
            return
        self.app.navigate("peta", selected_id=point.id, kecamatan_id=self.kecamatan_id)

    def _download(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Laporan Excel", defaultextension=".xlsx",
            initialfile=f"Laporan_UMKM_Pematangsiantar_{timestamp_nama()}.xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if not path:
            return
        try:
            rekap = self.ctx.laporan.rekap(self.kecamatan_id)
            export_laporan_excel(path, rekap, self.ctx.settings.profil())
            self.app.toast(f"Laporan berhasil disimpan: {Path(path).name}")
        except Exception as exc:
            self.app.toast(f"Gagal mengekspor laporan: {exc}", "error")
