"""Halaman Laporan & Statistik: filter periode, grafik tren 7 hari, rekap poli, diagnosis, ekspor CSV."""
import csv
import math
import tkinter as tk
from tkinter import filedialog

import customtkinter as ctk

from ...config import rupiah, short_name
from ...core.services import PERIODS
from ..theme import BORDER, CARD, GRID_LINE, MUTED, PRIMARY, PRIMARY_LIGHT, PURPLE, PURPLE_BG, SOFT, SUCCESS, SUCCESS_BG, TEAL, TEAL_BG, TEXT, font
from ..widgets import BaseView, Card, DataTable, StatCard, combo, ghost_button, primary_button, show_error, show_info


class ReportsView(BaseView):
    page_key = "laporan"

    def build(self, period="7 Hari Terakhir", **kwargs):
        if period not in PERIODS:
            period = "7 Hari Terakhir"
        self.period = period
        summary = self.svc.reports.summary(period)
        self._series = self.svc.reports.weekly_series()

        # ------------------------------------------------------------ toolbar periode & ekspor
        bar = ctk.CTkFrame(self.body, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        bar.grid_columnconfigure(2, weight=1)
        ctk.CTkLabel(bar, text="Periode", font=font(11, "bold"), text_color=MUTED).grid(row=0, column=0, padx=(0, 8))
        self.period_cb = combo(bar, list(PERIODS.keys()), width=190, command=self._change_period)
        self.period_cb.set(period)
        self.period_cb.grid(row=0, column=1)
        ghost_button(bar, "📄  Ekspor Kunjungan", command=lambda: self._export("visit"), width=178, height=38,
                     font=font(12, "bold")).grid(row=0, column=3, padx=(0, 8))
        primary_button(bar, "📄  Ekspor Pendapatan", command=lambda: self._export("payment"), width=190, height=38,
                       font=font(12, "bold")).grid(row=0, column=4)

        # ------------------------------------------------------------ kartu ringkasan
        stats_row = ctk.CTkFrame(self.body, fg_color="transparent")
        stats_row.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        cards = [
            dict(icon="🩺", icon_fg=PRIMARY, icon_bg=SOFT, title="Total Kunjungan", value=str(summary["visits"]),
                 caption=f"{summary['completed']} kunjungan selesai"),
            dict(icon="💰", icon_fg=SUCCESS, icon_bg=SUCCESS_BG, title="Total Pendapatan",
                 value=rupiah(summary["revenue"]), caption=f"{summary['payments']} transaksi lunas"),
            dict(icon="📈", icon_fg=PURPLE, icon_bg=PURPLE_BG, title="Rata-rata per Kunjungan",
                 value=rupiah(summary["avg"]), caption="Pendapatan per kunjungan"),
            dict(icon="👥", icon_fg=TEAL, icon_bg=TEAL_BG, title="Pasien Baru",
                 value=str(summary["new_patients"]), caption=f"Terdaftar pada periode ini"),
        ]
        for i, opts in enumerate(cards):
            stats_row.grid_columnconfigure(i, weight=1, uniform="stat")
            StatCard(stats_row, **opts).grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 12, 0))

        # ------------------------------------------------------------ grafik tren 7 hari
        chart_card = Card(self.body)
        chart_card.grid(row=2, column=0, sticky="ew", pady=(0, 16))
        head = ctk.CTkFrame(chart_card.body, fg_color="transparent")
        head.pack(fill="x")
        ctk.CTkLabel(head, text="Tren Kunjungan 7 Hari Terakhir", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        legend = ctk.CTkFrame(head, fg_color="transparent")
        legend.pack(side="right")
        for text, color in (("Hari ini", PRIMARY), ("Hari lainnya", PRIMARY_LIGHT)):
            ctk.CTkFrame(legend, width=10, height=10, corner_radius=3, fg_color=color).pack(side="left", padx=(10, 4))
            ctk.CTkLabel(legend, text=text, font=font(11), text_color=MUTED).pack(side="left")
        ctk.CTkLabel(chart_card.body, text="Jumlah kunjungan pasien per hari (tidak termasuk kunjungan batal)",
                     font=font(11), text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 4))
        self.chart = tk.Canvas(chart_card.body, height=238, bg=CARD, highlightthickness=0, bd=0)
        self.chart.pack(fill="x", pady=(6, 0))
        self.chart.bind("<Configure>", self._draw_chart)
        self.app.after_idle(self._draw_chart)

        # ------------------------------------------------------------ rekap poli & diagnosis
        bottom = ctk.CTkFrame(self.body, fg_color="transparent")
        bottom.grid(row=3, column=0, sticky="ew")
        bottom.grid_columnconfigure(0, weight=1, uniform="rep")
        bottom.grid_columnconfigure(1, weight=1, uniform="rep")

        poli_card = Card(bottom)
        poli_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        ctk.CTkLabel(poli_card.body, text="Rekap per Poli", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x", pady=(0, 10))
        poli_table = DataTable(poli_card.body, [("Poli", 3, "w"), ("Kunjungan", 1, "e"), ("Pendapatan", 2, "e")],
                               empty_text="Belum ada data kunjungan pada periode ini.")
        poli_table.pack(fill="x")
        for row in summary["by_poli"]:
            poli_table.add_row([("strong", row["poli"]), str(row["visits"]), rupiah(row["revenue"])])

        diag_card = Card(bottom)
        diag_card.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(diag_card.body, text="Diagnosis Terbanyak", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x", pady=(0, 10))
        diag_table = DataTable(diag_card.body, [("Kode", 0, "w"), ("Diagnosis", 4, "w"), ("Kasus", 0, "e")],
                               empty_text="Belum ada data diagnosis pada periode ini.")
        diag_table.pack(fill="x")
        for row in summary["top_diag"]:
            diag_table.add_row([("badge", row["code"], PRIMARY, SOFT), short_name(row["name"], 34), str(row["n"])])

    # ---------------------------------------------------------------- aksi
    def _change_period(self, choice):
        if choice and choice != self.period and choice in PERIODS:
            self.app.navigate("laporan", period=choice)

    def _export(self, kind):
        if kind == "visit":
            headers, rows = self.svc.reports.visit_rows(self.period)
            slug = "kunjungan"
        else:
            headers, rows = self.svc.reports.payment_rows(self.period)
            slug = "pendapatan"
        if not rows:
            show_info(self.app, "Tidak Ada Data",
                      f"Belum ada data {slug} pada periode {self.period.lower()} untuk diekspor.")
            return
        period_slug = self.period.split()[0].lower()
        path = filedialog.asksaveasfilename(
            parent=self.app, title="Simpan Laporan CSV", defaultextension=".csv",
            initialfile=f"laporan_{slug}_{period_slug}.csv", filetypes=[("File CSV", "*.csv")],
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as handle:
                writer = csv.writer(handle, delimiter=";")
                writer.writerow(headers)
                writer.writerows(rows)
        except OSError as exc:
            show_error(self.app, "Ekspor Gagal", f"File tidak dapat disimpan: {exc}")
            return
        show_info(self.app, "Ekspor Berhasil", f"{len(rows)} baris data berhasil disimpan ke:\n{path}",
                  kind="success", icon="✓", preformatted=True)

    # ---------------------------------------------------------------- grafik batang
    def _draw_chart(self, event=None):
        canvas = self.chart
        try:
            if not canvas.winfo_exists():
                return
            width = canvas.winfo_width()
            height = canvas.winfo_height() or 238
        except tk.TclError:
            return
        if width < 80:
            return
        canvas.delete("all")
        series = self._series
        max_value = max([item["visits"] for item in series] + [1])
        step = 1 if max_value <= 6 else math.ceil(max_value / 5)
        top_value = math.ceil(max_value / step) * step
        left, right, top, bottom = 40, 14, 24, 40
        plot_w = width - left - right
        plot_h = height - top - bottom

        tick = 0
        while tick <= top_value:
            y = top + plot_h - plot_h * tick / top_value
            canvas.create_line(left, y, width - right, y, fill=GRID_LINE, dash=(4, 4) if tick else ())
            canvas.create_text(left - 8, y, text=str(tick), anchor="e", fill=MUTED, font=("Segoe UI", 9))
            tick += step

        count = len(series)
        slot = plot_w / count
        bar_w = min(46, slot * 0.46)
        base_y = top + plot_h
        last_index = count - 1
        for index, item in enumerate(series):
            cx = left + slot * index + slot / 2
            x0, x1 = cx - bar_w / 2, cx + bar_w / 2
            value = item["visits"]
            is_today = index == last_index
            color = PRIMARY if is_today else PRIMARY_LIGHT
            if value <= 0:
                canvas.create_rectangle(x0, base_y - 3, x1, base_y, fill="#E3ECF9", outline="")
                canvas.create_text(cx, base_y - 14, text="0", fill=MUTED, font=("Segoe UI", 9))
            else:
                bar_h = max(plot_h * value / top_value, 8)
                y0 = base_y - bar_h
                self._rounded_bar(canvas, x0, y0, x1, base_y, min(8, bar_w / 2), color)
                canvas.create_text(cx, y0 - 11, text=str(value), fill=TEXT if is_today else MUTED,
                                   font=("Segoe UI", 10, "bold" if is_today else "normal"))
            label_color = PRIMARY if is_today else MUTED
            canvas.create_text(cx, base_y + 14, text=item["day_name"], fill=label_color,
                               font=("Segoe UI", 9, "bold" if is_today else "normal"))
            canvas.create_text(cx, base_y + 28, text=str(item["day_num"]), fill=label_color,
                               font=("Segoe UI", 9))

    @staticmethod
    def _rounded_bar(canvas, x0, y0, x1, y1, radius, fill):
        if y1 - y0 <= 2 * radius or x1 - x0 <= 2 * radius:
            canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline="")
            return
        canvas.create_rectangle(x0, y0 + radius, x1, y1, fill=fill, outline="")
        canvas.create_rectangle(x0 + radius, y0, x1 - radius, y1, fill=fill, outline="")
        canvas.create_oval(x0, y0, x0 + 2 * radius, y0 + 2 * radius, fill=fill, outline="")
        canvas.create_oval(x1 - 2 * radius, y0, x1, y0 + 2 * radius, fill=fill, outline="")
