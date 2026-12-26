"""Halaman Kalkulator HPP & Rekomendasi Harga Jual Kerajinan."""
from __future__ import annotations

from tkinter import messagebox
from typing import Callable, Dict, Optional

import customtkinter as ctk

from config.theme import Theme, font_sans, font_serif
from models.product import ProdukKerajinan
from services.craft_service import CraftService
from utils.formatters import format_rupiah, parse_float
from views.components import (
    Card,
    SectionHeader,
    SmoothScrollFrame,
    olive_button,
    primary_button,
    styled_entry,
    styled_option_menu,
)


class HPPCalculatorView(SmoothScrollFrame):
    """Kalkulator HPP (Bahan + Kemasan + Tenaga Kerja + Overhead) yang langsung terhubung ke produk."""

    def __init__(
        self,
        master,
        craft_service: CraftService,
        on_data_changed: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._craft = craft_service
        self._on_changed = on_data_changed
        self._products: Dict[str, ProdukKerajinan] = {}
        self._last_hpp = 0.0
        self._last_rekom = 0.0

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        SectionHeader(
            self,
            title="Kalkulator HPP & Harga Jual",
            subtitle="Hitung modal produksi akurat (bahan + kemasan + jam kerja + overhead) agar margin UMKM sehat",
        ).pack(fill="x", padx=22, pady=(14, 10))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=22, pady=(0, 20))
        grid.grid_columnconfigure(0, weight=3)
        grid.grid_columnconfigure(1, weight=2)

        # Panel Input
        left = Card(grid, corner_radius=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ctk.CTkLabel(left, text="Komponen Biaya per Unit Produk", font=font_serif(16, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", padx=18, pady=(16, 8))

        form = ctk.CTkFrame(left, fg_color="transparent")
        form.pack(fill="x", padx=18, pady=(0, 16))
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(form, text="Pilih Produk Referensi (memuat tarif tenaga kerja OOP otomatis)", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 4))
        self.opt_prod = styled_option_menu(
            form,
            values=["-"],
            height=38,
            fg_color=Theme.BG_CARD_SOFT,
            button_color=Theme.OLIVE,
            button_hover_color=Theme.OLIVE_HOVER,
            command=self._on_product_selected,
        )
        self.opt_prod.pack(fill="x", pady=(0, 8))

        def num_field(lbl: str, default: str) -> ctk.CTkEntry:
            ctk.CTkLabel(form, text=lbl, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
            e = styled_entry(form, placeholder=default, height=36)
            e.insert(0, default)
            e.pack(fill="x")
            e.bind("<KeyRelease>", lambda _e: self._calculate())
            return e

        self.e_bahan = num_field("Total Biaya Bahan Utama (benang / wax / bunga / manik) (Rp)", "22000")
        self.e_kemas = num_field("Biaya Kemasan (box kraft / pita / kartu ucapan / stiker) (Rp)", "5500")
        self.e_jam = num_field("Lama Waktu Pengerjaan (jam)", "0.75")
        self.e_upah = num_field("Tarif Tenaga Kerja per Jam (Rp)", "20000")
        self.e_overhead = num_field("Biaya Overhead (listrik, jarum, lem, dll.) (Rp)", "2000")

        ctk.CTkLabel(form, text="Target Margin Keuntungan (%)", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(10, 2))
        sl_row = ctk.CTkFrame(form, fg_color="transparent")
        sl_row.pack(fill="x")
        self.slider_margin = ctk.CTkSlider(
            sl_row,
            from_=15,
            to=75,
            number_of_steps=60,
            button_color=Theme.TERRACOTTA,
            progress_color=Theme.TERRACOTTA,
            cursor="hand2",
            command=lambda _v: self._calculate(),
        )
        self.slider_margin.set(45)
        self.slider_margin.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.lbl_margin_val = ctk.CTkLabel(sl_row, text="45%", font=font_sans(12, "bold"), text_color=Theme.TERRACOTTA, width=44)
        self.lbl_margin_val.pack(side="right")

        olive_button(form, "Hitung Ulang", self._calculate, height=36).pack(anchor="e", pady=(14, 0))

        # Panel Hasil
        right = ctk.CTkFrame(grid, fg_color=Theme.OLIVE, corner_radius=14)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(right, text="HASIL PERHITUNGAN HPP", font=font_sans(10, "bold"), text_color="#DCE2D2").pack(anchor="w", padx=20, pady=(20, 2))
        self.lbl_hpp = ctk.CTkLabel(right, text="Rp 0", font=font_serif(30, "bold"), text_color="#FFFFFF")
        self.lbl_hpp.pack(anchor="w", padx=20)

        ctk.CTkFrame(right, fg_color="#737B5B", height=1).pack(fill="x", padx=20, pady=12)

        self.lbl_breakdown = ctk.CTkLabel(
            right, text="", font=font_sans(11), text_color="#EDF0E7", justify="left"
        )
        self.lbl_breakdown.pack(anchor="w", padx=20)

        rekom_box = ctk.CTkFrame(right, fg_color="#4B5139", corner_radius=12)
        rekom_box.pack(fill="x", padx=20, pady=(16, 14))
        ctk.CTkLabel(rekom_box, text="REKOMENDASI HARGA JUAL", font=font_sans(9, "bold"), text_color="#E7C9A9").pack(anchor="w", padx=16, pady=(12, 2))
        self.lbl_rekom = ctk.CTkLabel(rekom_box, text="Rp 0", font=font_serif(26, "bold"), text_color="#FFFFFF")
        self.lbl_rekom.pack(anchor="w", padx=16)
        self.lbl_profit = ctk.CTkLabel(rekom_box, text="Estimasi laba: Rp 0 / pcs", font=font_sans(11), text_color="#DCE2D2")
        self.lbl_profit.pack(anchor="w", padx=16, pady=(2, 12))

        primary_button(right, "Terapkan ke Produk Terpilih  →", self._apply_to_product, height=40).pack(fill="x", padx=20, pady=(0, 20))

    def refresh(self) -> None:
        prods = self._craft.list_products()
        self._products = {f"{p.kode} — {p.nama}": p for p in prods}
        labels = list(self._products.keys()) or ["-"]
        self.opt_prod.configure(values=labels)
        if labels:
            self.opt_prod.set(labels[0])
            self._on_product_selected(labels[0])
        self._calculate()
        self.after(50, self.refresh_scrollregion)

    def _on_product_selected(self, label: str) -> None:
        prod = self._products.get(label)
        if not prod:
            return
        # Memanfaatkan POLYMORPHISM tarif_tenaga_kerja_jam() dari masing-masing subclass
        self.e_upah.delete(0, "end")
        self.e_upah.insert(0, str(int(prod.tarif_tenaga_kerja_jam())))
        self._calculate()

    def _val(self, entry: ctk.CTkEntry) -> float:
        try:
            return parse_float(entry.get() or "0")
        except ValueError:
            return 0.0

    def _calculate(self) -> None:
        bahan = self._val(self.e_bahan)
        kemas = self._val(self.e_kemas)
        jam = self._val(self.e_jam)
        upah = self._val(self.e_upah)
        overhead = self._val(self.e_overhead)
        margin = round(self.slider_margin.get())
        self.lbl_margin_val.configure(text=f"{margin}%")

        biaya_kerja = jam * upah
        total_hpp = bahan + kemas + biaya_kerja + overhead
        harga_ideal = total_hpp / (1.0 - margin / 100.0) if margin < 100 else total_hpp
        harga_rapi = round(harga_ideal / 500) * 500
        laba = harga_rapi - total_hpp

        self._last_hpp = total_hpp
        self._last_rekom = harga_rapi

        self.lbl_hpp.configure(text=format_rupiah(total_hpp))
        self.lbl_rekom.configure(text=format_rupiah(harga_rapi))
        self.lbl_profit.configure(text=f"Estimasi laba: {format_rupiah(laba)} / pcs ({margin}% margin)")
        self.lbl_breakdown.configure(
            text=(
                f"• Bahan Utama     :  {format_rupiah(bahan)}\n"
                f"• Kemasan         :  {format_rupiah(kemas)}\n"
                f"• Tenaga Kerja    :  {format_rupiah(biaya_kerja)}  ({jam:g} jam × {format_rupiah(upah)})\n"
                f"• Overhead        :  {format_rupiah(overhead)}"
            )
        )

    def _apply_to_product(self) -> None:
        prod = self._products.get(self.opt_prod.get())
        if not prod or prod.id is None:
            messagebox.showwarning("Pilih Produk", "Pilih produk referensi terlebih dahulu.")
            return
        if self._last_rekom <= 0:
            messagebox.showwarning("Nilai Belum Valid", "Total HPP dan harga jual harus lebih dari Rp 0.")
            return
        if messagebox.askyesno(
            "Perbarui Harga Produk",
            f"Terapkan hasil perhitungan ke '{prod.nama}'?\n\n"
            f"HPP baru: {format_rupiah(self._last_hpp)}\n"
            f"Harga Jual baru: {format_rupiah(self._last_rekom)}",
        ):
            self._craft.update_product_pricing(prod.id, self._last_hpp, self._last_rekom)
            if self._on_changed:
                self._on_changed()
            messagebox.showinfo("Berhasil", f"HPP & Harga Jual '{prod.nama}' berhasil diperbarui!")
