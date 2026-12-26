"""Komponen grafik Matplotlib terintegrasi tema Light/Dark."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import config
from utils.theme import ThemeManager


class ChartCard(ctk.CTkFrame):
    """Kartu grafik Matplotlib yang sinkron dengan tema & dapat diekspor ke PNG."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        theme: ThemeManager,
        title: str,
        subtitle: str = "",
        figsize: Tuple[float, float] = (5.4, 3.2),
    ) -> None:
        c = theme.colors
        super().__init__(
            master,
            fg_color=c["surface"],
            border_color=c["border"],
            border_width=1,
            corner_radius=14,
        )
        self._theme = theme
        self._title_text = title

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(12, 2))
        self._title_lbl = ctk.CTkLabel(
            header,
            text=title,
            font=(config.FONT_FAMILY, 13, "bold"),
            text_color=c["text"],
            anchor="w",
        )
        self._title_lbl.pack(anchor="w")
        self._sub_lbl = ctk.CTkLabel(
            header,
            text=subtitle,
            font=(config.FONT_FAMILY, 10),
            text_color=c["text_muted"],
            anchor="w",
        )
        if subtitle:
            self._sub_lbl.pack(anchor="w")

        self.figure = Figure(figsize=figsize, dpi=100, facecolor=c["chart_bg"])
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self._canvas_widget = self.canvas.get_tk_widget()
        self._canvas_widget.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self._canvas_widget.configure(bg=c["chart_bg"], highlightthickness=0)

    def _reset_axes(self) -> Dict[str, str]:
        c = self._theme.colors
        self.figure.clear()
        self.figure.patch.set_facecolor(c["chart_bg"])
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor(c["chart_bg"])
        self.configure(fg_color=c["surface"], border_color=c["border"])
        self._title_lbl.configure(text_color=c["text"])
        self._sub_lbl.configure(text_color=c["text_muted"])
        self._canvas_widget.configure(bg=c["chart_bg"])
        return c

    def _draw_empty(self, message: str = "Belum ada data untuk ditampilkan") -> None:
        c = self._reset_axes()
        self.ax.text(0.5, 0.5, message, ha="center", va="center", color=c["text_muted"], fontsize=10)
        self.ax.axis("off")
        self.canvas.draw_idle()

    def plot_bar_kecamatan(self, data: List[Tuple[str, int]]) -> None:
        """Grafik batang jumlah UMKM per kecamatan Kota Pematangsiantar."""
        if not data:
            self._draw_empty()
            return
        c = self._reset_axes()
        labels = [d[0].replace("Siantar ", "S. ") for d in data]
        values = [d[1] for d in data]

        bars = self.ax.bar(
            labels,
            values,
            color=c["primary"],
            width=0.62,
            edgecolor="none",
            zorder=3,
        )
        for bar, val in zip(bars, values):
            self.ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(values) * 0.03,
                str(val),
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color=c["chart_fg"],
            )

        self.ax.set_ylim(0, max(values) * 1.24 if values else 5)
        self.ax.grid(axis="y", color=c["chart_grid"], linestyle="--", linewidth=0.7, zorder=0)
        self.ax.tick_params(axis="x", labelcolor=c["chart_fg"], labelsize=8, rotation=24)
        self.ax.tick_params(axis="y", labelcolor=c["text_muted"], labelsize=8)
        for spine in ("top", "right"):
            self.ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            self.ax.spines[spine].set_color(c["chart_grid"])
        self.figure.tight_layout(pad=1.2)
        self.canvas.draw_idle()

    def plot_donut_kategori(self, data: List[Tuple[str, int, str]]) -> None:
        """Grafik donat proporsi UMKM per kategori usaha."""
        if not data:
            self._draw_empty()
            return
        c = self._reset_axes()
        labels = [d[0] for d in data]
        values = [d[1] for d in data]
        colors = [d[2] for d in data]
        total = sum(values)

        wedges, _ = self.ax.pie(
            values,
            colors=colors,
            startangle=90,
            wedgeprops=dict(width=0.40, edgecolor=c["chart_bg"], linewidth=2),
        )
        self.ax.text(0, 0.06, str(total), ha="center", va="center", fontsize=17, fontweight="bold", color=c["chart_fg"])
        self.ax.text(0, -0.17, "Total UMKM", ha="center", va="center", fontsize=8, color=c["text_muted"])

        short_labels = [f"{l[:16]} ({v})" for l, v in zip(labels, values)]
        self.ax.legend(
            wedges,
            short_labels,
            loc="center left",
            bbox_to_anchor=(0.94, 0.5),
            frameon=False,
            fontsize=7.6,
            labelcolor=c["chart_fg"],
        )
        self.figure.subplots_adjust(left=0.02, right=0.60, top=0.95, bottom=0.05)
        self.canvas.draw_idle()

    def plot_trend_bulanan(self, data: List[Tuple[str, int]]) -> None:
        """Grafik garis tren pendataan UMKM bulanan."""
        if not data:
            self._draw_empty()
            return
        c = self._reset_axes()
        labels = [d[0] for d in data]
        values = [d[1] for d in data]
        x = list(range(len(labels)))

        self.ax.plot(x, values, color=c["accent"], linewidth=2.4, marker="o", markersize=6, zorder=3)
        self.ax.fill_between(x, values, color=c["accent"], alpha=0.14, zorder=2)

        for xi, yi in zip(x, values):
            self.ax.text(xi, yi + 0.18, str(yi), ha="center", va="bottom", fontsize=7.5, color=c["chart_fg"])

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(labels, fontsize=7.8, rotation=22, color=c["chart_fg"])
        self.ax.set_ylim(0, max(values) + 1.5)
        self.ax.grid(axis="y", color=c["chart_grid"], linestyle="--", linewidth=0.7, zorder=0)
        self.ax.tick_params(axis="y", labelcolor=c["text_muted"], labelsize=8)
        for spine in ("top", "right"):
            self.ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            self.ax.spines[spine].set_color(c["chart_grid"])
        self.figure.tight_layout(pad=1.2)
        self.canvas.draw_idle()

    def plot_skala_horizontal(self, skala_data: Dict[str, int]) -> None:
        """Grafik batang horizontal skala usaha (Mikro, Kecil, Menengah)."""
        if not skala_data or sum(skala_data.values()) == 0:
            self._draw_empty()
            return
        c = self._reset_axes()
        labels = list(skala_data.keys())
        values = [skala_data[k] for k in labels]
        bar_colors = ["#14B8A6", "#3B82F6", "#8B5CF6"]

        bars = self.ax.barh(labels, values, color=bar_colors[: len(labels)], height=0.52, zorder=3)
        max_v = max(values) or 1
        for bar, val in zip(bars, values):
            pct = (val / sum(values)) * 100
            self.ax.text(
                val + max_v * 0.03,
                bar.get_y() + bar.get_height() / 2,
                f"{val} ({pct:.0f}%)",
                va="center",
                ha="left",
                fontsize=8.5,
                fontweight="bold",
                color=c["chart_fg"],
            )
        self.ax.set_xlim(0, max_v * 1.32)
        self.ax.grid(axis="x", color=c["chart_grid"], linestyle="--", linewidth=0.7, zorder=0)
        self.ax.tick_params(axis="y", labelcolor=c["chart_fg"], labelsize=9.5)
        self.ax.tick_params(axis="x", labelcolor=c["text_muted"], labelsize=8)
        for spine in ("top", "right"):
            self.ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            self.ax.spines[spine].set_color(c["chart_grid"])
        self.figure.tight_layout(pad=1.2)
        self.canvas.draw_idle()

    def save_png(self, output_path: str | Path) -> Path:
        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.figure.savefig(dest, dpi=150, facecolor=self.figure.get_facecolor(), bbox_inches="tight")
        return dest
