"""Halaman Data UMKM: pencarian, filter, tabel berpaginasi, dan CRUD."""

from __future__ import annotations

import math
from pathlib import Path
from tkinter import filedialog
from typing import Any, Optional

import customtkinter as ctk

from .. import config
from ..models import Umkm
from ..services import ValidationError
from ..theme import C, font
from ..utils import (export_umkm_csv, format_angka, format_rupiah_ringkas,
                     timestamp_nama, truncate)
from .components import (make_avatar, make_card, make_pill, skala_pill,
                         status_pill)
from .dialogs import ConfirmDialog, UmkmDetailDialog, UmkmFormDialog


class UmkmPage(ctk.CTkScrollableFrame):
    """Tabel data UMKM dengan filter, paginasi, dan aksi kelola data."""

    PAGE_SIZE = 8

    def __init__(self, master: Any, app: Any, search: str = "",
                 kecamatan_id: Optional[int] = None, kategori_id: Optional[int] = None,
                 skala: Optional[str] = None) -> None:
        super().__init__(
            master, fg_color=C["page_bg"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        self.app = app
        self.ctx = app.ctx
        self.can_edit = app.can_edit
        self.kecamatan_id = int(kecamatan_id) if kecamatan_id else None
        self.kategori_id = int(kategori_id) if kategori_id else None
        self.skala = skala if skala in config.SKALA_USAHA else None
        self.search = search or ""
        self.page = 1
        self.total = 0
        self.total_pages = 1

        self.kecamatan_list = self.ctx.wilayah_repo.list_kecamatan()
        self.kategori_list = self.ctx.kategori_repo.list_all(with_count=True)
        self._kec_map = {k.nama: k.id for k in self.kecamatan_list}
        self._kat_map = {k.nama: k.id for k in self.kategori_list}

        self._build()
        self._reload_table()

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        self._build_toolbar()
        self._build_list_header()
        self._build_table()

    def _build_toolbar(self) -> None:
        card = make_card(self)
        card.pack(fill="x")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=14)
        inner.grid_columnconfigure(0, weight=1)

        self.e_search = ctk.CTkEntry(
            inner, height=38, corner_radius=10, placeholder_text="Cari nama usaha, pemilik, alamat...",
            fg_color=C["card_alt"], border_width=1, border_color=C["border_strong"],
            text_color=C["navy"], placeholder_text_color=C["muted_light"], font=font(11),
        )
        self.e_search.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.e_search.bind("<Return>", lambda _e: self._apply_search())

        kec_name = next((k.nama for k in self.kecamatan_list if k.id == self.kecamatan_id),
                        "Semua Kecamatan")
        self.var_kec = ctk.StringVar(value=kec_name)
        ctk.CTkOptionMenu(
            inner, variable=self.var_kec, values=["Semua Kecamatan"] + [k.nama for k in self.kecamatan_list],
            width=168, height=38, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(11), dropdown_font=font(11),
            dynamic_resizing=False, command=lambda _v: self._apply_filters(),
        ).grid(row=0, column=1, padx=(0, 8))

        kat_name = next((k.nama for k in self.kategori_list if k.id == self.kategori_id),
                        "Semua Kategori")
        self.var_kat = ctk.StringVar(value=kat_name)
        ctk.CTkOptionMenu(
            inner, variable=self.var_kat, values=["Semua Kategori"] + [k.nama for k in self.kategori_list],
            width=150, height=38, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(11), dropdown_font=font(11),
            dynamic_resizing=False, command=lambda _v: self._apply_filters(),
        ).grid(row=0, column=2, padx=(0, 8))

        self.var_skala = ctk.StringVar(value=self.skala or "Semua Skala")
        ctk.CTkOptionMenu(
            inner, variable=self.var_skala, values=["Semua Skala"] + list(config.SKALA_USAHA),
            width=118, height=38, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(11), dropdown_font=font(11),
            dynamic_resizing=False, command=lambda _v: self._apply_filters(),
        ).grid(row=0, column=3, padx=(0, 8))

        ctk.CTkButton(
            inner, text="Cari", width=68, height=38, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(11, "bold"), command=self._apply_search,
        ).grid(row=0, column=4, padx=(0, 6))

        ctk.CTkButton(
            inner, text="Reset", width=62, height=38, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(11, "bold"), command=self._reset_filters,
        ).grid(row=0, column=5)

    def _build_list_header(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 8))
        left = ctk.CTkFrame(row, fg_color="transparent")
        left.pack(side="left")
        ctk.CTkLabel(left, text="Daftar UMKM", font=font(15, "bold"),
                     text_color=C["navy"]).pack(side="left")
        self.lbl_jumlah = make_pill(left, "0 UMKM", C["primary_soft"], C["primary_dark"],
                                    font_size=9, min_width=86)
        self.lbl_jumlah.pack(side="left", padx=(10, 0))

        right = ctk.CTkFrame(row, fg_color="transparent")
        right.pack(side="right")
        if self.can_edit:
            ctk.CTkButton(
                right, text="+  Tambah UMKM", width=142, height=36, corner_radius=10,
                fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
                font=font(11, "bold"), command=self._add,
            ).pack(side="right")
        ctk.CTkButton(
            right, text="Ekspor CSV", width=100, height=36, corner_radius=10,
            fg_color=C["card"], hover_color=C["primary_soft"], text_color=C["navy"],
            border_width=1, border_color=C["border_strong"], font=font(11, "bold"),
            command=self._export_csv,
        ).pack(side="right", padx=(0, 8))

    def _setup_columns(self, frame: Any) -> None:
        frame.grid_columnconfigure(0, weight=4, minsize=210)
        frame.grid_columnconfigure(1, weight=3, minsize=118)
        frame.grid_columnconfigure(2, weight=3, minsize=128)
        frame.grid_columnconfigure(3, weight=0, minsize=88)
        frame.grid_columnconfigure(4, weight=2, minsize=104)
        frame.grid_columnconfigure(5, weight=0, minsize=84)
        frame.grid_columnconfigure(6, weight=0, minsize=176 if self.can_edit else 72)

    def _build_table(self) -> None:
        self.table_card = make_card(self)
        self.table_card.pack(fill="x")

        header = ctk.CTkFrame(self.table_card, fg_color=C["primary_tint"], corner_radius=10)
        header.pack(fill="x", padx=6, pady=(8, 4))
        self._setup_columns(header)
        columns = [("Usaha", "w"), ("Pemilik", "w"), ("Wilayah", "w"), ("Skala", "w"),
                   ("Omzet / Bulan", "e"), ("Status", "w"), ("Aksi", "e")]
        for col, (label, anchor) in enumerate(columns):
            ctk.CTkLabel(header, text=label, font=font(9, "bold"), text_color=C["muted"],
                         anchor=anchor).grid(row=0, column=col, sticky=anchor, padx=10, pady=10)

        self.rows_frame = ctk.CTkFrame(self.table_card, fg_color="transparent")
        self.rows_frame.pack(fill="x", padx=6)

        footer = ctk.CTkFrame(self.table_card, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=(4, 12))
        self.lbl_info = ctk.CTkLabel(footer, text="", font=font(10), text_color=C["muted"])
        self.lbl_info.pack(side="left")

        nav = ctk.CTkFrame(footer, fg_color="transparent")
        nav.pack(side="right")
        self.btn_next = ctk.CTkButton(
            nav, text="Berikutnya ›", width=98, height=32, corner_radius=9,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(10, "bold"), command=self._next_page,
        )
        self.btn_next.pack(side="right")
        self.lbl_page = ctk.CTkLabel(nav, text="Hal 1 / 1", font=font(10, "bold"),
                                     text_color=C["navy"], width=84)
        self.lbl_page.pack(side="right", padx=6)
        self.btn_prev = ctk.CTkButton(
            nav, text="‹ Sebelumnya", width=98, height=32, corner_radius=9,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(10, "bold"), command=self._prev_page,
        )
        self.btn_prev.pack(side="right")

    # ------------------------------------------------------------------- data
    def _filters(self) -> dict[str, Any]:
        return {
            "search": self.search,
            "kecamatan_id": self.kecamatan_id,
            "kategori_id": self.kategori_id,
            "skala": self.skala,
        }

    def _apply_search(self) -> None:
        self.search = self.e_search.get().strip()
        self.page = 1
        self._reload_table()

    def _apply_filters(self) -> None:
        self.kecamatan_id = self._kec_map.get(self.var_kec.get())
        self.kategori_id = self._kat_map.get(self.var_kat.get())
        value = self.var_skala.get()
        self.skala = value if value in config.SKALA_USAHA else None
        self.page = 1
        self._reload_table()

    def _reset_filters(self) -> None:
        self.search = ""
        self.kecamatan_id = None
        self.kategori_id = None
        self.skala = None
        self.e_search.delete(0, "end")
        self.var_kec.set("Semua Kecamatan")
        self.var_kat.set("Semua Kategori")
        self.var_skala.set("Semua Skala")
        self.page = 1
        self._reload_table()

    def _prev_page(self) -> None:
        if self.page > 1:
            self.page -= 1
            self._reload_table()

    def _next_page(self) -> None:
        if self.page < self.total_pages:
            self.page += 1
            self._reload_table()

    def _reload_table(self) -> None:
        filters = self._filters()
        self.total = self.ctx.umkm.count(filters)
        self.total_pages = max(1, math.ceil(self.total / self.PAGE_SIZE))
        self.page = min(max(1, self.page), self.total_pages)
        offset = (self.page - 1) * self.PAGE_SIZE
        items = self.ctx.umkm.list(filters, limit=self.PAGE_SIZE, offset=offset)

        self.lbl_jumlah.configure(text=f"{format_angka(self.total)} UMKM")
        for child in self.rows_frame.winfo_children():
            child.destroy()

        if not items:
            empty = ctk.CTkFrame(self.rows_frame, fg_color="transparent")
            empty.pack(fill="x", pady=34)
            ctk.CTkLabel(empty, text="◌", font=font(26), text_color=C["muted_light"]).pack()
            ctk.CTkLabel(empty, text="Tidak ada data UMKM yang cocok dengan filter.",
                         font=font(12, "bold"), text_color=C["text"]).pack(pady=(4, 1))
            ctk.CTkLabel(empty, text="Coba ubah kata kunci atau reset filter pencarian.",
                         font=font(10), text_color=C["muted"]).pack()
        else:
            for index, umkm in enumerate(items):
                self._build_row(umkm, last=index == len(items) - 1)

        if self.total == 0:
            self.lbl_info.configure(text="Tidak ada data untuk ditampilkan")
        else:
            start = offset + 1
            end = min(offset + self.PAGE_SIZE, self.total)
            self.lbl_info.configure(
                text=f"Menampilkan {start}–{end} dari {format_angka(self.total)} UMKM")
        self.lbl_page.configure(text=f"Hal {self.page} / {self.total_pages}")
        self.btn_prev.configure(state="normal" if self.page > 1 else "disabled")
        self.btn_next.configure(state="normal" if self.page < self.total_pages else "disabled")

    def _build_row(self, u: Umkm, last: bool = False) -> None:
        row = ctk.CTkFrame(self.rows_frame, fg_color=C["card"], corner_radius=0)
        row.pack(fill="x")
        self._setup_columns(row)

        # Usaha
        usaha = ctk.CTkFrame(row, fg_color="transparent")
        usaha.grid(row=0, column=0, sticky="w", padx=10, pady=9)
        make_avatar(usaha, u.inisial, u.kategori_warna or C["primary"], size=36,
                    font_size=11).pack(side="left", padx=(0, 10))
        box = ctk.CTkFrame(usaha, fg_color="transparent")
        box.pack(side="left")
        ctk.CTkLabel(box, text=truncate(u.nama_usaha, 25), font=font(11, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text=u.kategori_nama or "-", font=font(9), text_color=C["muted"],
                     anchor="w").pack(anchor="w")

        # Pemilik
        owner = ctk.CTkFrame(row, fg_color="transparent")
        owner.grid(row=0, column=1, sticky="w", padx=10, pady=9)
        ctk.CTkLabel(owner, text=truncate(u.pemilik or "-", 20), font=font(11),
                     text_color=C["text"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(owner, text=u.no_hp or "-", font=font(9), text_color=C["muted"],
                     anchor="w").pack(anchor="w")

        # Wilayah
        area = ctk.CTkFrame(row, fg_color="transparent")
        area.grid(row=0, column=2, sticky="w", padx=10, pady=9)
        ctk.CTkLabel(area, text=u.kecamatan_nama or "-", font=font(11),
                     text_color=C["text"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(area, text=u.kelurahan_nama or "-", font=font(9), text_color=C["muted"],
                     anchor="w").pack(anchor="w")

        skala_pill(row, u.skala).grid(row=0, column=3, sticky="w", padx=10)
        ctk.CTkLabel(row, text=format_rupiah_ringkas(u.omzet_bulanan), font=font(11, "bold"),
                     text_color=C["navy"], anchor="e").grid(row=0, column=4, sticky="e", padx=10)
        status_pill(row, u.status).grid(row=0, column=5, sticky="w", padx=10)

        actions = ctk.CTkFrame(row, fg_color="transparent")
        actions.grid(row=0, column=6, sticky="e", padx=10)
        ctk.CTkButton(
            actions, text="Detail", width=54, height=28, corner_radius=8,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(9, "bold"),
            command=lambda item=u: self._detail(item),
        ).pack(side="left", padx=2)
        if self.can_edit:
            ctk.CTkButton(
                actions, text="Ubah", width=46, height=28, corner_radius=8,
                fg_color=C["yellow_soft"], hover_color="#FBEABB",
                text_color=C["yellow_text"], font=font(9, "bold"),
                command=lambda item=u: self._edit(item),
            ).pack(side="left", padx=2)
            ctk.CTkButton(
                actions, text="Hapus", width=48, height=28, corner_radius=8,
                fg_color=C["red_soft"], hover_color="#FBDDE1",
                text_color=C["red_text"], font=font(9, "bold"),
                command=lambda item=u: self._delete(item),
            ).pack(side="left", padx=2)

        if not last:
            ctk.CTkFrame(self.rows_frame, fg_color=C["border"], height=1).pack(fill="x", padx=12)

    # ----------------------------------------------------------------- aksi
    def _add(self) -> None:
        UmkmFormDialog(self, self.app, on_saved=self._after_save)

    def _after_save(self, saved_id: int) -> None:
        self.app.toast("Data UMKM berhasil disimpan.")
        self._reload_table()

    def _detail(self, u: Umkm) -> None:
        umkm = self.ctx.umkm.get(u.id) if u.id else None
        if umkm is None:
            self.app.toast("Data UMKM tidak ditemukan.", "error")
            self._reload_table()
            return
        UmkmDetailDialog(self, self.app, umkm, on_edit=self._edit, on_show_map=self._show_map)

    def _edit(self, u: Umkm) -> None:
        umkm = self.ctx.umkm.get(u.id) if u.id else None
        if umkm is None:
            self.app.toast("Data UMKM tidak ditemukan.", "error")
            self._reload_table()
            return
        UmkmFormDialog(self, self.app, umkm=umkm, on_saved=self._after_save)

    def _delete(self, u: Umkm) -> None:
        if not ConfirmDialog.ask(
            self, title="Hapus data UMKM?",
            message=(f'Data "{u.nama_usaha}" beserta seluruh informasinya akan dihapus '
                     "permanen dan tidak dapat dikembalikan."),
            confirm_text="Ya, hapus", danger=True,
        ):
            return
        try:
            self.ctx.umkm.delete(int(u.id), self.app.user)
        except ValidationError as exc:
            self.app.toast(str(exc), "error")
            self._reload_table()
            return
        self.app.toast(f'UMKM "{truncate(u.nama_usaha, 24)}" berhasil dihapus.')
        self._reload_table()

    def _show_map(self, u: Umkm) -> None:
        self.app.navigate("peta", selected_id=u.id)

    def _export_csv(self) -> None:
        rows = self.ctx.umkm.list(self._filters())
        if not rows:
            self.app.toast("Tidak ada data untuk diekspor.", "error")
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Data UMKM (CSV)", defaultextension=".csv",
            initialfile=f"Data_UMKM_{timestamp_nama()}.csv",
            filetypes=[("CSV (dipisah koma)", "*.csv")],
        )
        if not path:
            return
        try:
            export_umkm_csv(rows, path)
            self.app.toast(f"{len(rows)} data UMKM diekspor ke {Path(path).name}")
        except Exception as exc:
            self.app.toast(f"Gagal mengekspor CSV: {exc}", "error")
