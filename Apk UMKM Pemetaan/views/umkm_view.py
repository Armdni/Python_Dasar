"""Halaman Manajemen Data UMKM (CRUD Lengkap, Pencarian Real-time & Filter)."""

from __future__ import annotations

from tkinter import messagebox
from typing import TYPE_CHECKING, Dict, Optional

import customtkinter as ctk

import config
from models.umkm import UMKM
from utils.validators import format_rupiah
from views.base_view import BaseView
from views.components.widgets import CardFrame, StyledTreeview, show_toast
from views.umkm_detail_modal import UMKMDetailModal
from views.umkm_form_modal import UMKMFormModal

if TYPE_CHECKING:
    from views.main_window import MainWindow


class UMKMView(BaseView):
    """Tabel manajemen data UMKM dengan ttk.Treeview super ringan & mulus di-scroll."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._items_map: Dict[str, UMKM] = {}
        self._search_after_id: Optional[str] = None

        c = self.theme.colors
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Toolbar Aksi
        self.toolbar = CardFrame(self, self.theme)
        self.toolbar.grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 10))
        self.toolbar.grid_columnconfigure(0, weight=1)

        search_wrap = ctk.CTkFrame(self.toolbar, fg_color="transparent")
        search_wrap.grid(row=0, column=0, sticky="ew", padx=14, pady=12)
        search_wrap.grid_columnconfigure(0, weight=1)

        self.ent_search = ctk.CTkEntry(
            search_wrap,
            placeholder_text="🔍 Cari nama usaha, pemilik, kode, alamat, atau kelurahan... (Ctrl+F)",
            height=38,
            corner_radius=10,
            font=(config.FONT_FAMILY, 12),
        )
        self.ent_search.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.ent_search.bind("<KeyRelease>", self._on_search_key)

        act_wrap = ctk.CTkFrame(self.toolbar, fg_color="transparent")
        act_wrap.grid(row=0, column=1, sticky="e", padx=14, pady=12)

        self.btn_add = ctk.CTkButton(
            act_wrap, text="➕ Tambah UMKM", height=36, corner_radius=8,
            font=(config.FONT_FAMILY, 11, "bold"),
            fg_color=c["primary"], hover_color=c["primary_hover"],
            command=self._open_add,
        )
        self.btn_add.pack(side="left", padx=3)
        self.btn_detail = ctk.CTkButton(
            act_wrap, text="👁 Detail", height=36, width=82, corner_radius=8,
            fg_color=c["accent"], hover_color=c["accent_hover"],
            command=self._open_detail,
        )
        self.btn_detail.pack(side="left", padx=3)
        self.btn_edit = ctk.CTkButton(
            act_wrap, text="✏ Edit", height=36, width=76, corner_radius=8,
            fg_color=c["warning"], hover_color="#D97706", text_color="#0F172A",
            command=self._open_edit,
        )
        self.btn_edit.pack(side="left", padx=3)
        self.btn_map = ctk.CTkButton(
            act_wrap, text="🗺 Peta", height=36, width=76, corner_radius=8,
            fg_color=c["info"], hover_color="#0284C7",
            command=self._focus_map,
        )
        self.btn_map.pack(side="left", padx=3)
        self.btn_delete = ctk.CTkButton(
            act_wrap, text="🗑 Hapus", height=36, width=82, corner_radius=8,
            fg_color=c["danger"], hover_color=c["danger_hover"],
            command=self._delete_selected,
        )
        self.btn_delete.pack(side="left", padx=(3, 0))

        # Bar Filter
        self.filter_card = CardFrame(self, self.theme)
        self.filter_card.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 10))
        f_inner = ctk.CTkFrame(self.filter_card, fg_color="transparent")
        f_inner.pack(fill="x", padx=14, pady=9)

        self.opt_kec = ctk.CTkOptionMenu(
            f_inner, values=["Semua Kecamatan"], width=165, height=32, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=lambda _v: self.refresh(),
        )
        self.opt_kec.pack(side="left", padx=(0, 6))

        self.opt_kat = ctk.CTkOptionMenu(
            f_inner, values=["Semua Kategori"], width=175, height=32, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=lambda _v: self.refresh(),
        )
        self.opt_kat.pack(side="left", padx=6)

        self.opt_skala = ctk.CTkOptionMenu(
            f_inner, values=["Semua Skala", *config.SKALA_USAHA_LIST], width=130, height=32, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=lambda _v: self.refresh(),
        )
        self.opt_skala.pack(side="left", padx=6)

        self.opt_status = ctk.CTkOptionMenu(
            f_inner, values=["Semua Status", *config.STATUS_USAHA_LIST], width=150, height=32, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=lambda _v: self.refresh(),
        )
        self.opt_status.pack(side="left", padx=6)

        ctk.CTkButton(
            f_inner, text="Reset Filter", width=92, height=32, corner_radius=8,
            fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"],
            command=self._reset_filters,
        ).pack(side="left", padx=6)

        self.count_lbl = ctk.CTkLabel(
            f_inner, text="Menampilkan 0 data", font=(config.FONT_FAMILY, 11, "bold"),
            text_color=c["text_muted"],
        )
        self.count_lbl.pack(side="right", padx=4)

        # Tabel Treeview
        self.table_card = CardFrame(self, self.theme)
        self.table_card.grid(row=2, column=0, sticky="nsew", padx=4, pady=(0, 6))
        self.table_card.grid_rowconfigure(0, weight=1)
        self.table_card.grid_columnconfigure(0, weight=1)

        self.table = StyledTreeview(
            self.table_card,
            self.theme,
            columns=[
                ("kode", "Kode", 76, "center"),
                ("nama", "Nama Usaha", 215, "w"),
                ("pemilik", "Pemilik", 145, "w"),
                ("kategori", "Kategori", 150, "w"),
                ("kecamatan", "Kecamatan", 130, "w"),
                ("skala", "Skala", 82, "center"),
                ("status", "Status", 120, "center"),
                ("omzet", "Omzet/Bulan", 125, "e"),
                ("karyawan", "Kary.", 60, "center"),
                ("hp", "No. HP", 125, "center"),
            ],
            height=16,
            on_double_click=self._open_detail,
        )
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self._apply_permissions()

    @property
    def page_title(self) -> str:
        return "Manajemen Data UMKM"

    @property
    def page_subtitle(self) -> str:
        return "Kelola seluruh data pelaku UMKM Kota Pematangsiantar • Klik judul kolom untuk mengurutkan"

    def focus_search(self) -> None:
        self.ent_search.focus_set()

    def _apply_permissions(self) -> None:
        can_create = self.app.auth_service.can("umkm:create")
        can_edit = self.app.auth_service.can("umkm:edit")
        can_delete = self.app.auth_service.can("umkm:delete")
        self.btn_add.configure(state="normal" if can_create else "disabled")
        self.btn_edit.configure(state="normal" if can_edit else "disabled")
        self.btn_delete.configure(state="normal" if can_delete else "disabled")

    def _on_search_key(self, _event=None) -> None:
        if self._search_after_id:
            self.after_cancel(self._search_after_id)
        self._search_after_id = self.after(180, self.refresh)

    def _reset_filters(self) -> None:
        self.ent_search.delete(0, "end")
        self.opt_kec.set("Semua Kecamatan")
        self.opt_kat.set("Semua Kategori")
        self.opt_skala.set("Semua Skala")
        self.opt_status.set("Semua Status")
        self.refresh()

    def _sync_dropdowns(self) -> None:
        kecs = ["Semua Kecamatan"] + [w.nama for w in self.app.wilayah_repo.get_all()]
        kats = ["Semua Kategori"] + [k.nama for k in self.app.kategori_repo.get_all()]
        cur_w = self.opt_kec.get()
        cur_k = self.opt_kat.get()
        self.opt_kec.configure(values=kecs)
        self.opt_kat.configure(values=kats)
        if cur_w not in kecs:
            self.opt_kec.set("Semua Kecamatan")
        if cur_k not in kats:
            self.opt_kat.set("Semua Kategori")

    def refresh(self) -> None:
        self._apply_permissions()
        self._sync_dropdowns()

        kec_id = None
        if self.opt_kec.get() != "Semua Kecamatan":
            w = self.app.wilayah_repo.get_by_name(self.opt_kec.get())
            kec_id = w.id if w else None

        kat_id = None
        if self.opt_kat.get() != "Semua Kategori":
            k = self.app.kategori_repo.get_by_name(self.opt_kat.get())
            kat_id = k.id if k else None

        skala = None if self.opt_skala.get() == "Semua Skala" else self.opt_skala.get()
        status = None if self.opt_status.get() == "Semua Status" else self.opt_status.get()

        items = self.app.umkm_repo.search(
            keyword=self.ent_search.get(),
            kategori_id=kat_id,
            kecamatan_id=kec_id,
            skala_usaha=skala,
            status=status,
            order_by="u.id DESC",
        )

        self._items_map.clear()
        rows = []
        for u in items:
            iid = str(u.id)
            self._items_map[iid] = u
            tag = "aktif" if u.status == "Aktif" else ("verifikasi" if u.status == "Perlu Verifikasi" else "nonaktif")
            rows.append((
                iid,
                (
                    u.kode, u.nama_usaha, u.nama_pemilik, u.kategori_nama,
                    u.kecamatan_nama, u.skala_usaha, u.status,
                    format_rupiah(u.omzet_bulanan), u.jumlah_karyawan, u.no_hp or "-",
                ),
                (tag,),
            ))
        self.table.set_rows(rows)
        total_all = self.app.umkm_repo.count_all()
        self.count_lbl.configure(text=f"Menampilkan {len(items)} dari {total_all} UMKM")

    def _get_selected(self) -> Optional[UMKM]:
        iid = self.table.get_selected_iid()
        if not iid or iid not in self._items_map:
            show_toast(self, "Pilih salah satu baris data UMKM terlebih dahulu.", kind="warning")
            return None
        return self._items_map[iid]

    def _open_add(self) -> None:
        UMKMFormModal(self, self.app, on_saved=self._on_saved)

    def _open_edit(self) -> None:
        target = self._get_selected()
        if target:
            UMKMFormModal(self, self.app, umkm=target, on_saved=self._on_saved)

    def _open_detail(self) -> None:
        target = self._get_selected()
        if target:
            UMKMDetailModal(self, self.app, target)

    def _focus_map(self) -> None:
        target = self._get_selected()
        if target:
            self.app.focus_umkm_on_map(target)

    def _on_saved(self, umkm: UMKM) -> None:
        self.refresh()
        show_toast(self, f"Data '{umkm.nama_usaha}' berhasil disimpan.", kind="success")

    def _delete_selected(self) -> None:
        target = self._get_selected()
        if not target or target.id is None:
            return
        ok = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Apakah Anda yakin ingin menghapus data UMKM:\n\n{target.display_summary()}?\n\nTindakan ini tidak dapat dibatalkan.",
            parent=self,
        )
        if not ok:
            return
        try:
            self.app.umkm_repo.delete(target.id)
            self.app.auth_service.log_action("DELETE", "Data UMKM", f"Menghapus {target.display_summary()}.")
            self.refresh()
            show_toast(self, f"Data '{target.nama_usaha}' telah dihapus.", kind="info")
        except Exception as exc:
            messagebox.showerror("Gagal Menghapus", str(exc), parent=self)

    def apply_theme(self) -> None:
        c = self.theme.colors
        self.toolbar.apply_theme()
        self.filter_card.apply_theme()
        self.table_card.apply_theme()
        self.table.apply_theme()
        self.count_lbl.configure(text_color=c["text_muted"])
        for opt in (self.opt_kec, self.opt_kat, self.opt_skala, self.opt_status):
            opt.configure(fg_color=c["surface_alt"], text_color=c["text"])
