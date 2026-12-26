"""Dashboard utama LuluCraft bergaya editorial hangat dengan scroll super lancar."""
from __future__ import annotations

from typing import Callable, List, Optional, Tuple

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config.theme import Paths, Theme, font_sans, font_serif
from services.analytics_service import AnalyticsService
from services.craft_service import CraftService
from utils.formatters import days_until, format_rupiah, short_date_id
from utils.image_helper import load_circle_ctk_image, load_cover_ctk_image
from views.components import (
    Card,
    Debouncer,
    MetricCard,
    PillBadge,
    SectionHeader,
    SmoothScrollFrame,
    bind_click_recursive,
    olive_button,
    primary_button,
)


class DashboardView(SmoothScrollFrame):
    """Halaman ringkasan utama berisi hero banner, kategori bulat, KPI, grafik, produk unggulan, & alert."""

    def __init__(
        self,
        master,
        craft_service: CraftService,
        analytics_service: AnalyticsService,
        navigate: Callable[[str, str | None], None],
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._craft = craft_service
        self._analytics = analytics_service
        self._navigate = navigate
        self._fig_canvases: List[FigureCanvasTkAgg] = []
        self._hero_label: Optional[ctk.CTkLabel] = None
        self._hero_wrap: Optional[ctk.CTkFrame] = None
        self._last_banner_w: int = 0
        self._banner_debouncer = Debouncer(self, delay_ms=120)

        self.grid_columnconfigure(0, weight=1)
        self.refresh()

    def refresh(self) -> None:
        self._banner_debouncer.cancel()
        # Bersihkan figure matplotlib lama untuk mencegah kebocoran memori
        for fc in self._fig_canvases:
            try:
                fc.get_tk_widget().destroy()
            except Exception:
                pass
        self._fig_canvases.clear()

        for child in self.winfo_children():
            child.destroy()

        summary = self._analytics.dashboard_summary()
        trend = self._analytics.sales_trend(14)
        cat_data = self._analytics.category_breakdown()
        products = self._craft.list_products()

        pad_x = 22

        # 1. HERO BANNER responsif
        self._build_hero_banner(pad_x)

        # 2. DISCOVER BY CATEGORY (lingkaran foto produk yang mudah diklik)
        self._build_categories(pad_x)

        # 3. KPI SUMMARY CARDS
        self._build_kpi_row(summary, pad_x)

        # 4. CHARTS ROW (matplotlib styled hangat)
        self._build_charts(trend, cat_data, pad_x)

        # 5. FEATURED PIECES (5 produk unggulan)
        self._build_featured_products(products[:5], pad_x)

        # 6. TERRACOTTA BAND: DEADLINE PO TERDEKAT
        self._build_po_banner(summary["urgent_pos"], pad_x)

        # 7. ALERT STOK MENIPIS (Produk & Bahan Baku)
        self._build_stock_alerts(summary["low_products"], summary["low_materials"], pad_x)

        # Spacer bawah
        ctk.CTkFrame(self, fg_color="transparent", height=18).pack(fill="x")
        self.after(60, self.refresh_scrollregion)

    def _build_hero_banner(self, pad_x: int) -> None:
        wrap = ctk.CTkFrame(
            self,
            fg_color="#F2ECE2",
            corner_radius=16,
            border_width=1,
            border_color=Theme.BORDER,
            height=292,
        )
        wrap.pack(fill="x", padx=pad_x, pady=(16, 16))
        wrap.pack_propagate(False)
        self._hero_wrap = wrap
        self._last_banner_w = 0

        banner_img = load_cover_ctk_image(Paths.DASHBOARD_BANNER, (1200, 292), radius=15, centering=(0.55, 0.5))
        lbl_bg = ctk.CTkLabel(wrap, text="", image=banner_img)
        lbl_bg.place(relx=0.5, rely=0.5, anchor="center", relwidth=1.0, relheight=1.0)
        self._hero_label = lbl_bg
        wrap.bind("<Configure>", lambda _e: self._banner_debouncer.call(self._resize_hero_banner))

        # Teks editorial di area negatif kiri (cukup tinggi sehingga semua tombol terlihat jelas)
        left_box = ctk.CTkFrame(wrap, fg_color="#F2ECE2", corner_radius=12)
        left_box.place(x=24, rely=0.5, anchor="w")

        inner_hero = ctk.CTkFrame(left_box, fg_color="transparent")
        inner_hero.pack(padx=18, pady=14)

        ctk.CTkLabel(
            inner_hero,
            text="TERINSPIRASI DARI ALAM  •  STUDIO LULUCRAFT",
            font=font_sans(9, "bold"),
            text_color=Theme.TERRACOTTA,
        ).pack(anchor="w", pady=(0, 5))

        ctk.CTkLabel(
            inner_hero,
            text="Kerajinan tangan\npenuh kehangatan.",
            font=font_serif(27, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            justify="left",
        ).pack(anchor="w")

        ctk.CTkLabel(
            inner_hero,
            text="Pantau penjualan, stok benang & bahan, serta pesanan\ncustom LuluCraft dari satu dashboard yang tenang.",
            font=font_sans(11),
            text_color=Theme.TEXT_SECONDARY,
            justify="left",
            wraplength=390,
        ).pack(anchor="w", pady=(7, 14))

        btns = ctk.CTkFrame(inner_hero, fg_color="transparent")
        btns.pack(anchor="w")
        primary_button(
            btns,
            "+ Transaksi Kasir  →",
            lambda: self._navigate("pos", None),
            height=38,
        ).pack(side="left", padx=(0, 8))
        olive_button(
            btns,
            "+ Pesanan Custom PO",
            lambda: self._navigate("custom_orders", None),
            height=38,
        ).pack(side="left")

    def _resize_hero_banner(self) -> None:
        if not self._hero_wrap or not self._hero_label:
            return
        try:
            if not self._hero_wrap.winfo_exists():
                return
            w = max(600, (self._hero_wrap.winfo_width() // 64) * 64)
            if w == self._last_banner_w:
                return
            self._last_banner_w = w
            img = load_cover_ctk_image(Paths.DASHBOARD_BANNER, (w, 292), radius=15, centering=(0.55, 0.5))
            self._hero_label.configure(image=img)
        except Exception:
            pass

    def _build_categories(self, pad_x: int) -> None:
        sec = ctk.CTkFrame(self, fg_color="transparent")
        sec.pack(fill="x", padx=pad_x, pady=(0, 16))

        ctk.CTkLabel(
            sec,
            text="TELUSURI KATEGORI KERAJINAN",
            font=font_sans(10, "bold"),
            text_color=Theme.TEXT_SECONDARY,
        ).pack(pady=(0, 8))

        row = ctk.CTkFrame(sec, fg_color="transparent")
        row.pack(fill="x")
        for i in range(5):
            row.grid_columnconfigure(i, weight=1, uniform="catnav")

        cats = [
            ("Rajut", "Boneka, Topi, Tas, Selimut", "boneka_rajut.png"),
            ("Aromaterapi", "Lilin Soy Wax Alami", "lilin_aromaterapi.png"),
            ("Dekorasi", "Bunga Kecil Kering", "bunga_kering.png"),
            ("Aksesori", "Ganci, Gelang, Bookmark", "gantungan_kunci.png"),
            ("Hampers", "Paket Kado & Gift Box", "hampers_gift.png"),
        ]
        for idx, (name, sub, img_file) in enumerate(cats):
            item = ctk.CTkFrame(row, fg_color="transparent", corner_radius=12, cursor="hand2")
            item.grid(row=0, column=idx, padx=6, pady=2, sticky="nsew")

            inner = ctk.CTkFrame(item, fg_color="transparent")
            inner.pack(padx=6, pady=6)

            c_img = load_circle_ctk_image(
                Paths.product_image(img_file),
                82,
                border_color=Theme.BORDER_DARK,
                border_width=2,
            )
            lbl_img = ctk.CTkLabel(inner, text="", image=c_img, cursor="hand2")
            lbl_img.pack()
            ctk.CTkLabel(inner, text=name.upper(), font=font_sans(10, "bold"), text_color=Theme.TEXT_PRIMARY, cursor="hand2").pack(pady=(6, 0))
            ctk.CTkLabel(inner, text=sub, font=font_sans(9), text_color=Theme.TEXT_MUTED, cursor="hand2").pack()

            # Efek hover lembut & klik aktif di seluruh area kartu kategori
            def _make_hover(frame: ctk.CTkFrame, entering: bool):
                return lambda _e: frame.configure(fg_color=Theme.BG_WARM_ALT if entering else "transparent")

            item.bind("<Enter>", _make_hover(item, True), add="+")
            item.bind("<Leave>", _make_hover(item, False), add="+")
            bind_click_recursive(item, lambda cat=name: self._navigate("catalog", cat))

    def _build_kpi_row(self, summary: dict, pad_x: int) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=pad_x, pady=(0, 14))
        for i in range(4):
            row.grid_columnconfigure(i, weight=1, uniform="kpi")

        MetricCard(
            row,
            label="Omzet Bulan Ini",
            value=format_rupiah(summary["omzet_bulan"]),
            hint=f"{summary['jumlah_tx_bulan']} transaksi • Hari ini {format_rupiah(summary['omzet_hari'])}",
            accent=Theme.TERRACOTTA,
        ).grid(row=0, column=0, sticky="nsew", padx=(0, 7))

        laba_color = Theme.OLIVE if summary["laba_bersih_bulan"] >= 0 else Theme.DANGER
        MetricCard(
            row,
            label="Laba Bersih Bulan Ini",
            value=format_rupiah(summary["laba_bersih_bulan"]),
            hint=f"Biaya operasional: {format_rupiah(summary['pengeluaran_bulan'])}",
            accent=laba_color,
        ).grid(row=0, column=1, sticky="nsew", padx=7)

        MetricCard(
            row,
            label="Pesanan Custom (PO) Aktif",
            value=f"{summary['po_aktif']} Pesanan",
            hint=f"Sisa pelunasan: {format_rupiah(summary['po_piutang'])}",
            accent=Theme.GOLD,
        ).grid(row=0, column=2, sticky="nsew", padx=7)

        best_name = str(summary["best_seller"])
        if len(best_name) > 22:
            best_name = best_name[:21].rsplit(" ", 1)[0] + "…"
        MetricCard(
            row,
            label="Nilai Aset Stok (HPP)",
            value=format_rupiah(summary["nilai_aset"]),
            hint=f"Terlaris: {best_name} ({summary['best_seller_qty']} pcs)",
            accent=Theme.INFO,
        ).grid(row=0, column=3, sticky="nsew", padx=(7, 0))

    def _build_charts(
        self,
        trend: List[Tuple[str, float]],
        cat_data: List[Tuple[str, float]],
        pad_x: int,
    ) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=pad_x, pady=(0, 18))
        row.grid_columnconfigure(0, weight=3)
        row.grid_columnconfigure(1, weight=2)

        # Chart 1: Tren Penjualan 14 Hari
        c_left = Card(row)
        c_left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(
            c_left,
            text="Tren Penjualan 14 Hari Terakhir",
            font=font_serif(14, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", padx=16, pady=(12, 0))

        fig1 = Figure(figsize=(4.4, 2.35), dpi=96, facecolor=Theme.BG_CARD)
        ax1 = fig1.add_subplot(111)
        ax1.set_facecolor(Theme.BG_CARD)
        labels = [t[0] for t in trend]
        vals = [t[1] / 1000.0 for t in trend]
        x = list(range(len(labels)))
        ax1.plot(x, vals, color=Theme.TERRACOTTA, linewidth=2.2, marker="o", markersize=4.5, markerfacecolor="#FFFFFF", markeredgewidth=1.8)
        ax1.fill_between(x, vals, color=Theme.TERRACOTTA, alpha=0.14)
        ax1.set_xticks(x[::2])
        ax1.set_xticklabels(labels[::2], fontsize=8, color=Theme.TEXT_SECONDARY)
        ax1.tick_params(axis="y", labelsize=8, colors=Theme.TEXT_SECONDARY)
        ax1.set_ylabel("Ribu Rp", fontsize=8, color=Theme.TEXT_MUTED)
        ax1.grid(axis="y", linestyle="--", linewidth=0.6, color=Theme.BORDER)
        for spine in ("top", "right"):
            ax1.spines[spine].set_visible(False)
        ax1.spines["left"].set_color(Theme.BORDER)
        ax1.spines["bottom"].set_color(Theme.BORDER)
        fig1.tight_layout(pad=1.2)

        canvas1 = FigureCanvasTkAgg(fig1, master=c_left)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self._fig_canvases.append(canvas1)

        # Chart 2: Distribusi Kategori
        c_right = Card(row)
        c_right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(
            c_right,
            text="Pendapatan per Kategori",
            font=font_serif(14, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", padx=16, pady=(12, 0))

        fig2 = Figure(figsize=(3.4, 2.35), dpi=96, facecolor=Theme.BG_CARD)
        ax2 = fig2.add_subplot(111)
        ax2.set_facecolor(Theme.BG_CARD)
        if cat_data:
            c_labels = [c[0] for c in cat_data]
            c_vals = [c[1] for c in cat_data]
            wedges, _texts, autotexts = ax2.pie(
                c_vals,
                labels=None,
                autopct="%1.0f%%",
                pctdistance=0.72,
                startangle=140,
                colors=Theme.CHART_PALETTE[: len(c_vals)],
                wedgeprops={"width": 0.48, "edgecolor": "white", "linewidth": 1.6},
            )
            for at in autotexts:
                at.set_fontsize(7.5)
                at.set_color("white")
                at.set_weight("bold")
            ax2.legend(
                wedges,
                c_labels,
                loc="center left",
                bbox_to_anchor=(0.93, 0.5),
                frameon=False,
                fontsize=8,
                labelcolor=Theme.TEXT_PRIMARY,
            )
        else:
            ax2.text(0.5, 0.5, "Belum ada data", ha="center", va="center", color=Theme.TEXT_MUTED)
            ax2.axis("off")
        fig2.tight_layout(pad=0.9)

        canvas2 = FigureCanvasTkAgg(fig2, master=c_right)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self._fig_canvases.append(canvas2)

    def _build_featured_products(self, featured: list, pad_x: int) -> None:
        SectionHeader(
            self,
            title="Produk Unggulan Studio",
            subtitle="Koleksi kerajinan pilihan paling diminati pelanggan LuluCraft",
            action_text="Lihat Semua Katalog  →",
            action_cmd=lambda: self._navigate("catalog", "Semua"),
        ).pack(fill="x", padx=pad_x, pady=(0, 10))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=pad_x, pady=(0, 20))
        for i in range(5):
            grid.grid_columnconfigure(i, weight=1, uniform="feat")

        for col, prod in enumerate(featured):
            card = Card(grid, corner_radius=12, cursor="hand2")
            card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 5, 0 if col == 4 else 5))

            img_wrap = ctk.CTkFrame(card, fg_color=Theme.BG_WARM_ALT, corner_radius=10, height=136)
            img_wrap.pack(fill="x", padx=8, pady=(8, 8))
            img_wrap.pack_propagate(False)

            im = load_cover_ctk_image(Paths.product_image(prod.gambar), (160, 136), radius=9)
            ctk.CTkLabel(img_wrap, text="", image=im).place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)

            if prod.badge:
                badge_bg = Theme.TERRACOTTA if prod.badge == "BESTSELLER" else (Theme.OLIVE if prod.badge == "NEW" else Theme.GOLD)
                PillBadge(img_wrap, prod.badge, bg_color=badge_bg).place(x=8, y=8)

            ctk.CTkLabel(
                card,
                text=prod.nama,
                font=font_sans(10, "bold"),
                text_color=Theme.TEXT_PRIMARY,
                wraplength=140,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=10)

            ctk.CTkLabel(
                card,
                text=f"{prod.kategori} • {prod.tipe_stok}",
                font=font_sans(9),
                text_color=Theme.TEXT_MUTED,
                anchor="w",
            ).pack(fill="x", padx=10, pady=(1, 6))

            ctk.CTkFrame(card, fg_color="transparent", height=1).pack(fill="both", expand=True)

            foot = ctk.CTkFrame(card, fg_color="transparent")
            foot.pack(fill="x", padx=10, pady=(0, 10))
            ctk.CTkLabel(
                foot,
                text=format_rupiah(prod.harga_jual),
                font=font_serif(12, "bold"),
                text_color=Theme.TERRACOTTA,
            ).pack(side="left")

            stok_fg = Theme.DANGER if prod.is_stok_menipis else Theme.OLIVE
            ctk.CTkLabel(
                foot,
                text=f"Stok {prod.stok}",
                font=font_sans(9, "bold"),
                text_color=stok_fg,
            ).pack(side="right")

            bind_click_recursive(card, lambda cat=prod.kategori: self._navigate("catalog", cat))

    def _build_po_banner(self, urgent_pos: list, pad_x: int) -> None:
        band = ctk.CTkFrame(self, fg_color=Theme.TERRACOTTA, corner_radius=16)
        band.pack(fill="x", padx=pad_x, pady=(0, 18))
        band.grid_columnconfigure(0, weight=2)
        band.grid_columnconfigure(1, weight=3)

        left = ctk.CTkFrame(band, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=24, pady=20)

        ctk.CTkLabel(left, text="ANTREAN PESANAN CUSTOM", font=font_sans(9, "bold"), text_color="#F0D4C2").pack(anchor="w")
        ctk.CTkLabel(left, text="Jadwal Produksi\n& Deadline Terdekat", font=font_serif(21, "bold"), text_color="#FFFFFF", justify="left").pack(anchor="w", pady=(4, 6))
        ctk.CTkLabel(
            left,
            text="Pastikan rajutan, lilin souvenir, dan paket\nhampers selesai tepat waktu untuk pelanggan.",
            font=font_sans(11),
            text_color="#F4E3D7",
            justify="left",
        ).pack(anchor="w", pady=(0, 12))
        ctk.CTkButton(
            left,
            text="  Kelola Semua PO  →  ",
            height=36,
            width=0,
            corner_radius=8,
            fg_color="#FFFFFF",
            hover_color=Theme.BG_CREAM,
            text_color=Theme.TERRACOTTA,
            font=font_sans(11, "bold"),
            cursor="hand2",
            command=lambda: self._navigate("custom_orders", None),
        ).pack(anchor="w")

        right = ctk.CTkFrame(band, fg_color="#8A4526", corner_radius=12)
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 20), pady=16)

        if not urgent_pos:
            ctk.CTkLabel(
                right,
                text="Tidak ada pesanan PO aktif saat ini. Semua pesanan sudah selesai!",
                font=font_sans(11),
                text_color="#F4E3D7",
            ).pack(padx=18, pady=34)
            return

        for po in urgent_pos[:4]:
            r = ctk.CTkFrame(right, fg_color="#9C5230", corner_radius=8)
            r.pack(fill="x", padx=12, pady=5)
            left_info = ctk.CTkFrame(r, fg_color="transparent")
            left_info.pack(side="left", padx=12, pady=7)
            ctk.CTkLabel(
                left_info,
                text=f"{po['kode_po']}  •  {po['nama_produk']}",
                font=font_sans(11, "bold"),
                text_color="#FFFFFF",
            ).pack(anchor="w")
            ctk.CTkLabel(
                left_info,
                text=f"{po['nama_pelanggan']}  |  Status: {po['status']}  |  Sisa: {format_rupiah(po['sisa'])}",
                font=font_sans(10),
                text_color="#F2DDD0",
            ).pack(anchor="w")

            dl_days = days_until(po["deadline"])
            dl_text = f"H-{dl_days}" if (dl_days is not None and dl_days > 0) else ("HARI INI" if dl_days == 0 else short_date_id(po["deadline"]))
            PillBadge(r, f"Deadline {dl_text}", bg_color="#FFFFFF", text_color=Theme.TERRACOTTA).pack(side="right", padx=12)

    def _build_stock_alerts(self, low_products: list, low_materials: list, pad_x: int) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=pad_x, pady=(0, 6))
        row.grid_columnconfigure(0, weight=1)
        row.grid_columnconfigure(1, weight=1)

        # Produk menipis
        c1 = Card(row)
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        h1 = ctk.CTkFrame(c1, fg_color="transparent")
        h1.pack(fill="x", padx=14, pady=(12, 6))
        ctk.CTkLabel(h1, text="Peringatan Stok Produk Jadi", font=font_serif(13, "bold"), text_color=Theme.TEXT_PRIMARY).pack(side="left")
        PillBadge(h1, f"{len(low_products)} Item", bg_color=Theme.DANGER_BG if low_products else Theme.SUCCESS_BG, text_color=Theme.DANGER if low_products else Theme.SUCCESS).pack(side="right")

        if not low_products:
            ctk.CTkLabel(c1, text="Semua stok produk jadi masih aman.", font=font_sans(11), text_color=Theme.TEXT_SECONDARY).pack(anchor="w", padx=14, pady=(4, 14))
        else:
            for p in low_products[:5]:
                r = ctk.CTkFrame(c1, fg_color=Theme.BG_CARD_SOFT, corner_radius=8)
                r.pack(fill="x", padx=12, pady=3)
                ctk.CTkLabel(r, text=f"{p['kode']} — {p['nama']}", font=font_sans(10), text_color=Theme.TEXT_PRIMARY).pack(side="left", padx=10, pady=6)
                ctk.CTkLabel(r, text=f"Sisa {p['stok']} (min {p['stok_minimum']})", font=font_sans(10, "bold"), text_color=Theme.DANGER).pack(side="right", padx=10)
            ctk.CTkFrame(c1, fg_color="transparent", height=8).pack()

        # Bahan baku menipis
        c2 = Card(row)
        c2.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        h2 = ctk.CTkFrame(c2, fg_color="transparent")
        h2.pack(fill="x", padx=14, pady=(12, 6))
        ctk.CTkLabel(h2, text="Peringatan Stok Bahan Baku", font=font_serif(13, "bold"), text_color=Theme.TEXT_PRIMARY).pack(side="left")
        PillBadge(h2, f"{len(low_materials)} Bahan", bg_color=Theme.WARNING_BG if low_materials else Theme.SUCCESS_BG, text_color=Theme.WARNING if low_materials else Theme.SUCCESS).pack(side="right")

        if not low_materials:
            ctk.CTkLabel(c2, text="Semua stok bahan baku masih mencukupi.", font=font_sans(11), text_color=Theme.TEXT_SECONDARY).pack(anchor="w", padx=14, pady=(4, 14))
        else:
            for m in low_materials[:5]:
                r = ctk.CTkFrame(c2, fg_color=Theme.BG_CARD_SOFT, corner_radius=8)
                r.pack(fill="x", padx=12, pady=3)
                ctk.CTkLabel(r, text=f"{m['kode']} — {m['nama']}", font=font_sans(10), text_color=Theme.TEXT_PRIMARY).pack(side="left", padx=10, pady=6)
                ctk.CTkLabel(r, text=f"Sisa {m['stok']:g} {m['satuan']} (min {m['stok_minimum']:g})", font=font_sans(10, "bold"), text_color=Theme.WARNING).pack(side="right", padx=10)
            ctk.CTkFrame(c2, fg_color="transparent", height=8).pack()
