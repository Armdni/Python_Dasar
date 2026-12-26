"""Halaman Data Pelanggan (CRM) dan Pengeluaran Operasional."""
from __future__ import annotations

from datetime import datetime
from tkinter import messagebox, ttk
from typing import Callable, Optional

import customtkinter as ctk

from config.theme import Theme, font_sans, font_serif
from models.customer import Pelanggan
from models.expense import Pengeluaran
from models.user import Pengguna
from services.craft_service import CraftService
from utils.formatters import format_rupiah, parse_float
from views.components import (
    Card,
    Debouncer,
    SectionHeader,
    SmoothScrollFrame,
    danger_button,
    make_modal,
    outline_button,
    primary_button,
    styled_entry,
    styled_option_menu,
)


class CustomersExpensesView(ctk.CTkFrame):
    """Dua tab rapi: pelanggan tetap/pembeli PO dan catatan biaya operasional toko."""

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
        self._search_debouncer = Debouncer(self, delay_ms=160)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        SectionHeader(
            self,
            title="Pelanggan & Pengeluaran Operasional",
            subtitle="Kelola database pelanggan tetap LuluCraft dan catat arus kas keluar harian",
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(14, 8))

        self.tabs = ctk.CTkTabview(
            self,
            fg_color=Theme.BG_CREAM,
            segmented_button_fg_color=Theme.BG_WARM_ALT,
            segmented_button_selected_color=Theme.TERRACOTTA,
            segmented_button_selected_hover_color=Theme.TERRACOTTA_HOVER,
            segmented_button_unselected_color=Theme.BG_WARM_ALT,
            text_color=Theme.TEXT_PRIMARY,
        )
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=22, pady=(0, 12))
        self.tab_cust = self.tabs.add("Data Pelanggan")
        self.tab_exp = self.tabs.add("Pengeluaran Operasional")

        self._build_customers_tab()
        self._build_expenses_tab()
        self.refresh()

    def _build_customers_tab(self) -> None:
        t = self.tab_cust
        t.grid_columnconfigure(0, weight=1)
        t.grid_rowconfigure(1, weight=1)

        bar = Card(t, corner_radius=10)
        bar.grid(row=0, column=0, sticky="ew", pady=(6, 8))
        row = ctk.CTkFrame(bar, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=8)

        self.ent_c_search = styled_entry(row, placeholder="Cari nama / nomor WA / alamat...", width=240, height=34)
        self.ent_c_search.pack(side="left")
        self.ent_c_search.bind("<KeyRelease>", lambda _e: self._search_debouncer.call(self._refresh_customers))

        acts = ctk.CTkFrame(row, fg_color="transparent")
        acts.pack(side="right")
        primary_button(acts, "+ Tambah Pelanggan", self._add_customer, height=34).pack(side="left", padx=(0, 6))
        if self._user.boleh_kelola_sistem():
            danger_button(acts, "Hapus", self._del_customer, height=34).pack(side="left")

        wrap = Card(t, corner_radius=12)
        wrap.grid(row=1, column=0, sticky="nsew")
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        self.tree_c = ttk.Treeview(wrap, columns=("nama", "telp", "alamat", "catatan"), show="headings", style="Lulu.Treeview", selectmode="browse")
        for key, lbl, w, minw, anc, stretch in [
            ("nama", "Nama Pelanggan", 200, 140, "w", True),
            ("telp", "Kontak / WA", 140, 110, "center", False),
            ("alamat", "Alamat", 260, 150, "w", True),
            ("catatan", "Catatan Preferensi", 240, 150, "w", True),
        ]:
            self.tree_c.heading(key, text=lbl)
            self.tree_c.column(key, width=w, minwidth=minw, anchor=anc, stretch=stretch)
        self.tree_c.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=(8, 0))
        sb_y = ttk.Scrollbar(wrap, orient="vertical", command=self.tree_c.yview, style="Lulu.Vertical.TScrollbar")
        sb_x = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree_c.xview, style="Lulu.Horizontal.TScrollbar")
        self.tree_c.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        sb_y.grid(row=0, column=1, sticky="ns", pady=(8, 0), padx=(0, 6))
        sb_x.grid(row=1, column=0, sticky="ew", padx=(8, 0), pady=(0, 6))

    def _build_expenses_tab(self) -> None:
        t = self.tab_exp
        t.grid_columnconfigure(0, weight=1)
        t.grid_rowconfigure(1, weight=1)

        bar = Card(t, corner_radius=10)
        bar.grid(row=0, column=0, sticky="ew", pady=(6, 8))
        row = ctk.CTkFrame(bar, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=8)

        self.lbl_exp_total = ctk.CTkLabel(row, text="Total Pengeluaran: Rp 0", font=font_serif(15, "bold"), text_color=Theme.TERRACOTTA)
        self.lbl_exp_total.pack(side="left")

        acts = ctk.CTkFrame(row, fg_color="transparent")
        acts.pack(side="right")
        primary_button(acts, "+ Catat Pengeluaran", self._add_expense, height=34).pack(side="left", padx=(0, 6))
        if self._user.boleh_kelola_sistem():
            danger_button(acts, "Hapus", self._del_expense, height=34).pack(side="left")

        wrap = Card(t, corner_radius=12)
        wrap.grid(row=1, column=0, sticky="nsew")
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        self.tree_e = ttk.Treeview(wrap, columns=("tanggal", "kategori", "deskripsi", "nominal"), show="headings", style="Lulu.Treeview", selectmode="browse")
        for key, lbl, w, minw, anc, stretch in [
            ("tanggal", "Tanggal", 115, 95, "center", False),
            ("kategori", "Kategori", 130, 100, "center", False),
            ("deskripsi", "Deskripsi Pengeluaran", 400, 200, "w", True),
            ("nominal", "Nominal", 150, 110, "e", False),
        ]:
            self.tree_e.heading(key, text=lbl)
            self.tree_e.column(key, width=w, minwidth=minw, anchor=anc, stretch=stretch)
        self.tree_e.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=(8, 0))
        sb_y = ttk.Scrollbar(wrap, orient="vertical", command=self.tree_e.yview, style="Lulu.Vertical.TScrollbar")
        sb_x = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree_e.xview, style="Lulu.Horizontal.TScrollbar")
        self.tree_e.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        sb_y.grid(row=0, column=1, sticky="ns", pady=(8, 0), padx=(0, 6))
        sb_x.grid(row=1, column=0, sticky="ew", padx=(8, 0), pady=(0, 6))

    def refresh(self) -> None:
        self._refresh_customers()
        self._refresh_expenses()

    def _refresh_customers(self) -> None:
        for i in self.tree_c.get_children():
            self.tree_c.delete(i)
        for c in self._craft.list_customers(self.ent_c_search.get()):
            self.tree_c.insert("", "end", iid=str(c.id), values=(c.nama, c.telepon or "-", c.alamat or "-", c.catatan or "-"))

    def _refresh_expenses(self) -> None:
        for i in self.tree_e.get_children():
            self.tree_e.delete(i)
        exps = self._craft.list_expenses()
        total = 0.0
        for e in exps:
            total += e.nominal
            self.tree_e.insert("", "end", iid=str(e.id), values=(e.tanggal, e.kategori, e.deskripsi, format_rupiah(e.nominal)))
        self.lbl_exp_total.configure(text=f"Total Pengeluaran: {format_rupiah(total)}")

    def _add_customer(self) -> None:
        win = make_modal(self, "Tambah Pelanggan", width=440, height=430)
        body = SmoothScrollFrame(win, fg_color=Theme.BG_CREAM)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        def fld(lbl: str, ph: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(body, text=lbl, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
            e = styled_entry(body, placeholder=ph, height=36)
            e.pack(fill="x")
            return e

        e_nama = fld("Nama Pelanggan *", "contoh: Dewi Lestari")
        e_telp = fld("Telepon / WhatsApp", "0812-xxxx-xxxx")
        e_almt = fld("Alamat", "Kota / Jalan")
        e_note = fld("Catatan Preferensi", "Suka warna olive / langganan hampers")
        lbl_err = ctk.CTkLabel(body, text="", font=font_sans(10), text_color=Theme.DANGER)
        lbl_err.pack(anchor="w", pady=(6, 2))

        def save() -> None:
            try:
                self._craft.save_customer(Pelanggan(e_nama.get(), e_telp.get(), e_almt.get(), e_note.get()))
            except Exception as err:
                lbl_err.configure(text=f"• {err}")
                return
            win.destroy()
            self._refresh_customers()

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", pady=(10, 4))
        primary_button(row, "Simpan", save, height=38).pack(side="right", padx=(8, 0))
        outline_button(row, "Batal", win.destroy, height=38).pack(side="right")

    def _del_customer(self) -> None:
        sel = self.tree_c.selection()
        if not sel:
            return
        if messagebox.askyesno("Konfirmasi Hapus", "Hapus data pelanggan terpilih?"):
            self._craft.delete_customer(int(sel[0]))
            self._refresh_customers()

    def _add_expense(self) -> None:
        win = make_modal(self, "Catat Pengeluaran", width=440, height=430)
        body = SmoothScrollFrame(win, fg_color=Theme.BG_CREAM)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        ctk.CTkLabel(body, text="Tanggal (YYYY-MM-DD)", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(4, 2))
        e_tgl = styled_entry(body, height=36)
        e_tgl.insert(0, datetime.now().strftime("%Y-%m-%d"))
        e_tgl.pack(fill="x")

        ctk.CTkLabel(body, text="Kategori", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
        opt_k = styled_option_menu(
            body,
            values=["Bahan Baku", "Kemasan", "Operasional", "Promosi", "Ongkir", "Lainnya"],
            height=36,
            fg_color=Theme.BG_CARD,
            button_color=Theme.OLIVE,
        )
        opt_k.pack(fill="x")

        ctk.CTkLabel(body, text="Deskripsi *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
        e_desc = styled_entry(body, placeholder="contoh: Beli pita linen & stiker logo", height=36)
        e_desc.pack(fill="x")

        ctk.CTkLabel(body, text="Nominal (Rp) *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
        e_nom = styled_entry(body, placeholder="85000", height=36)
        e_nom.pack(fill="x")

        lbl_err = ctk.CTkLabel(body, text="", font=font_sans(10), text_color=Theme.DANGER)
        lbl_err.pack(anchor="w", pady=(6, 2))

        def save() -> None:
            try:
                exp = Pengeluaran(
                    tanggal=e_tgl.get().strip(),
                    kategori=opt_k.get(),
                    deskripsi=e_desc.get().strip(),
                    nominal=parse_float(e_nom.get(), "Nominal", allow_zero=False),
                )
                self._craft.add_expense(exp)
            except Exception as err:
                lbl_err.configure(text=f"• {err}")
                return
            win.destroy()
            self._refresh_expenses()
            if self._on_changed:
                self._on_changed()

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", pady=(10, 4))
        primary_button(row, "Simpan", save, height=38).pack(side="right", padx=(8, 0))
        outline_button(row, "Batal", win.destroy, height=38).pack(side="right")

    def _del_expense(self) -> None:
        sel = self.tree_e.selection()
        if not sel:
            return
        if messagebox.askyesno("Konfirmasi Hapus", "Hapus catatan pengeluaran terpilih?"):
            self._craft.delete_expense(int(sel[0]))
            self._refresh_expenses()
            if self._on_changed:
                self._on_changed()
