"""Halaman Pusat Laporan, Ekspor (CSV/Excel/PDF/HTML Map) & Impor CSV Massal."""

from __future__ import annotations

import webbrowser
from datetime import datetime
from tkinter import filedialog, messagebox
from typing import TYPE_CHECKING, List

import customtkinter as ctk

import config
from models.umkm import UMKM
from services.export_service import (
    BaseExporter,
    CSVExporter,
    ExcelExporter,
    LeafletHTMLExporter,
    PDFExporter,
)
from services.import_service import ImportService
from services.stats_service import StatsService
from utils.scrolling import make_scrollable_frame
from utils.validators import format_rupiah
from views.base_view import BaseView
from views.components.widgets import CardFrame, StyledTreeview, show_toast

if TYPE_CHECKING:
    from views.main_window import MainWindow


class ReportView(BaseView):
    """Pusat pembuatan laporan terfilter dan impor data massal."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._filtered: List[UMKM] = []
        self._import_service = ImportService(app.umkm_repo, app.kategori_repo, app.wilayah_repo)

        c = self.theme.colors
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.scroll = make_scrollable_frame(self, fg_color="transparent")
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)
        self.scrollable_frame = self.scroll

        # Filter Cakupan Laporan
        self.filter_card = CardFrame(self.scroll, self.theme)
        self.filter_card.grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 12))
        f_bar = ctk.CTkFrame(self.filter_card, fg_color="transparent")
        f_bar.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(f_bar, text="Filter Cakupan Laporan:", font=(config.FONT_FAMILY, 12, "bold"), text_color=c["text"]).pack(side="left", padx=(0, 10))
        self.opt_kec = ctk.CTkOptionMenu(f_bar, values=["Semua Kecamatan"], width=170, height=34, corner_radius=8, command=lambda _v: self.refresh())
        self.opt_kec.pack(side="left", padx=4)
        self.opt_kat = ctk.CTkOptionMenu(f_bar, values=["Semua Kategori"], width=180, height=34, corner_radius=8, command=lambda _v: self.refresh())
        self.opt_kat.pack(side="left", padx=4)
        self.summary_lbl = ctk.CTkLabel(f_bar, text="", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["primary"])
        self.summary_lbl.pack(side="right")

        # Kartu Ekspor Polymorphic (4 format)
        self.export_card = CardFrame(self.scroll, self.theme)
        self.export_card.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 12))
        ctk.CTkLabel(self.export_card, text="📤 Ekspor Laporan & Peta Web", font=(config.FONT_FAMILY, 14, "bold"), text_color=c["text"]).pack(anchor="w", padx=18, pady=(14, 2))
        ctk.CTkLabel(self.export_card, text="Semua format memakai kelas exporter turunan BaseExporter (Polymorphism).", font=(config.FONT_FAMILY, 10), text_color=c["text_muted"]).pack(anchor="w", padx=18, pady=(0, 12))

        grid_exp = ctk.CTkFrame(self.export_card, fg_color="transparent")
        grid_exp.pack(fill="x", padx=14, pady=(0, 16))
        grid_exp.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="exp")

        exp_specs = [
            ("Excel (.xlsx)", "Workbook 2 sheet:\nData UMKM + Ringkasan KPI", "#10B981", ".xlsx", ExcelExporter()),
            ("PDF (.pdf)", "Laporan resmi landscape\nsiap cetak & presentasi dosen", "#EF4444", ".pdf", PDFExporter()),
            ("CSV (.csv)", "Format tabel universal\nUTF-8 ramah Excel", "#0EA5E9", ".csv", CSVExporter()),
            ("Peta HTML", "Peta web interaktif Leaflet\nbisa dibuka di browser", "#8B5CF6", ".html", LeafletHTMLExporter()),
        ]
        for idx, (title, desc, col, ext, exporter) in enumerate(exp_specs):
            box = ctk.CTkFrame(grid_exp, fg_color=c["surface_alt"], border_color=c["border"], border_width=1, corner_radius=12)
            box.grid(row=0, column=idx, sticky="nsew", padx=5)
            ctk.CTkLabel(box, text=title, font=(config.FONT_FAMILY, 13, "bold"), text_color=c["text"]).pack(anchor="w", padx=14, pady=(14, 2))
            ctk.CTkLabel(box, text=desc, font=(config.FONT_FAMILY, 10), text_color=c["text_muted"], justify="left").pack(anchor="w", padx=14, pady=(0, 12))
            ctk.CTkButton(
                box, text=f"Ekspor {title}", height=34, corner_radius=8,
                fg_color=col, hover_color=col, font=(config.FONT_FAMILY, 11, "bold"),
                command=lambda e=exporter, x=ext: self._run_export(e, x),
            ).pack(fill="x", padx=14, pady=(0, 14))

        # Kartu Impor Massal CSV
        self.import_card = CardFrame(self.scroll, self.theme)
        self.import_card.grid(row=2, column=0, sticky="ew", padx=4, pady=(0, 12))
        imp_row = ctk.CTkFrame(self.import_card, fg_color="transparent")
        imp_row.pack(fill="x", padx=18, pady=14)
        imp_left = ctk.CTkFrame(imp_row, fg_color="transparent")
        imp_left.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(imp_left, text="📥 Impor Data Massal dari CSV", font=(config.FONT_FAMILY, 14, "bold"), text_color=c["text"]).pack(anchor="w")
        ctk.CTkLabel(imp_left, text="Unduh template CSV terlebih dahulu agar nama kolom, kategori, dan kecamatan sesuai.", font=(config.FONT_FAMILY, 10), text_color=c["text_muted"]).pack(anchor="w")

        self.btn_template = ctk.CTkButton(
            imp_row, text="📄 Unduh Template CSV", height=36, corner_radius=8,
            fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"],
            command=self._download_template,
        )
        self.btn_template.pack(side="left", padx=8)
        self.btn_import = ctk.CTkButton(
            imp_row, text="📥 Impor File CSV", height=36, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"], font=(config.FONT_FAMILY, 11, "bold"),
            command=self._run_import,
        )
        self.btn_import.pack(side="left")

        # Tabel Rekap per Kecamatan
        self.recap_card = CardFrame(self.scroll, self.theme)
        self.recap_card.grid(row=3, column=0, sticky="ew", padx=4, pady=(0, 14))
        ctk.CTkLabel(self.recap_card, text="Rekapitulasi UMKM per Kecamatan Kota Pematangsiantar", font=(config.FONT_FAMILY, 13, "bold"), text_color=c["text"]).pack(anchor="w", padx=16, pady=(12, 6))
        self.recap_table = StyledTreeview(
            self.recap_card,
            self.theme,
            columns=[
                ("kecamatan", "Kecamatan", 220, "w"),
                ("total", "Total UMKM", 110, "center"),
                ("aktif", "Aktif", 90, "center"),
                ("karyawan", "Tenaga Kerja", 120, "center"),
                ("omzet", "Total Omzet/Bulan", 180, "e"),
            ],
            show_horizontal=False,
            height=9,
        )
        self.recap_table.pack(fill="x", padx=12, pady=(0, 12))

    @property
    def page_title(self) -> str:
        return "Laporan, Ekspor & Impor"

    @property
    def page_subtitle(self) -> str:
        return "Buat laporan PDF, Excel, CSV, Peta HTML interaktif, atau impor data massal"

    def refresh(self) -> None:
        can_imp = self.app.auth_service.can("report:import")
        self.btn_import.configure(state="normal" if can_imp else "disabled")

        kecs = ["Semua Kecamatan"] + [w.nama for w in self.app.wilayah_repo.get_all()]
        kats = ["Semua Kategori"] + [k.nama for k in self.app.kategori_repo.get_all()]
        if self.opt_kec.get() not in kecs:
            self.opt_kec.set("Semua Kecamatan")
        if self.opt_kat.get() not in kats:
            self.opt_kat.set("Semua Kategori")
        self.opt_kec.configure(values=kecs)
        self.opt_kat.configure(values=kats)

        kec_id = None
        if self.opt_kec.get() != "Semua Kecamatan":
            w = self.app.wilayah_repo.get_by_name(self.opt_kec.get())
            kec_id = w.id if w else None
        kat_id = None
        if self.opt_kat.get() != "Semua Kategori":
            k = self.app.kategori_repo.get_by_name(self.opt_kat.get())
            kat_id = k.id if k else None

        items = self.app.umkm_repo.search(kategori_id=kat_id, kecamatan_id=kec_id, order_by="u.nama_usaha ASC")
        self._filtered = items
        stats = StatsService.compute(items)
        self.summary_lbl.configure(text=f"{stats.total_umkm} UMKM • {stats.total_karyawan} karyawan • {format_rupiah(stats.total_omzet, compact=True)}")

        # Agregasi tabel rekap kecamatan
        grouped: dict[str, dict[str, float]] = {}
        for u in items:
            g = grouped.setdefault(u.kecamatan_nama, {"total": 0, "aktif": 0, "kar": 0, "omzet": 0.0})
            g["total"] += 1
            if u.status == "Aktif":
                g["aktif"] += 1
            g["kar"] += u.jumlah_karyawan
            g["omzet"] += u.omzet_bulanan
        rows = []
        for kec, g in sorted(grouped.items(), key=lambda x: x[1]["total"], reverse=True):
            rows.append((kec, (kec, int(g["total"]), int(g["aktif"]), int(g["kar"]), format_rupiah(g["omzet"])), ()))
        self.recap_table.set_rows(rows)

    def _run_export(self, exporter: BaseExporter, ext: str) -> None:
        if not self._filtered:
            show_toast(self, "Tidak ada data untuk diekspor pada filter saat ini.", "warning")
            return
        stamp = datetime.now().strftime("%Y%m%d_%H%M")
        default_name = f"laporan_umkm_siantar_{stamp}{ext}"
        path = filedialog.asksaveasfilename(
            parent=self,
            initialdir=str(config.EXPORTS_DIR),
            initialfile=default_name,
            defaultextension=ext,
            filetypes=[(exporter.format_name, f"*{ext}")],
            title=f"Simpan {exporter.format_name}",
        )
        if not path:
            return
        try:
            saved = exporter.export(self._filtered, path)
            self.app.auth_service.log_action("EXPORT", "Laporan", f"Mengekspor {len(self._filtered)} UMKM ke {exporter.format_name} ({saved.name}).")
            show_toast(self, f"Berhasil diekspor: {saved.name}", "success")
            if ext == ".html" and messagebox.askyesno("Buka Peta?", "Peta web berhasil dibuat. Buka di browser sekarang?", parent=self):
                webbrowser.open(saved.as_uri())
        except Exception as exc:
            messagebox.showerror("Gagal Ekspor", f"Terjadi kesalahan:\n{exc}", parent=self)

    def _download_template(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self,
            initialdir=str(config.EXPORTS_DIR),
            initialfile="template_impor_umkm_siantar.csv",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            title="Simpan Template CSV",
        )
        if not path:
            return
        saved = self._import_service.write_template(path)
        show_toast(self, f"Template disimpan: {saved.name}", "success")

    def _run_import(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            title="Pilih File CSV Data UMKM",
            filetypes=[("CSV", "*.csv")],
        )
        if not path:
            return
        res = self._import_service.import_csv(path)
        self.app.auth_service.log_action("IMPORT", "Laporan", f"Impor CSV: {res.inserted} masuk, {res.skipped} dilewati.")
        self.refresh()
        summary = f"Berhasil diimpor: {res.inserted} data\nDilewati/gagal: {res.skipped} data"
        if res.errors:
            preview = "\n".join(res.errors[:8])
            if len(res.errors) > 8:
                preview += f"\n... dan {len(res.errors) - 8} catatan lainnya."
            summary += f"\n\nCatatan:\n{preview}"
        messagebox.showinfo("Hasil Impor CSV", summary, parent=self)

    def apply_theme(self) -> None:
        for card in (self.filter_card, self.export_card, self.import_card, self.recap_card):
            card.apply_theme()
        self.recap_table.apply_theme()
