"""Halaman Kasir (Point of Sale) LuluCraft dengan keranjang interaktif & cetak struk PDF."""
from __future__ import annotations

import os
from tkinter import messagebox
from typing import Callable, Dict, List, Optional

import customtkinter as ctk

from config.theme import Paths, Theme, font_sans, font_serif
from models.order import ItemTransaksi, Transaksi
from models.product import KATEGORI_LIST, ProdukKerajinan
from models.user import Pengguna
from services.craft_service import CraftService
from services.export_service import ExportService
from services.order_service import OrderService
from utils.formatters import format_rupiah, parse_float
from utils.image_helper import load_cover_ctk_image
from views.components import (
    Card,
    Debouncer,
    SectionHeader,
    SmoothScrollFrame,
    bind_click_recursive,
    olive_button,
    outline_button,
    primary_button,
    styled_entry,
    styled_option_menu,
)


class POSView(ctk.CTkFrame):
    """Tampilan kasir dua kolom: daftar produk bergambar di kiri, keranjang & pembayaran di kanan."""

    def __init__(
        self,
        master,
        craft_service: CraftService,
        order_service: OrderService,
        user: Pengguna,
        on_data_changed: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._craft = craft_service
        self._orders = order_service
        self._user = user
        self._on_changed = on_data_changed
        self._cart: Dict[int, ItemTransaksi] = {}
        self._kategori = "Semua"
        self._cols = 3
        self._products_cache: List[ProdukKerajinan] = []
        self._search_debouncer = Debouncer(self, delay_ms=160)
        self._resize_debouncer = Debouncer(self, delay_ms=150)

        self.grid_columnconfigure(0, weight=7)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(1, weight=1)

        SectionHeader(
            self,
            title="Kasir / Point of Sale",
            subtitle="Klik produk atau tombol '+ Tambah' untuk mengisi keranjang, lalu proses pembayaran",
        ).grid(row=0, column=0, columnspan=2, sticky="ew", padx=22, pady=(14, 8))

        self._build_left_products()
        self._build_right_cart()
        self.refresh()

    def refresh_scrollregion(self) -> None:
        self.prod_scroll.refresh_scrollregion()
        self.cart_scroll.refresh_scrollregion()

    def _build_left_products(self) -> None:
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(22, 8), pady=(0, 12))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=1)

        filter_card = Card(left, corner_radius=10)
        filter_card.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        fi = ctk.CTkFrame(filter_card, fg_color="transparent")
        fi.pack(fill="x", padx=10, pady=8)

        self.ent_search = styled_entry(fi, placeholder="Cari produk...", width=210, height=34)
        self.ent_search.pack(side="left", padx=(0, 8))
        self.ent_search.bind("<KeyRelease>", lambda _e: self._search_debouncer.call(self._render_products))

        self.opt_kat = styled_option_menu(
            fi,
            values=["Semua", *KATEGORI_LIST],
            width=150,
            height=34,
            fg_color=Theme.BG_WARM_ALT,
            button_color=Theme.OLIVE,
            button_hover_color=Theme.OLIVE_HOVER,
            command=self._change_cat,
        )
        self.opt_kat.pack(side="left")

        self.prod_scroll = SmoothScrollFrame(left, fg_color=Theme.BG_CREAM)
        self.prod_scroll.grid(row=1, column=0, sticky="nsew")
        self.prod_scroll.bind("<Configure>", lambda _e: self._resize_debouncer.call(self._check_reflow), add="+")

    def _calc_cols(self) -> int:
        try:
            w = self.prod_scroll.winfo_width()
            if w <= 10:
                w = int(self.winfo_width() * 0.6)
        except Exception:
            w = 720
        if w < 560:
            return 2
        if w >= 980:
            return 4
        return 3

    def _check_reflow(self) -> None:
        new_cols = self._calc_cols()
        if new_cols != self._cols and self._products_cache:
            self._cols = new_cols
            self._draw_products_grid(self._products_cache)

    def _build_right_cart(self) -> None:
        right = Card(self, corner_radius=14)
        right.grid(row=1, column=1, sticky="nsew", padx=(6, 22), pady=(0, 12))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(right, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 4))
        ctk.CTkLabel(hdr, text="Keranjang Belanja", font=font_serif(15, "bold"), text_color=Theme.TEXT_PRIMARY).pack(side="left")
        outline_button(hdr, "Kosongkan", self._clear_cart, height=30).pack(side="right")

        self.cart_scroll = SmoothScrollFrame(right, fg_color=Theme.BG_CARD_SOFT, corner_radius=10)
        self.cart_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=4)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.grid(row=2, column=0, sticky="ew", padx=14, pady=(4, 12))
        form.grid_columnconfigure(1, weight=1)

        # Input pembayaran ringkas agar area keranjang tetap lega di layar pendek
        ctk.CTkLabel(form, text="Pelanggan", font=font_sans(10, "bold"), text_color=Theme.TEXT_SECONDARY).grid(row=0, column=0, sticky="w", pady=2)
        self.ent_cust = styled_entry(form, placeholder="Pelanggan Umum", height=30)
        self.ent_cust.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=2)

        ctk.CTkLabel(form, text="Diskon (Rp)", font=font_sans(10, "bold"), text_color=Theme.TEXT_SECONDARY).grid(row=1, column=0, sticky="w", pady=2)
        self.ent_diskon = styled_entry(form, placeholder="0", height=30)
        self.ent_diskon.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=2)
        self.ent_diskon.insert(0, "0")
        self.ent_diskon.bind("<KeyRelease>", lambda _e: self._recalc_totals())

        ctk.CTkLabel(form, text="Packing (Rp)", font=font_sans(10, "bold"), text_color=Theme.TEXT_SECONDARY).grid(row=2, column=0, sticky="w", pady=2)
        self.ent_packing = styled_entry(form, placeholder="0", height=30)
        self.ent_packing.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=2)
        self.ent_packing.insert(0, "0")
        self.ent_packing.bind("<KeyRelease>", lambda _e: self._recalc_totals())

        ctk.CTkLabel(form, text="Metode", font=font_sans(10, "bold"), text_color=Theme.TEXT_SECONDARY).grid(row=3, column=0, sticky="w", pady=2)
        self.opt_metode = styled_option_menu(
            form,
            values=["Tunai", "QRIS", "Transfer", "E-Wallet"],
            height=30,
            fg_color=Theme.BG_CARD_SOFT,
            button_color=Theme.TERRACOTTA,
            button_hover_color=Theme.TERRACOTTA_HOVER,
            command=lambda _v: self._recalc_totals(),
        )
        self.opt_metode.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=2)

        ctk.CTkLabel(form, text="Uang Bayar", font=font_sans(10, "bold"), text_color=Theme.TEXT_SECONDARY).grid(row=4, column=0, sticky="w", pady=2)
        self.ent_bayar = styled_entry(form, placeholder="Otomatis jika non-tunai", height=30)
        self.ent_bayar.grid(row=4, column=1, sticky="ew", padx=(8, 0), pady=2)
        self.ent_bayar.bind("<KeyRelease>", lambda _e: self._recalc_totals())

        ctk.CTkFrame(form, fg_color=Theme.BORDER, height=1).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 4))

        self.lbl_subtotal = ctk.CTkLabel(form, text="Subtotal: Rp 0", font=font_sans(10), text_color=Theme.TEXT_SECONDARY)
        self.lbl_subtotal.grid(row=6, column=0, columnspan=2, sticky="e")

        self.lbl_total = ctk.CTkLabel(form, text="Total: Rp 0", font=font_serif(19, "bold"), text_color=Theme.TERRACOTTA)
        self.lbl_total.grid(row=7, column=0, columnspan=2, sticky="e", pady=(1, 0))

        self.lbl_kembali = ctk.CTkLabel(form, text="Kembalian: Rp 0", font=font_sans(10, "bold"), text_color=Theme.OLIVE)
        self.lbl_kembali.grid(row=8, column=0, columnspan=2, sticky="e", pady=(0, 6))

        primary_button(form, "Proses Pembayaran & Struk PDF  →", self._checkout, height=38).grid(row=9, column=0, columnspan=2, sticky="ew")

    def refresh(self) -> None:
        self._render_products()
        self._render_cart()
        self._recalc_totals()

    def _change_cat(self, cat: str) -> None:
        self._kategori = cat
        self._render_products()

    def _render_products(self) -> None:
        prods = self._craft.list_products(kategori=self._kategori, search=self.ent_search.get())
        self._products_cache = prods
        self._cols = self._calc_cols()
        self._draw_products_grid(prods)

    def _draw_products_grid(self, prods: List[ProdukKerajinan]) -> None:
        for w in self.prod_scroll.winfo_children():
            w.destroy()

        for c in range(5):
            self.prod_scroll.grid_columnconfigure(c, weight=0, uniform="")
        for c in range(self._cols):
            self.prod_scroll.grid_columnconfigure(c, weight=1, uniform="posp")

        if not prods:
            empty = Card(self.prod_scroll, corner_radius=10)
            empty.grid(row=0, column=0, columnspan=self._cols, sticky="ew", padx=6, pady=24)
            ctk.CTkLabel(empty, text="Produk tidak ditemukan.", font=font_sans(11), text_color=Theme.TEXT_SECONDARY).pack(pady=30)
            self.after(40, self.prod_scroll.refresh_scrollregion)
            return

        for idx, p in enumerate(prods):
            r, c = divmod(idx, self._cols)
            card = Card(self.prod_scroll, corner_radius=10)
            card.grid(row=r, column=c, sticky="nsew", padx=5, pady=5)

            im = load_cover_ctk_image(Paths.product_image(p.gambar), (180, 108), radius=8)
            img_lbl = ctk.CTkLabel(card, text="", image=im)
            img_lbl.pack(padx=8, pady=(8, 4))

            name_lbl = ctk.CTkLabel(
                card,
                text=p.nama,
                font=font_sans(10, "bold"),
                text_color=Theme.TEXT_PRIMARY,
                wraplength=165,
                justify="center",
            )
            name_lbl.pack(padx=6)
            ctk.CTkLabel(card, text=format_rupiah(p.harga_jual), font=font_serif(12, "bold"), text_color=Theme.TERRACOTTA).pack(pady=(2, 0))
            stok_color = Theme.DANGER if p.stok == 0 else Theme.TEXT_MUTED
            ctk.CTkLabel(card, text=f"Stok: {p.stok}", font=font_sans(9), text_color=stok_color).pack(pady=(0, 4))

            ctk.CTkFrame(card, fg_color="transparent", height=1).pack(fill="both", expand=True)

            if p.stok > 0:
                bind_click_recursive(img_lbl, lambda prod=p: self._add_to_cart(prod))
                bind_click_recursive(name_lbl, lambda prod=p: self._add_to_cart(prod))
                olive_button(card, "+ Tambah", lambda prod=p: self._add_to_cart(prod), height=32).pack(fill="x", padx=8, pady=(0, 8))
            else:
                ctk.CTkButton(
                    card, text="Habis", height=32, corner_radius=8, state="disabled",
                    fg_color=Theme.BORDER, text_color=Theme.TEXT_MUTED, font=font_sans(10, "bold"),
                ).pack(fill="x", padx=8, pady=(0, 8))

        self.after(50, self.prod_scroll.refresh_scrollregion)

    def _add_to_cart(self, prod: ProdukKerajinan) -> None:
        if prod.id is None or prod.stok <= 0:
            return
        if prod.id in self._cart:
            if self._cart[prod.id].qty >= prod.stok:
                messagebox.showwarning("Stok Terbatas", f"Stok '{prod.nama}' hanya tersisa {prod.stok} pcs.")
                return
            self._cart[prod.id].qty += 1
        else:
            self._cart[prod.id] = ItemTransaksi(
                produk_id=prod.id,
                nama_produk=prod.nama,
                harga_satuan=prod.harga_jual,
                hpp_satuan=prod.hpp,
                qty=1,
            )
        self._render_cart()
        self._recalc_totals()

    def _change_qty(self, pid: int, delta: int) -> None:
        item = self._cart.get(pid)
        if not item:
            return
        prod = self._craft.get_product(pid)
        new_q = item.qty + delta
        if new_q <= 0:
            del self._cart[pid]
        elif prod and new_q > prod.stok:
            messagebox.showwarning("Stok Terbatas", f"Stok maksimum {prod.stok} pcs.")
            return
        else:
            item.qty = new_q
        self._render_cart()
        self._recalc_totals()

    def _clear_cart(self) -> None:
        self._cart.clear()
        self._render_cart()
        self._recalc_totals()

    def _render_cart(self) -> None:
        for w in self.cart_scroll.winfo_children():
            w.destroy()

        if not self._cart:
            ctk.CTkLabel(
                self.cart_scroll,
                text="Keranjang masih kosong.\nKlik produk atau '+ Tambah' di samping.",
                font=font_sans(11),
                text_color=Theme.TEXT_MUTED,
                justify="center",
            ).pack(pady=36)
            self.after(40, self.cart_scroll.refresh_scrollregion)
            return

        for pid, item in self._cart.items():
            row = ctk.CTkFrame(self.cart_scroll, fg_color=Theme.BG_CARD, corner_radius=8, border_width=1, border_color=Theme.BORDER)
            row.pack(fill="x", padx=6, pady=4)
            row.grid_columnconfigure(0, weight=1)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=0, sticky="w", padx=10, pady=6)
            ctk.CTkLabel(info, text=item.nama_produk, font=font_sans(10, "bold"), text_color=Theme.TEXT_PRIMARY, wraplength=150, justify="left").pack(anchor="w")
            ctk.CTkLabel(info, text=f"{format_rupiah(item.harga_satuan)} × {item.qty} = {format_rupiah(item.subtotal)}", font=font_sans(9), text_color=Theme.TERRACOTTA).pack(anchor="w")

            qty_box = ctk.CTkFrame(row, fg_color="transparent")
            qty_box.grid(row=0, column=1, padx=8)
            ctk.CTkButton(
                qty_box, text="−", width=30, height=30, corner_radius=6,
                fg_color=Theme.BG_WARM_ALT, hover_color=Theme.BORDER,
                text_color=Theme.TEXT_PRIMARY, font=font_sans(12, "bold"),
                cursor="hand2", command=lambda p=pid: self._change_qty(p, -1),
            ).pack(side="left")
            ctk.CTkLabel(qty_box, text=str(item.qty), width=26, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(side="left")
            ctk.CTkButton(
                qty_box, text="+", width=30, height=30, corner_radius=6,
                fg_color=Theme.OLIVE_SOFT, hover_color="#D7DEC9",
                text_color=Theme.OLIVE, font=font_sans(12, "bold"),
                cursor="hand2", command=lambda p=pid: self._change_qty(p, 1),
            ).pack(side="left")

        self.after(40, self.cart_scroll.refresh_scrollregion)

    def _safe_num(self, text: str) -> float:
        try:
            return parse_float(text or "0")
        except ValueError:
            return 0.0

    def _recalc_totals(self) -> float:
        sub = sum(i.subtotal for i in self._cart.values())
        disc = self._safe_num(self.ent_diskon.get())
        pack = self._safe_num(self.ent_packing.get())
        grand = max(0.0, sub - disc + pack)
        metode = self.opt_metode.get()
        bayar = self._safe_num(self.ent_bayar.get()) if metode == "Tunai" else grand
        kembali = max(0.0, bayar - grand) if metode == "Tunai" else 0.0

        self.lbl_subtotal.configure(text=f"Subtotal: {format_rupiah(sub)}")
        self.lbl_total.configure(text=f"Total: {format_rupiah(grand)}")
        self.lbl_kembali.configure(text=f"Kembalian: {format_rupiah(kembali)}" if metode == "Tunai" else f"Bayar penuh via {metode}")
        return grand

    def _checkout(self) -> None:
        if not self._cart:
            messagebox.showwarning("Keranjang Kosong", "Tambahkan minimal 1 produk sebelum checkout.")
            return
        try:
            disc = parse_float(self.ent_diskon.get() or "0", "Diskon")
            pack = parse_float(self.ent_packing.get() or "0", "Biaya Packing")
            metode = self.opt_metode.get()
            sub = sum(i.subtotal for i in self._cart.values())
            grand = max(0.0, sub - disc + pack)
            bayar = parse_float(self.ent_bayar.get(), "Uang Bayar") if (metode == "Tunai" and self.ent_bayar.get().strip()) else grand

            tx = Transaksi(
                nomor_nota=self._orders.generate_nomor_nota(),
                items=list(self._cart.values()),
                nama_pelanggan=self.ent_cust.get().strip() or "Pelanggan Umum",
                diskon=disc,
                biaya_packing=pack,
                metode_bayar=metode,
                nominal_bayar=bayar,
                kasir=self._user.nama_lengkap,
            )
            saved = self._orders.checkout_pos(tx)
            detail = self._orders.get_transaction_detail(saved.id or 0)
            pdf_path = ""
            if detail:
                pdf_path = ExportService.export_receipt_pdf(detail, self._craft.get_settings())
        except ValueError as err:
            messagebox.showerror("Gagal Checkout", str(err))
            return

        self._cart.clear()
        self.ent_cust.delete(0, "end")
        self.ent_diskon.delete(0, "end")
        self.ent_diskon.insert(0, "0")
        self.ent_packing.delete(0, "end")
        self.ent_packing.insert(0, "0")
        self.ent_bayar.delete(0, "end")
        self.refresh()
        if self._on_changed:
            self._on_changed()

        msg = f"Transaksi {saved.nomor_nota} berhasil disimpan!\nTotal: {format_rupiah(saved.grand_total)}"
        if saved.metode_bayar == "Tunai":
            msg += f"\nKembalian: {format_rupiah(saved.kembalian)}"
        if pdf_path:
            msg += f"\n\nStruk PDF tersimpan di:\n{os.path.basename(pdf_path)}\n(folder exports/)"
        messagebox.showinfo("Pembayaran Berhasil", msg)
