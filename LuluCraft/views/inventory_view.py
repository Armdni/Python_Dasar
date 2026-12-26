"""Halaman Inventaris Bahan Baku & Mutasi Stok Produksi."""
from __future__ import annotations

from tkinter import messagebox, simpledialog, ttk
from typing import Callable, Optional

import customtkinter as ctk

from config.theme import Theme, font_sans, font_serif
from models.material import BahanBaku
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
    olive_button,
    outline_button,
    primary_button,
    styled_entry,
)


class InventoryView(ctk.CTkFrame):
    """Manajemen bahan mentah kerajinan (benang, wax, bunga kering, ring, pita) & log mutasi."""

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
        self._only_kritis = False
        self._materials_by_id: dict[int, BahanBaku] = {}
        self._search_debouncer = Debouncer(self, delay_ms=160)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=3)
        self.grid_rowconfigure(3, weight=1)

        SectionHeader(
            self,
            title="Inventaris Bahan Baku",
            subtitle="Pantau benang rajut, soy wax, essential oil, bunga kering, ring gantungan, dan kemasan",
            action_text="+ Tambah Bahan" if self._user.boleh_kelola_sistem() else "",
            action_cmd=self._open_add_modal if self._user.boleh_kelola_sistem() else None,
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(14, 8))

        self._build_toolbar()
        self._build_table()
        self._build_logs()
        self.refresh()

    def _build_toolbar(self) -> None:
        card = Card(self, corner_radius=10)
        card.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 8))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=8)

        self.ent_search = styled_entry(row, placeholder="Cari nama / kode / supplier...", width=220, height=34)
        self.ent_search.pack(side="left", padx=(0, 8))
        self.ent_search.bind("<KeyRelease>", lambda _e: self._search_debouncer.call(self.refresh))

        self.chk_kritis = ctk.CTkCheckBox(
            row,
            text="Hanya stok menipis",
            font=font_sans(11),
            text_color=Theme.TEXT_PRIMARY,
            fg_color=Theme.TERRACOTTA,
            hover_color=Theme.TERRACOTTA_HOVER,
            command=self._toggle_kritis,
        )
        self.chk_kritis.pack(side="left", padx=6)

        actions = ctk.CTkFrame(row, fg_color="transparent")
        actions.pack(side="right")
        olive_button(actions, "+ Stok Masuk", lambda: self._adjust("MASUK"), height=34).pack(side="left", padx=(0, 6))
        outline_button(actions, "− Stok Keluar", lambda: self._adjust("KELUAR"), height=34).pack(side="left", padx=(0, 6))
        if self._user.boleh_kelola_sistem():
            danger_button(actions, "Hapus", self._delete_selected, height=34).pack(side="left")

    def _build_table(self) -> None:
        wrap = Card(self, corner_radius=12)
        wrap.grid(row=2, column=0, sticky="nsew", padx=22, pady=(0, 8))
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        cols = ("kode", "nama", "kategori", "stok", "min", "harga", "nilai", "supplier", "status")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings", style="Lulu.Treeview", selectmode="browse")
        headers = [
            ("kode", "Kode", 76, 65, "center", False),
            ("nama", "Nama Bahan Baku", 220, 160, "w", True),
            ("kategori", "Kategori", 100, 80, "center", False),
            ("stok", "Stok", 90, 75, "center", False),
            ("min", "Min", 64, 52, "center", False),
            ("harga", "Harga/Satuan", 110, 90, "e", False),
            ("nilai", "Nilai Aset", 115, 95, "e", False),
            ("supplier", "Supplier", 150, 110, "w", True),
            ("status", "Status", 88, 76, "center", False),
        ]
        for key, label, width, minw, anchor, stretch in headers:
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, minwidth=minw, anchor=anchor, stretch=stretch)

        self.tree.tag_configure("kritis", background=Theme.WARNING_BG, foreground=Theme.TEXT_PRIMARY)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=(8, 0))

        sb_y = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview, style="Lulu.Vertical.TScrollbar")
        sb_x = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview, style="Lulu.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        sb_y.grid(row=0, column=1, sticky="ns", pady=(8, 0), padx=(0, 6))
        sb_x.grid(row=1, column=0, sticky="ew", padx=(8, 0), pady=(0, 6))

    def _build_logs(self) -> None:
        card = Card(self, corner_radius=12)
        card.grid(row=3, column=0, sticky="nsew", padx=22, pady=(0, 12))
        ctk.CTkLabel(card, text="Riwayat Mutasi Stok Terbaru", font=font_serif(13, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", padx=14, pady=(8, 4))
        self.log_box = ctk.CTkTextbox(card, height=92, fg_color=Theme.BG_CARD_SOFT, text_color=Theme.TEXT_PRIMARY, font=font_sans(10), corner_radius=8)
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.log_box.configure(state="disabled")

    def _toggle_kritis(self) -> None:
        self._only_kritis = bool(self.chk_kritis.get())
        self.refresh()

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        mats = self._craft.list_materials(search=self.ent_search.get(), only_kritis=self._only_kritis)
        self._materials_by_id = {m.id: m for m in mats if m.id is not None}

        for m in mats:
            status = "MENIPIS" if m.is_kritis else "AMAN"
            tags = ("kritis",) if m.is_kritis else ()
            self.tree.insert(
                "",
                "end",
                iid=str(m.id),
                values=(
                    m.kode, m.nama, m.kategori, f"{m.stok:g} {m.satuan}",
                    f"{m.stok_minimum:g}", format_rupiah(m.harga_satuan),
                    format_rupiah(m.nilai_aset), m.supplier or "-", status,
                ),
                tags=tags,
            )

        logs = self._craft.recent_material_logs(15)
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        if not logs:
            self.log_box.insert("end", "Belum ada aktivitas mutasi stok masuk/keluar.")
        else:
            for lg in logs:
                sign = "+" if lg["tipe"] == "MASUK" else "-"
                self.log_box.insert(
                    "end",
                    f"[{lg['tanggal'][:16]}]  {lg['tipe']:<6}  {sign}{lg['jumlah']:g} {lg['satuan']}  —  {lg['nama_bahan']}  ({lg['catatan'] or '-'})\n",
                )
        self.log_box.configure(state="disabled")

    def _selected_id(self) -> Optional[int]:
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Pilih Bahan", "Silakan klik salah satu baris bahan baku terlebih dahulu.")
            return None
        return int(sel[0])

    def _adjust(self, tipe: str) -> None:
        mid = self._selected_id()
        if mid is None:
            return
        mat = self._materials_by_id.get(mid)
        if not mat:
            return
        qty_str = simpledialog.askstring(
            f"Stok {tipe}",
            f"Bahan: {mat.nama}\nStok saat ini: {mat.stok:g} {mat.satuan}\n\nJumlah {tipe.lower()} ({mat.satuan}):",
            parent=self,
        )
        if not qty_str:
            return
        note = simpledialog.askstring("Catatan Mutasi", "Catatan singkat (mis. Restock supplier / Produksi boneka):", parent=self) or ""
        try:
            qty = parse_float(qty_str, "Jumlah", allow_zero=False)
            self._craft.adjust_material_stock(mid, tipe, qty, note)
        except ValueError as err:
            messagebox.showerror("Gagal Mutasi", str(err))
            return
        self.refresh()
        if self._on_changed:
            self._on_changed()

    def _delete_selected(self) -> None:
        mid = self._selected_id()
        if mid is None:
            return
        mat = self._materials_by_id.get(mid)
        if mat and messagebox.askyesno("Konfirmasi Hapus", f"Hapus bahan baku '{mat.nama}'?"):
            self._craft.delete_material(mid)
            self.refresh()
            if self._on_changed:
                self._on_changed()

    def _open_add_modal(self) -> None:
        win = make_modal(self, "Tambah Bahan Baku", width=480, height=540)
        body = SmoothScrollFrame(win, fg_color=Theme.BG_CREAM)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        ctk.CTkLabel(body, text="Tambah Bahan Baku Baru", font=font_serif(18, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 8))

        def fld(lbl: str, default: str = "", ph: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(body, text=lbl, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(5, 2))
            e = styled_entry(body, placeholder=ph, height=36)
            e.pack(fill="x")
            if default:
                e.insert(0, default)
            return e

        e_kode = fld("Kode Bahan *", "", "BB-011")
        e_nama = fld("Nama Bahan *", "", "Benang Katun Sage")
        e_kat = fld("Kategori", "Rajut", "Rajut / Aromaterapi / Perca / Kemasan")
        e_stok = fld("Stok Awal *", "10")
        e_sat = fld("Satuan *", "gulung", "gulung / kg / pcs / meter / ml")
        e_min = fld("Stok Minimum", "5")
        e_harga = fld("Harga per Satuan (Rp)", "15000")
        e_sup = fld("Supplier", "", "Nama toko / supplier")
        lbl_err = ctk.CTkLabel(body, text="", font=font_sans(11), text_color=Theme.DANGER)
        lbl_err.pack(anchor="w", pady=(6, 2))

        def do_save() -> None:
            try:
                b = BahanBaku(
                    kode=e_kode.get().strip(),
                    nama=e_nama.get().strip(),
                    kategori=e_kat.get().strip() or "Lainnya",
                    stok=parse_float(e_stok.get(), "Stok"),
                    satuan=e_sat.get().strip(),
                    stok_minimum=parse_float(e_min.get() or "5", "Stok minimum"),
                    harga_satuan=parse_float(e_harga.get() or "0", "Harga satuan"),
                    supplier=e_sup.get().strip(),
                )
                self._craft.save_material(b)
            except Exception as err:
                lbl_err.configure(text=f"• {err}")
                return
            win.destroy()
            self.refresh()
            if self._on_changed:
                self._on_changed()

        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", pady=(8, 4))
        primary_button(btns, "Simpan Bahan", do_save, height=38).pack(side="right", padx=(8, 0))
        outline_button(btns, "Batal", win.destroy, height=38).pack(side="right")
        win.after(60, body.refresh_scrollregion)
