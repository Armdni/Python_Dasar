"""Halaman Laporan: rekapitulasi per kecamatan, kategori, skala, dan ekspor."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog
from typing import Any, Optional

import customtkinter as ctk

from .. import config
from ..theme import C, SKALA_COLORS, font
from ..utils import (export_laporan_excel, export_umkm_csv, format_angka,
                     format_rupiah_ringkas, tanggal_panjang, timestamp_nama)
from .components import (DonutChartCanvas, MiniBar, make_avatar, make_card,
                         make_pill)

SKALA_DONUT_COLORS = {"Mikro": "#20A2A0", "Kecil": "#F2C94C", "Menengah": "#8B7CF6"}


class LaporanPage(ctk.CTkScrollableFrame):
    """Laporan rekapitulasi UMKM yang siap dicetak dan diekspor."""

    def __init__(self, master: Any, app: Any, kecamatan_id: Optional[int] = None,
                 kategori_id: Optional[int] = None) -> None:
        super().__init__(
            master, fg_color=C["page_bg"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        self.app = app
        self.ctx = app.ctx
        self.kecamatan_id = int(kecamatan_id) if kecamatan_id else None
        self.kategori_id = int(kategori_id) if kategori_id else None

        self.kecamatan_list = self.ctx.wilayah_repo.list_kecamatan()
        self.kategori_list = self.ctx.kategori_repo.list_all()
        self._kec_map = {k.nama: k.id for k in self.kecamatan_list}
        self._kat_map = {k.nama: k.id for k in self.kategori_list}
        self.profile = self.ctx.settings.profil()
        self.data = self.ctx.laporan.rekap(self.kecamatan_id, self.kategori_id)
        self._build()

    # ------------------------------------------------------------------ layout
    def _build(self) -> None:
        self._build_hero()
        self._build_summary()
        self._build_rekap_kecamatan()
        self._build_bottom_cards()

    def _build_hero(self) -> None:
        hero = make_card(self)
        hero.pack(fill="x")
        inner = ctk.CTkFrame(hero, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(left, text="Laporan Rekapitulasi UMKM", font=font(17, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(left, text=self.profile.get("nama_instansi", config.APP_CITY),
                     font=font(10), text_color=C["muted"], anchor="w").pack(anchor="w", pady=(2, 0))
        bagian = []
        if self.kecamatan_id:
            nama = next((k.nama for k in self.kecamatan_list if k.id == self.kecamatan_id), "")
            if nama:
                bagian.append(f"Kecamatan {nama}")
        if self.kategori_id:
            nama = next((k.nama for k in self.kategori_list if k.id == self.kategori_id), "")
            if nama:
                bagian.append(f"Kategori {nama}")
        periode = f"Periode data: {tanggal_panjang()}"
        if bagian:
            periode += " · " + " · ".join(bagian)
        ctk.CTkLabel(left, text=periode, font=font(10), text_color=C["muted"],
                     anchor="w").pack(anchor="w")

        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right")

        kec_name = next((k.nama for k in self.kecamatan_list if k.id == self.kecamatan_id),
                        "Semua Kecamatan")
        self.var_kec = ctk.StringVar(value=kec_name)
        ctk.CTkOptionMenu(
            right, variable=self.var_kec, values=["Semua Kecamatan"] + [k.nama for k in self.kecamatan_list],
            width=164, height=36, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(10), dropdown_font=font(10),
            dynamic_resizing=False, command=lambda _v: self._on_filter(),
        ).pack(side="left", padx=(0, 8))

        kat_name = next((k.nama for k in self.kategori_list if k.id == self.kategori_id),
                        "Semua Kategori")
        self.var_kat = ctk.StringVar(value=kat_name)
        ctk.CTkOptionMenu(
            right, variable=self.var_kat, values=["Semua Kategori"] + [k.nama for k in self.kategori_list],
            width=146, height=36, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(10), dropdown_font=font(10),
            dynamic_resizing=False, command=lambda _v: self._on_filter(),
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            right, text="Ekspor CSV", width=92, height=36, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(10, "bold"), command=self._export_csv,
        ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            right, text="Ekspor Excel", width=108, height=36, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(10, "bold"), command=self._export_excel,
        ).pack(side="left")

    def _stat_tile(self, parent: Any, column: int, glyph: str, bg: str, fg: str,
                   label: str, value: str, note: str) -> None:
        card = make_card(parent)
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 7, 0))
        box = ctk.CTkFrame(card, fg_color="transparent")
        box.pack(fill="both", expand=True, padx=16, pady=13)
        top = ctk.CTkFrame(box, fg_color="transparent")
        top.pack(fill="x")
        make_avatar(top, glyph, bg, size=34, font_size=13, text_color=fg).pack(side="left")
        ctk.CTkLabel(top, text=label, font=font(10, "bold"), text_color=C["muted"],
                     anchor="w").pack(side="left", padx=(10, 0))
        ctk.CTkLabel(box, text=value, font=font(21, "bold"), text_color=C["navy"],
                     anchor="w").pack(anchor="w", pady=(8, 0))
        ctk.CTkLabel(box, text=note, font=font(9), text_color=C["muted"],
                     anchor="w").pack(anchor="w")

    def _build_summary(self) -> None:
        d = self.data
        strip = ctk.CTkFrame(self, fg_color="transparent")
        strip.pack(fill="x", pady=(14, 0))
        for col in range(4):
            strip.grid_columnconfigure(col, weight=1, uniform="stat")
        persen = (d["aktif"] / d["total"] * 100) if d["total"] else 0.0
        self._stat_tile(strip, 0, "▦", C["primary_soft"], C["primary_dark"], "Total UMKM",
                        format_angka(d["total"]),
                        f"{format_angka(d['aktif'])} aktif · {format_angka(d['total'] - d['aktif'])} nonaktif")
        self._stat_tile(strip, 1, "✓", C["green_soft"], C["green_text"], "UMKM Aktif",
                        format_angka(d["aktif"]),
                        f"{persen:.1f}% dari total usaha".replace(".", ","))
        self._stat_tile(strip, 2, "Rp", C["yellow_soft"], C["yellow_text"], "Omzet / Bulan",
                        format_rupiah_ringkas(d["omzet"]), "Akumulasi omzet bulanan")
        self._stat_tile(strip, 3, "◉", C["blue_soft"], C["blue_text"], "Total Karyawan",
                        format_angka(d["karyawan"]), "Tenaga kerja terdata")

    @staticmethod
    def _rekap_columns(frame: Any) -> None:
        frame.grid_columnconfigure(0, weight=3, minsize=150)
        frame.grid_columnconfigure(1, weight=2, minsize=150)
        frame.grid_columnconfigure(2, weight=0, minsize=64)
        frame.grid_columnconfigure(3, weight=0, minsize=64)
        frame.grid_columnconfigure(4, weight=0, minsize=64)
        frame.grid_columnconfigure(5, weight=0, minsize=84)
        frame.grid_columnconfigure(6, weight=2, minsize=116)
        frame.grid_columnconfigure(7, weight=0, minsize=84)

    def _build_rekap_kecamatan(self) -> None:
        rows = self.data["rekap_kecamatan"]
        card = make_card(self)
        card.pack(fill="x", pady=(14, 0))

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 8))
        box = ctk.CTkFrame(head, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text="Rekap UMKM per Kecamatan", font=font(14, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text="Jumlah usaha, skala usaha, omzet, dan tenaga kerja per wilayah",
                     font=font(10), text_color=C["muted"], anchor="w").pack(anchor="w")
        make_pill(head, f"{len(rows)} Kecamatan", C["primary_soft"], C["primary_dark"],
                  font_size=9).pack(side="right")

        table = ctk.CTkFrame(card, fg_color="transparent")
        table.pack(fill="x", padx=12, pady=(0, 12))

        head_row = ctk.CTkFrame(table, fg_color="transparent")
        head_row.pack(fill="x", padx=4)
        self._rekap_columns(head_row)
        columns = [("Kecamatan", "w"), ("Total UMKM", "w"), ("Aktif", "center"),
                   ("Mikro", "center"), ("Kecil", "center"), ("Menengah", "center"),
                   ("Omzet / Bulan", "e"), ("Karyawan", "e")]
        for col, (label, anchor) in enumerate(columns):
            sticky = anchor if anchor in ("w", "e") else ""
            ctk.CTkLabel(head_row, text=label, font=font(9, "bold"), text_color=C["muted"],
                         anchor=anchor).grid(row=0, column=col, sticky=sticky, padx=10, pady=6)

        max_total = max((item["total"] for item in rows), default=0) or 1
        for item in rows:
            row = ctk.CTkFrame(table, fg_color=C["card_alt"], corner_radius=10)
            row.pack(fill="x", padx=4, pady=2)
            self._rekap_columns(row)
            ctk.CTkLabel(row, text=item["nama"], font=font(11, "bold"), text_color=C["navy"],
                         anchor="w").grid(row=0, column=0, sticky="w", padx=10, pady=8)

            total_box = ctk.CTkFrame(row, fg_color="transparent")
            total_box.grid(row=0, column=1, sticky="ew", padx=10, pady=8)
            bar = MiniBar(total_box, width=110, height=16, color=C["primary"],
                          bg=C["card_alt"])
            bar.pack(side="left", fill="x", expand=True, padx=(0, 8))
            bar.set_value(item["total"], max_total)
            ctk.CTkLabel(total_box, text=format_angka(item["total"]), font=font(11, "bold"),
                         text_color=C["navy"], width=30, anchor="e").pack(side="right")

            for col, key in ((2, "aktif"), (3, "mikro"), (4, "kecil"), (5, "menengah")):
                ctk.CTkLabel(row, text=format_angka(item[key]), font=font(11),
                             text_color=C["text"], anchor="center").grid(
                    row=0, column=col, sticky="ew", padx=10, pady=8)
            ctk.CTkLabel(row, text=format_rupiah_ringkas(item["omzet"]), font=font(11, "bold"),
                         text_color=C["navy"], anchor="e").grid(
                row=0, column=6, sticky="e", padx=10, pady=8)
            ctk.CTkLabel(row, text=format_angka(item["karyawan"]), font=font(11),
                         text_color=C["text"], anchor="e").grid(
                row=0, column=7, sticky="e", padx=10, pady=8)

        total_row = ctk.CTkFrame(table, fg_color=C["primary_tint"], corner_radius=10)
        total_row.pack(fill="x", padx=4, pady=(6, 0))
        self._rekap_columns(total_row)
        ctk.CTkLabel(total_row, text="TOTAL", font=font(11, "bold"), text_color=C["primary_dark"],
                     anchor="w").grid(row=0, column=0, sticky="w", padx=10, pady=9)
        ctk.CTkLabel(total_row, text=f"{format_angka(sum(i['total'] for i in rows))} UMKM",
                     font=font(11, "bold"), text_color=C["navy"], anchor="w").grid(
            row=0, column=1, sticky="w", padx=10, pady=9)
        for col, key in ((2, "aktif"), (3, "mikro"), (4, "kecil"), (5, "menengah"),
                         (7, "karyawan")):
            ctk.CTkLabel(total_row, text=format_angka(sum(i[key] for i in rows)),
                         font=font(11, "bold"), text_color=C["navy"], anchor="center").grid(
                row=0, column=col, sticky="ew", padx=10, pady=9)
        ctk.CTkLabel(total_row, text=format_rupiah_ringkas(sum(i["omzet"] for i in rows)),
                     font=font(11, "bold"), text_color=C["navy"], anchor="e").grid(
            row=0, column=6, sticky="e", padx=10, pady=9)

    def _build_bottom_cards(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 6))
        row.grid_columnconfigure(0, weight=3, uniform="bottom")
        row.grid_columnconfigure(1, weight=2, uniform="bottom")
        self._build_kategori_card(row)
        self._build_skala_card(row)

    def _build_kategori_card(self, row: Any) -> None:
        items = self.data["rekap_kategori"]
        card = make_card(row)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 8))
        box = ctk.CTkFrame(head, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text="Rekap per Kategori Usaha", font=font(14, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text="Jumlah UMKM dan omzet bulanan setiap sektor usaha",
                     font=font(10), text_color=C["muted"], anchor="w").pack(anchor="w")
        make_pill(head, f"{len(items)} Kategori", C["yellow_soft"], C["yellow_text"],
                  font_size=9).pack(side="right")

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        max_total = max((item["total"] for item in items), default=0) or 1
        for item in items:
            row_frame = ctk.CTkFrame(body, fg_color=C["card_alt"], corner_radius=9)
            row_frame.pack(fill="x", pady=2)
            dot = ctk.CTkFrame(row_frame, width=10, height=10, corner_radius=5,
                               fg_color=item["warna"] or C["primary"])
            dot.pack(side="left", padx=(10, 6), pady=10)
            dot.pack_propagate(False)
            ctk.CTkLabel(row_frame, text=item["nama"], font=font(10, "bold"),
                         text_color=C["text"], width=88, anchor="w").pack(side="left", pady=7)
            ctk.CTkLabel(row_frame, text=format_rupiah_ringkas(item["omzet"]), font=font(10, "bold"),
                         text_color=C["navy"], width=76, anchor="e").pack(side="right", padx=(4, 10))
            ctk.CTkLabel(row_frame, text=f"{format_angka(item['total'])}", font=font(10, "bold"),
                         text_color=C["navy"], width=28, anchor="e").pack(side="right", padx=(4, 8))
            bar = MiniBar(row_frame, width=60, height=16, color=item["warna"] or C["primary"],
                          bg=C["card_alt"])
            bar.pack(side="left", fill="x", expand=True, padx=(6, 4))
            bar.set_value(item["total"], max_total)

    def _build_skala_card(self, row: Any) -> None:
        items = self.data["rekap_skala"]
        total = sum(jumlah for _nama, jumlah in items) or 1
        card = make_card(row)
        card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 8))
        box = ctk.CTkFrame(head, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text="Komposisi Skala Usaha", font=font(14, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text="Perbandingan jumlah UMKM mikro, kecil, dan menengah",
                     font=font(10), text_color=C["muted"], anchor="w").pack(anchor="w")

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        tiles = ctk.CTkFrame(body, fg_color="transparent")
        tiles.pack(fill="x")
        for col in range(3):
            tiles.grid_columnconfigure(col, weight=1, uniform="skala")
        for col, (nama, jumlah) in enumerate(items):
            bg, fg = SKALA_COLORS.get(nama, (C["primary_soft"], C["primary_dark"]))
            tile = ctk.CTkFrame(tiles, fg_color=bg, corner_radius=12)
            tile.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 4,
                                                             0 if col == 2 else 4))
            ctk.CTkLabel(tile, text=nama, font=font(10, "bold"), text_color=fg,
                         anchor="w").pack(anchor="w", padx=12, pady=(10, 0))
            ctk.CTkLabel(tile, text=format_angka(jumlah), font=font(20, "bold"),
                         text_color=C["navy"], anchor="w").pack(anchor="w", padx=12, pady=(2, 0))
            ctk.CTkLabel(tile, text=f"{jumlah / total * 100:.1f}% dari total".replace(".", ","),
                         font=font(9), text_color=fg, anchor="w").pack(anchor="w", padx=12, pady=(0, 10))

        donut = DonutChartCanvas(body, height=200)
        donut.pack(fill="x", expand=True, pady=(10, 0))
        donut.set_data([
            {"label": nama, "value": jumlah,
             "color": SKALA_DONUT_COLORS.get(nama, C["primary"])}
            for nama, jumlah in items
        ])

    # ----------------------------------------------------------------- events
    def _on_filter(self) -> None:
        kid = self._kec_map.get(self.var_kec.get())
        katid = self._kat_map.get(self.var_kat.get())
        self.app.navigate("laporan", kecamatan_id=kid, kategori_id=katid)

    def _export_excel(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Laporan Excel", defaultextension=".xlsx",
            initialfile=f"Laporan_UMKM_{timestamp_nama()}.xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if not path:
            return
        try:
            rekap = self.ctx.laporan.rekap(self.kecamatan_id, self.kategori_id)
            export_laporan_excel(path, rekap, self.ctx.settings.profil())
            self.app.toast(f"Laporan Excel berhasil disimpan: {Path(path).name}")
        except Exception as exc:
            self.app.toast(f"Gagal mengekspor Excel: {exc}", "error")

    def _export_csv(self) -> None:
        rows = self.data["detail"]
        if not rows:
            self.app.toast("Tidak ada data untuk diekspor.", "error")
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Data UMKM (CSV)", defaultextension=".csv",
            initialfile=f"Data_UMKM_{timestamp_nama()}.csv",
            filetypes=[("CSV (dipisah koma)", "*.csv")],
        )
        if not path:
            return
        try:
            export_umkm_csv(rows, path)
            self.app.toast(f"{len(rows)} data UMKM diekspor ke {Path(path).name}")
        except Exception as exc:
            self.app.toast(f"Gagal mengekspor CSV: {exc}", "error")
