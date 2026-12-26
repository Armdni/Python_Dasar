"""Halaman Laporan Keuangan, Laba Rugi, dan Ekspor CSV / PDF."""
from __future__ import annotations

import os
from datetime import datetime, timedelta
from tkinter import messagebox, ttk

import customtkinter as ctk

from config.theme import Theme, font_sans
from services.analytics_service import AnalyticsService
from services.craft_service import CraftService
from services.export_service import ExportService
from services.order_service import OrderService
from utils.formatters import format_rupiah
from views.components import Card, MetricCard, SectionHeader, olive_button, outline_button, primary_button, styled_entry


class ReportsView(ctk.CTkFrame):
    """Menampilkan ringkasan laba rugi, riwayat transaksi, cetak ulang struk, dan ekspor file."""

    def __init__(
        self,
        master,
        craft_service: CraftService,
        order_service: OrderService,
        analytics_service: AnalyticsService,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._craft = craft_service
        self._orders = order_service
        self._analytics = analytics_service
        self._last_txs = []
        self._last_summary = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        SectionHeader(
            self,
            title="Laporan Penjualan & Laba Rugi",
            subtitle="Filter periode, tinjau keuntungan bersih, cetak ulang struk, atau ekspor CSV / PDF",
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(14, 8))

        self._build_filter_bar()
        self._build_kpi_row()
        self._build_table()
        self.refresh()

    def _build_filter_bar(self) -> None:
        card = Card(self, corner_radius=10)
        card.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 8))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=8)

        ctk.CTkLabel(row, text="Dari:", font=font_sans(11, "bold"), text_color=Theme.TEXT_SECONDARY).pack(side="left", padx=(0, 4))
        self.e_start = styled_entry(row, placeholder="YYYY-MM-DD", width=112, height=34)
        self.e_start.insert(0, (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
        self.e_start.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(row, text="Sampai:", font=font_sans(11, "bold"), text_color=Theme.TEXT_SECONDARY).pack(side="left", padx=(0, 4))
        self.e_end = styled_entry(row, placeholder="YYYY-MM-DD", width=112, height=34)
        self.e_end.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.e_end.pack(side="left", padx=(0, 8))

        olive_button(row, "Terapkan", self.refresh, height=34).pack(side="left", padx=(0, 5))
        outline_button(row, "Semua", self._clear_dates, height=34).pack(side="left")

        acts = ctk.CTkFrame(row, fg_color="transparent")
        acts.pack(side="right")
        outline_button(acts, "Struk PDF", self._export_selected_receipt, height=34).pack(side="left", padx=(0, 5))
        outline_button(acts, "Ekspor CSV", self._export_csv, height=34).pack(side="left", padx=(0, 5))
        primary_button(acts, "Laporan PDF", self._export_pdf, height=34).pack(side="left")

    def _build_kpi_row(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=2, column=0, sticky="ew", padx=22, pady=(0, 8))
        for i in range(4):
            row.grid_columnconfigure(i, weight=1, uniform="rkpi")

        self.kpi_omzet = MetricCard(row, "Total Omzet", "Rp 0", "", Theme.TERRACOTTA)
        self.kpi_omzet.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self.kpi_hpp = MetricCard(row, "Total HPP Terjual", "Rp 0", "", Theme.GOLD)
        self.kpi_hpp.grid(row=0, column=1, sticky="nsew", padx=7)
        self.kpi_exp = MetricCard(row, "Biaya Operasional", "Rp 0", "", Theme.INFO)
        self.kpi_exp.grid(row=0, column=2, sticky="nsew", padx=7)
        self.kpi_net = MetricCard(row, "Laba Bersih", "Rp 0", "", Theme.OLIVE)
        self.kpi_net.grid(row=0, column=3, sticky="nsew", padx=(7, 0))

    def _build_table(self) -> None:
        wrap = Card(self, corner_radius=12)
        wrap.grid(row=3, column=0, sticky="nsew", padx=22, pady=(0, 12))
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        cols = ("nota", "tanggal", "pelanggan", "metode", "subtotal", "diskon", "total", "laba", "kasir")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings", style="Lulu.Treeview", selectmode="browse")
        for key, lbl, w, minw, anc, stretch in [
            ("nota", "No. Nota", 130, 110, "center", False),
            ("tanggal", "Tanggal", 125, 105, "center", False),
            ("pelanggan", "Pelanggan", 160, 110, "w", True),
            ("metode", "Metode", 82, 70, "center", False),
            ("subtotal", "Subtotal", 105, 85, "e", False),
            ("diskon", "Diskon", 88, 70, "e", False),
            ("total", "Grand Total", 110, 90, "e", False),
            ("laba", "Laba Kotor", 105, 85, "e", False),
            ("kasir", "Kasir", 140, 100, "w", True),
        ]:
            self.tree.heading(key, text=lbl)
            self.tree.column(key, width=w, minwidth=minw, anchor=anc, stretch=stretch)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=(8, 0))
        sb_y = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview, style="Lulu.Vertical.TScrollbar")
        sb_x = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview, style="Lulu.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        sb_y.grid(row=0, column=1, sticky="ns", pady=(8, 0), padx=(0, 6))
        sb_x.grid(row=1, column=0, sticky="ew", padx=(8, 0), pady=(0, 6))

    def _clear_dates(self) -> None:
        self.e_start.delete(0, "end")
        self.e_end.delete(0, "end")
        self.refresh()

    def refresh(self) -> None:
        start = self.e_start.get().strip()
        end = self.e_end.get().strip()
        summary = self._analytics.profit_loss_report(start, end)
        txs = self._orders.list_transactions(start, end, limit=300)
        self._last_summary = summary
        self._last_txs = txs

        self.kpi_omzet.update_values(format_rupiah(summary["omzet"]), f"{int(summary['jumlah_transaksi'])} transaksi")
        self.kpi_hpp.update_values(format_rupiah(summary["hpp"]), f"Laba kotor: {format_rupiah(summary['laba_kotor'])}")
        self.kpi_exp.update_values(format_rupiah(summary["pengeluaran"]), f"DP PO masuk: {format_rupiah(summary['dp_po_masuk'])}")
        self.kpi_net.update_values(format_rupiah(summary["laba_bersih"]), "Laba kotor − Operasional")

        for i in self.tree.get_children():
            self.tree.delete(i)
        for t in txs:
            self.tree.insert(
                "",
                "end",
                iid=str(t["id"]),
                values=(
                    t["nomor_nota"], str(t["tanggal"])[:16], t["nama_pelanggan"],
                    t["metode_bayar"], format_rupiah(t["subtotal"]), format_rupiah(t["diskon"]),
                    format_rupiah(t["grand_total"]), format_rupiah(t["laba_kotor"]), t["kasir"],
                ),
            )

    def _export_selected_receipt(self) -> None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Pilih Transaksi", "Pilih salah satu baris transaksi untuk mencetak ulang struk PDF.")
            return
        detail = self._orders.get_transaction_detail(int(sel[0]))
        if not detail:
            return
        path = ExportService.export_receipt_pdf(detail, self._craft.get_settings())
        messagebox.showinfo("Struk PDF Tersimpan", f"Struk berhasil dibuat:\n{os.path.basename(path)}\n(folder exports/)")

    def _export_csv(self) -> None:
        path = ExportService.export_sales_csv(self._last_txs)
        messagebox.showinfo("Ekspor CSV Berhasil", f"File CSV tersimpan di:\n{os.path.basename(path)}\n(folder exports/)")

    def _export_pdf(self) -> None:
        period = f"{self.e_start.get().strip() or 'Awal'} s/d {self.e_end.get().strip() or 'Sekarang'}"
        path = ExportService.export_report_pdf(self._last_txs, self._last_summary, self._craft.get_settings(), period)
        messagebox.showinfo("Laporan PDF Berhasil", f"Laporan keuangan tersimpan di:\n{os.path.basename(path)}\n(folder exports/)")
