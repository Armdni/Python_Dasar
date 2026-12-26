"""Halaman Katalog Produk & Varian LuluCraft (Grid Responsif + Scroll Lancar + CRUD OOP)."""
from __future__ import annotations

import os
from tkinter import filedialog, messagebox
from typing import Callable, List, Optional

import customtkinter as ctk

from config.theme import Paths, Theme, font_sans, font_serif
from models.product import KATEGORI_LIST, ProdukKerajinan, buat_produk_dari_dict
from models.user import Pengguna
from services.craft_service import CraftService
from utils.formatters import format_rupiah, parse_float, parse_int
from utils.image_helper import load_cover_ctk_image
from views.components import (
    Card,
    Debouncer,
    PillBadge,
    SectionHeader,
    SmoothScrollFrame,
    danger_button,
    make_modal,
    outline_button,
    primary_button,
    styled_entry,
    styled_option_menu,
)


class CatalogView(ctk.CTkFrame):
    """Katalog lengkap produk kerajinan tangan dengan grid adaptif, filter kategori, & pencarian debounced."""

    def __init__(
        self,
        master,
        craft_service: CraftService,
        user: Pengguna,
        on_data_changed: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._craft = craft_service
        self._user = user
        self._on_changed = on_data_changed
        self._kategori = "Semua"
        self._cols = 4
        self._products_cache: List[ProdukKerajinan] = []
        self._search_debouncer = Debouncer(self, delay_ms=160)
        self._resize_debouncer = Debouncer(self, delay_ms=150)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_filter_bar()

        self.scroll = SmoothScrollFrame(self, fg_color=Theme.BG_CREAM, corner_radius=0)
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=16, pady=(4, 12))
        self.scroll.bind("<Configure>", self._on_grid_resize, add="+")

        self.refresh()

    def refresh_scrollregion(self) -> None:
        self.scroll.refresh_scrollregion()

    def set_category(self, kategori: str) -> None:
        self._kategori = kategori if kategori in ("Semua", *KATEGORI_LIST) else "Semua"
        self._update_cat_buttons()
        self.refresh(scroll_top=True)

    def _build_header(self) -> None:
        hdr = SectionHeader(
            self,
            title="Katalog Produk & Varian",
            subtitle="Kelola koleksi rajut, lilin aromaterapi, bunga kering, aksesori, dan paket hampers LuluCraft",
            action_text="+ Tambah Produk" if self._user.boleh_kelola_sistem() else "",
            action_cmd=self._open_add_modal if self._user.boleh_kelola_sistem() else None,
        )
        hdr.grid(row=0, column=0, sticky="ew", padx=22, pady=(14, 8))

    def _build_filter_bar(self) -> None:
        bar = Card(self, corner_radius=12)
        bar.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 8))

        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.pack(fill="x", padx=12, pady=8)
        inner.grid_columnconfigure(0, weight=1)

        cats_frame = ctk.CTkFrame(inner, fg_color="transparent")
        cats_frame.grid(row=0, column=0, sticky="w")

        self._cat_btns: dict[str, ctk.CTkButton] = {}
        for cat in ["Semua", *KATEGORI_LIST]:
            btn = ctk.CTkButton(
                cats_frame,
                text=f" {cat} ",
                height=34,
                corner_radius=8,
                width=0,
                font=font_sans(11, "bold"),
                cursor="hand2",
                command=lambda c=cat: self.set_category(c),
            )
            btn.pack(side="left", padx=(0, 5))
            self._cat_btns[cat] = btn

        search_wrap = ctk.CTkFrame(inner, fg_color="transparent")
        search_wrap.grid(row=0, column=1, sticky="e", padx=(10, 0))

        self.ent_search = styled_entry(search_wrap, placeholder="Cari nama, kode, varian...", width=210, height=34)
        self.ent_search.pack(side="left")
        self.ent_search.bind("<KeyRelease>", lambda _e: self._search_debouncer.call(lambda: self.refresh(scroll_top=True)))

        ctk.CTkButton(
            search_wrap,
            text="×",
            width=30,
            height=34,
            corner_radius=8,
            fg_color=Theme.BG_WARM_ALT,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT_SECONDARY,
            font=font_sans(13, "bold"),
            cursor="hand2",
            command=self._clear_search,
        ).pack(side="left", padx=(4, 0))

        self._update_cat_buttons()

    def _clear_search(self) -> None:
        self.ent_search.delete(0, "end")
        self.refresh(scroll_top=True)

    def _update_cat_buttons(self) -> None:
        for cat, btn in self._cat_btns.items():
            if cat == self._kategori:
                btn.configure(fg_color=Theme.TERRACOTTA, hover_color=Theme.TERRACOTTA_HOVER, text_color="#FFFFFF")
            else:
                btn.configure(fg_color=Theme.BG_WARM_ALT, hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY)

    def _calc_cols(self) -> int:
        try:
            w = self.scroll.winfo_width()
            if w <= 10:
                w = self.winfo_width() - 40
        except Exception:
            w = 1180
        if w < 1040:
            return 3
        if w >= 1520:
            return 5
        return 4

    def _on_grid_resize(self, _event=None) -> None:
        self._resize_debouncer.call(self._check_reflow)

    def _check_reflow(self) -> None:
        new_cols = self._calc_cols()
        if new_cols != self._cols and self._products_cache:
            self._cols = new_cols
            self._render_grid(self._products_cache, scroll_top=False)

    def refresh(self, scroll_top: bool = False) -> None:
        self._cols = self._calc_cols()
        products = self._craft.list_products(kategori=self._kategori, search=self.ent_search.get())
        self._products_cache = products
        self._render_grid(products, scroll_top=scroll_top)

    def _render_grid(self, products: List[ProdukKerajinan], scroll_top: bool = False) -> None:
        for w in self.scroll.winfo_children():
            w.destroy()

        # Reset konfigurasi kolom sebelumnya
        for c in range(6):
            self.scroll.grid_columnconfigure(c, weight=0, uniform="")
        for c in range(self._cols):
            self.scroll.grid_columnconfigure(c, weight=1, uniform="catgrid")

        if not products:
            empty = Card(self.scroll, corner_radius=12)
            empty.grid(row=0, column=0, columnspan=self._cols, sticky="ew", padx=6, pady=24)
            ctk.CTkLabel(
                empty,
                text="Belum ada produk yang cocok dengan filter pencarian.",
                font=font_sans(12),
                text_color=Theme.TEXT_SECONDARY,
            ).pack(pady=36)
            self.after(40, self.scroll.refresh_scrollregion)
            return

        for idx, prod in enumerate(products):
            r = idx // self._cols
            c = idx % self._cols
            self._render_product_card(prod, r, c)

        if scroll_top:
            self.scroll.scroll_to_top()
        self.after(50, self.scroll.refresh_scrollregion)

    def _render_product_card(self, prod: ProdukKerajinan, row: int, col: int) -> None:
        card = Card(self.scroll, corner_radius=12)
        card.grid(row=row, column=col, sticky="nsew", padx=6, pady=7)

        img_frame = ctk.CTkFrame(card, fg_color=Theme.BG_WARM_ALT, corner_radius=10, height=162)
        img_frame.pack(fill="x", padx=10, pady=(10, 8))
        img_frame.pack_propagate(False)

        im = load_cover_ctk_image(Paths.product_image(prod.gambar), (240, 162), radius=9)
        ctk.CTkLabel(img_frame, text="", image=im).place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)

        if prod.badge:
            bg = Theme.TERRACOTTA if prod.badge == "BESTSELLER" else (Theme.OLIVE if prod.badge == "NEW" else Theme.GOLD)
            PillBadge(img_frame, prod.badge, bg_color=bg).place(x=8, y=8)

        po_bg = Theme.OLIVE_SOFT if prod.tipe_stok == "Ready" else Theme.WARNING_BG
        po_fg = Theme.OLIVE if prod.tipe_stok == "Ready" else Theme.WARNING
        PillBadge(img_frame, prod.tipe_stok.upper(), bg_color=po_bg, text_color=po_fg).place(relx=1.0, x=-8, y=8, anchor="ne")

        ctk.CTkLabel(card, text=prod.kode, font=font_sans(9, "bold"), text_color=Theme.TEXT_MUTED, anchor="w").pack(fill="x", padx=12)
        ctk.CTkLabel(
            card,
            text=prod.nama,
            font=font_serif(13, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            wraplength=210,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=12, pady=(1, 2))

        # POLYMORPHISM: info_spesifikasi() berbeda tiap subclass produk
        ctk.CTkLabel(
            card,
            text=prod.info_spesifikasi(),
            font=font_sans(10),
            text_color=Theme.TEXT_SECONDARY,
            wraplength=210,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=12)

        if prod.varian:
            ctk.CTkLabel(
                card,
                text=f"Varian: {prod.varian}",
                font=font_sans(9),
                text_color=Theme.TEXT_MUTED,
                wraplength=210,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=12, pady=(2, 6))

        # Spacer agar harga & tombol selalu sejajar di bagian bawah kartu
        ctk.CTkFrame(card, fg_color="transparent", height=1).pack(fill="both", expand=True)

        price_row = ctk.CTkFrame(card, fg_color="transparent")
        price_row.pack(fill="x", padx=12, pady=(2, 6))
        ctk.CTkLabel(
            price_row,
            text=format_rupiah(prod.harga_jual),
            font=font_serif(14, "bold"),
            text_color=Theme.TERRACOTTA,
        ).pack(side="left")

        stok_col = Theme.DANGER if prod.is_stok_menipis else Theme.OLIVE
        ctk.CTkLabel(
            price_row,
            text=f"Stok: {prod.stok} pcs",
            font=font_sans(10, "bold"),
            text_color=stok_col,
        ).pack(side="right")

        meta_row = ctk.CTkFrame(card, fg_color=Theme.BG_CARD_SOFT, corner_radius=6)
        meta_row.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkLabel(
            meta_row,
            text=f"HPP {format_rupiah(prod.hpp)}  •  Margin {prod.margin_persen:.0f}%",
            font=font_sans(9, "bold"),
            text_color=Theme.TEXT_SECONDARY,
        ).pack(pady=4)

        if self._user.boleh_kelola_sistem():
            btn_row = ctk.CTkFrame(card, fg_color="transparent")
            btn_row.pack(fill="x", padx=12, pady=(0, 11))
            btn_row.grid_columnconfigure(0, weight=1)
            btn_row.grid_columnconfigure(1, weight=1)
            outline_button(btn_row, "Edit", lambda p=prod: self._open_edit_modal(p), height=32).grid(row=0, column=0, sticky="ew", padx=(0, 4))
            danger_button(btn_row, "Hapus", lambda p=prod: self._delete_product(p), height=32).grid(row=0, column=1, sticky="ew", padx=(4, 0))
        else:
            ctk.CTkFrame(card, fg_color="transparent", height=8).pack()

    def _delete_product(self, prod: ProdukKerajinan) -> None:
        if prod.id is None:
            return
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus produk '{prod.nama}' dari katalog?"):
            self._craft.delete_product(prod.id)
            self.refresh()
            if self._on_changed:
                self._on_changed()

    def _open_add_modal(self) -> None:
        self._open_product_modal(None)

    def _open_edit_modal(self, prod: ProdukKerajinan) -> None:
        self._open_product_modal(prod)

    def _open_product_modal(self, prod: Optional[ProdukKerajinan]) -> None:
        is_edit = prod is not None
        win = make_modal(self, "Edit Produk" if is_edit else "Tambah Produk Baru", width=540, height=640)

        body = SmoothScrollFrame(win, fg_color=Theme.BG_CREAM)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        ctk.CTkLabel(
            body,
            text="Ubah Informasi Produk" if is_edit else "Tambah Koleksi Kerajinan Baru",
            font=font_serif(18, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 10))

        def field(label: str, default: str = "", placeholder: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(body, text=label, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
            e = styled_entry(body, placeholder=placeholder, width=440, height=36)
            e.pack(fill="x")
            if default:
                e.insert(0, default)
            return e

        e_kode = field("Kode Produk *", prod.kode if prod else "", "contoh: LC-RJ05")
        e_nama = field("Nama Produk *", prod.nama if prod else "", "contoh: Syal Rajut Hangat")

        row_kat = ctk.CTkFrame(body, fg_color="transparent")
        row_kat.pack(fill="x", pady=(6, 0))
        row_kat.grid_columnconfigure(0, weight=1)
        row_kat.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row_kat, text="Kategori *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row_kat, text="Tipe Ketersediaan", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=1, sticky="w", padx=(10, 0))

        opt_kat = styled_option_menu(
            row_kat,
            values=KATEGORI_LIST,
            height=36,
            fg_color=Theme.BG_CARD,
            button_color=Theme.OLIVE,
            button_hover_color=Theme.OLIVE_HOVER,
        )
        opt_kat.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        opt_kat.set(prod.kategori if prod else "Rajut")

        opt_tipe = styled_option_menu(
            row_kat,
            values=["Ready", "PO"],
            height=36,
            fg_color=Theme.BG_CARD,
            button_color=Theme.TERRACOTTA,
            button_hover_color=Theme.TERRACOTTA_HOVER,
        )
        opt_tipe.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(2, 0))
        opt_tipe.set(prod.tipe_stok if prod else "Ready")

        row_num = ctk.CTkFrame(body, fg_color="transparent")
        row_num.pack(fill="x", pady=(6, 0))
        for i in range(2):
            row_num.grid_columnconfigure(i, weight=1)

        ctk.CTkLabel(row_num, text="Harga Jual (Rp) *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row_num, text="HPP / Modal (Rp)", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=1, sticky="w", padx=(10, 0))
        e_harga = styled_entry(row_num, "75000", height=36)
        e_harga.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        e_hpp = styled_entry(row_num, "35000", height=36)
        e_hpp.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(2, 0))
        if prod:
            e_harga.insert(0, str(int(prod.harga_jual)))
            e_hpp.insert(0, str(int(prod.hpp)))

        row_st = ctk.CTkFrame(body, fg_color="transparent")
        row_st.pack(fill="x", pady=(6, 0))
        for i in range(3):
            row_st.grid_columnconfigure(i, weight=1)
        ctk.CTkLabel(row_st, text="Stok *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row_st, text="Stok Min", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=1, sticky="w", padx=6)
        ctk.CTkLabel(row_st, text="Est. Hari", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=2, sticky="w")
        e_stok = styled_entry(row_st, "10", height=36)
        e_stok.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        e_min = styled_entry(row_st, "3", height=36)
        e_min.grid(row=1, column=1, sticky="ew", padx=6, pady=(2, 0))
        e_est = styled_entry(row_st, "2", height=36)
        e_est.grid(row=1, column=2, sticky="ew", pady=(2, 0))
        e_stok.insert(0, str(prod.stok if prod else 10))
        e_min.insert(0, str(prod.stok_minimum if prod else 3))
        e_est.insert(0, str(prod.estimasi_hari if prod else 2))

        e_varian = field("Varian (pisahkan koma)", prod.varian if prod else "", "Cream, Olive, Mocha")
        e_khusus = field("Atribut Khusus (Bahan / Aroma / Isi Hampers)", prod.atribut_khusus if prod else "", "Milk Cotton 5ply / Aroma Vanilla")
        e_badge = field("Label Badge (opsional: BESTSELLER / NEW / LIMITED)", prod.badge if prod else "", "NEW")
        e_desk = field("Deskripsi Singkat", prod.deskripsi if prod else "", "Ceritakan keunikan kerajinan ini")

        img_var = {"path": prod.gambar if prod else "boneka_rajut.png"}
        ctk.CTkLabel(body, text="Gambar Produk", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(8, 2))
        img_row = ctk.CTkFrame(body, fg_color="transparent")
        img_row.pack(fill="x")
        lbl_img = ctk.CTkLabel(img_row, text=os.path.basename(img_var["path"]), font=font_sans(10), text_color=Theme.TEXT_SECONDARY)
        lbl_img.pack(side="left")

        def choose_img() -> None:
            p = filedialog.askopenfilename(title="Pilih Gambar Produk", parent=win, filetypes=[("Image", "*.png *.jpg *.jpeg")])
            if p:
                img_var["path"] = p
                lbl_img.configure(text=os.path.basename(p))

        outline_button(img_row, "Pilih File Gambar", choose_img, height=32).pack(side="right")

        lbl_err = ctk.CTkLabel(body, text="", font=font_sans(11), text_color=Theme.DANGER)
        lbl_err.pack(anchor="w", pady=(8, 2))

        def do_save() -> None:
            try:
                data = {
                    "id": prod.id if prod else None,
                    "kode": e_kode.get().strip(),
                    "nama": e_nama.get().strip(),
                    "kategori": opt_kat.get(),
                    "harga_jual": parse_float(e_harga.get(), "Harga jual", allow_zero=False),
                    "hpp": parse_float(e_hpp.get() or "0", "HPP"),
                    "stok": parse_int(e_stok.get(), "Stok"),
                    "stok_minimum": parse_int(e_min.get() or "3", "Stok minimum"),
                    "estimasi_hari": parse_int(e_est.get() or "1", "Estimasi hari"),
                    "tipe_stok": opt_tipe.get(),
                    "varian": e_varian.get().strip(),
                    "atribut_khusus": e_khusus.get().strip(),
                    "badge": e_badge.get().strip().upper(),
                    "deskripsi": e_desk.get().strip(),
                    "gambar": img_var["path"],
                }
                obj = buat_produk_dari_dict(data)
                self._craft.save_product(obj)
            except Exception as err:
                lbl_err.configure(text=f"• {err}")
                return
            win.destroy()
            self.refresh()
            if self._on_changed:
                self._on_changed()

        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", pady=(10, 8))
        primary_button(btns, "Simpan Produk", do_save, height=40).pack(side="right", padx=(8, 0))
        outline_button(btns, "Batal", win.destroy, height=40).pack(side="right")
        win.after(60, body.refresh_scrollregion)
