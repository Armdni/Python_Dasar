"""Halaman Peta Sebaran: peta interaktif dan panel ringkasan UMKM terpilih."""

from __future__ import annotations

from typing import Any, Optional

import customtkinter as ctk

from .. import config
from ..models import Umkm
from ..theme import C, category_color, font
from ..utils import format_angka, format_rupiah, truncate
from .components import (MapCanvas, make_avatar, make_card, make_pill,
                         skala_pill, status_pill)
from .dialogs import UmkmDetailDialog, UmkmFormDialog


class PetaPage(ctk.CTkScrollableFrame):
    """Peta sebaran UMKM dengan zoom, filter, dan panel detail titik."""

    def __init__(self, master: Any, app: Any, selected_id: Optional[int] = None,
                 kecamatan_id: Optional[int] = None, kategori_id: Optional[int] = None,
                 skala: Optional[str] = None, search: str = "") -> None:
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
        self.selected: Optional[Umkm] = None

        self.kecamatan_list = self.ctx.wilayah_repo.list_kecamatan()
        self.kategori_list = self.ctx.kategori_repo.list_all()
        self._kec_map = {k.nama: k.id for k in self.kecamatan_list}
        self._kat_map = {k.nama: k.id for k in self.kategori_list}

        self.points = self._load_points()
        self._build()
        self._update_count()
        self._render_detail(None)
        if selected_id:
            self.map.select(int(selected_id), notify=True)

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        self._build_filters()
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", pady=(14, 4))
        row.grid_columnconfigure(0, weight=3, uniform="peta")
        row.grid_columnconfigure(1, weight=2, uniform="peta")
        self._build_map_card(row)
        self._build_detail_card(row)

    def _build_filters(self) -> None:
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
        self.e_search.bind("<Return>", lambda _e: self._apply_filter())

        kec_name = next((k.nama for k in self.kecamatan_list if k.id == self.kecamatan_id),
                        "Semua Kecamatan")
        self.var_kec = ctk.StringVar(value=kec_name)
        ctk.CTkOptionMenu(
            inner, variable=self.var_kec, values=["Semua Kecamatan"] + [k.nama for k in self.kecamatan_list],
            width=168, height=38, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(11), dropdown_font=font(11),
            dynamic_resizing=False, command=lambda _v: self._apply_filter(),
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
            dynamic_resizing=False, command=lambda _v: self._apply_filter(),
        ).grid(row=0, column=2, padx=(0, 8))

        self.var_skala = ctk.StringVar(value=self.skala or "Semua Skala")
        ctk.CTkOptionMenu(
            inner, variable=self.var_skala, values=["Semua Skala"] + list(config.SKALA_USAHA),
            width=118, height=38, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(11), dropdown_font=font(11),
            dynamic_resizing=False, command=lambda _v: self._apply_filter(),
        ).grid(row=0, column=3, padx=(0, 8))

        ctk.CTkButton(
            inner, text="Terapkan", width=76, height=38, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(11, "bold"), command=self._apply_filter,
        ).grid(row=0, column=4, padx=(0, 6))

        ctk.CTkButton(
            inner, text="Reset", width=62, height=38, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(11, "bold"), command=self._reset_filter,
        ).grid(row=0, column=5)

    def _build_map_card(self, row: Any) -> None:
        card = make_card(row)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 8))
        box = ctk.CTkFrame(head, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text="Peta Interaktif Kota Pematangsiantar", font=font(14, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text="Klik titik UMKM untuk melihat detail · scroll untuk zoom · seret untuk menggeser",
                     font=font(10), text_color=C["muted"], anchor="w").pack(anchor="w")
        self.lbl_count = make_pill(head, "0 UMKM", C["primary_soft"], C["primary_dark"],
                                   font_size=9, min_width=86)
        self.lbl_count.pack(side="right")

        holder = ctk.CTkFrame(card, fg_color=C["map_land"], corner_radius=14, height=566)
        holder.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        holder.pack_propagate(False)
        self.map = MapCanvas(holder, points=self.points, on_select=self._on_select,
                             height=556, interactive_zoom=True)
        self.map.pack(fill="both", expand=True, padx=2, pady=2)

        controls = [
            ("+", self.map.zoom_in, 12, 36),
            ("−", self.map.zoom_out, 50, 36),
            ("Reset", self.map.reset_view, 88, 50),
        ]
        for text, command, y, width in controls:
            ctk.CTkButton(
                holder, text=text, width=width, height=32, corner_radius=9,
                fg_color="#FFFFFF", hover_color=C["primary_soft"], text_color=C["navy"],
                border_width=1, border_color=C["border_strong"], font=font(11, "bold"),
                command=command,
            ).place(relx=1.0, x=-12, y=y, anchor="ne")

        legend = ctk.CTkFrame(card, fg_color="transparent")
        legend.pack(fill="x", padx=18, pady=(0, 14))
        for kat in self.kategori_list:
            dot = ctk.CTkFrame(legend, width=10, height=10, corner_radius=5,
                               fg_color=kat.warna or category_color(kat.nama))
            dot.pack(side="left", padx=(0, 5))
            dot.pack_propagate(False)
            ctk.CTkLabel(legend, text=kat.nama, font=font(9),
                         text_color=C["muted"]).pack(side="left", padx=(0, 12))

    def _build_detail_card(self, row: Any) -> None:
        card = make_card(row)
        card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self.detail_body = ctk.CTkScrollableFrame(
            card, fg_color=C["card"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        self.detail_body.pack(fill="both", expand=True, padx=6, pady=6)

    # ------------------------------------------------------------------- data
    def _filters(self) -> dict[str, Any]:
        return {
            "search": self.search,
            "kecamatan_id": self.kecamatan_id,
            "kategori_id": self.kategori_id,
            "skala": self.skala,
        }

    def _load_points(self) -> list[Umkm]:
        return self.ctx.umkm.list(self._filters(), limit=800)

    def _update_count(self) -> None:
        total = self.ctx.umkm.count(self._filters())
        self.lbl_count.configure(text=f"{format_angka(total)} UMKM")

    def _apply_filter(self) -> None:
        self.search = self.e_search.get().strip()
        self.kecamatan_id = self._kec_map.get(self.var_kec.get())
        self.kategori_id = self._kat_map.get(self.var_kat.get())
        value = self.var_skala.get()
        self.skala = value if value in config.SKALA_USAHA else None
        self._refresh_points()

    def _reset_filter(self) -> None:
        self.search = ""
        self.kecamatan_id = None
        self.kategori_id = None
        self.skala = None
        self.e_search.delete(0, "end")
        self.var_kec.set("Semua Kecamatan")
        self.var_kat.set("Semua Kategori")
        self.var_skala.set("Semua Skala")
        self._refresh_points()

    def _refresh_points(self) -> None:
        self.points = self._load_points()
        self._update_count()
        self.map.set_points(self.points, keep_selection=True)
        sid = self.map.selected_id
        found = next((p for p in self.points if p.id == sid), None) if sid is not None else None
        if sid is not None and found is None:
            self.map.select(None, notify=False)
        self._render_detail(found)

    # ---------------------------------------------------------------- detail
    def _on_select(self, point: Optional[Umkm]) -> None:
        self._render_detail(point)

    def _render_detail(self, point: Optional[Umkm]) -> None:
        self.selected = point
        for child in self.detail_body.winfo_children():
            child.destroy()
        if point is None:
            self._render_empty()
        else:
            self._render_selected(point)

    def _render_empty(self) -> None:
        wrap = ctk.CTkFrame(self.detail_body, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=14, pady=14)
        make_avatar(wrap, "◈", C["primary_soft"], size=58, font_size=22,
                    text_color=C["primary_dark"]).pack(anchor="w")
        ctk.CTkLabel(wrap, text="Pilih Titik UMKM", font=font(15, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w", pady=(12, 2))
        ctk.CTkLabel(
            wrap, text="Klik salah satu titik pada peta untuk melihat ringkasan data usaha di sini.",
            font=font(10), text_color=C["muted"], justify="left", wraplength=270,
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(wrap, text="Sebaran per Kategori", font=font(11, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w", pady=(18, 6))
        counts: dict[str, dict[str, Any]] = {}
        for point in self.points:
            nama = point.kategori_nama or "Lainnya"
            if nama not in counts:
                counts[nama] = {"nama": nama, "jumlah": 0,
                                "warna": point.kategori_warna or category_color(nama)}
            counts[nama]["jumlah"] += 1
        rows = sorted(counts.values(), key=lambda r: (-r["jumlah"], r["nama"]))
        if not rows:
            ctk.CTkLabel(wrap, text="Belum ada data UMKM pada filter ini.", font=font(10),
                         text_color=C["muted"], anchor="w").pack(anchor="w")
        for item in rows:
            row_frame = ctk.CTkFrame(wrap, fg_color=C["card_alt"], corner_radius=9)
            row_frame.pack(fill="x", pady=3)
            dot = ctk.CTkFrame(row_frame, width=10, height=10, corner_radius=5,
                               fg_color=item["warna"] or category_color(item["nama"]))
            dot.pack(side="left", padx=(10, 8), pady=10)
            dot.pack_propagate(False)
            ctk.CTkLabel(row_frame, text=item["nama"], font=font(10, "bold"),
                         text_color=C["text"]).pack(side="left")
            ctk.CTkLabel(row_frame, text=f"{item['jumlah']} UMKM", font=font(10, "bold"),
                         text_color=C["navy"]).pack(side="right", padx=10)

    def _render_selected(self, u: Umkm) -> None:
        wrap = ctk.CTkFrame(self.detail_body, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=14, pady=12)

        head = ctk.CTkFrame(wrap, fg_color="transparent")
        head.pack(fill="x")
        make_avatar(head, u.inisial, u.kategori_warna or C["primary"], size=48,
                    font_size=14).pack(side="left", padx=(0, 12))
        title_box = ctk.CTkFrame(head, fg_color="transparent")
        title_box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(title_box, text=truncate(u.nama_usaha, 34), font=font(15, "bold"),
                     text_color=C["navy"], anchor="w", justify="left",
                     wraplength=240).pack(anchor="w")
        ctk.CTkLabel(title_box, text=u.kategori_nama or "-", font=font(10),
                     text_color=C["muted"], anchor="w").pack(anchor="w", pady=(1, 0))

        pills = ctk.CTkFrame(wrap, fg_color="transparent")
        pills.pack(fill="x", pady=(10, 6))
        skala_pill(pills, u.skala).pack(side="left", padx=(0, 6))
        status_pill(pills, u.status).pack(side="left")

        koordinat = (f"{u.latitude:.5f}, {u.longitude:.5f}"
                     if u.latitude is not None and u.longitude is not None else "-")
        fields = [
            ("Pemilik", u.pemilik or "-"),
            ("Nomor HP", u.no_hp or "-"),
            ("Wilayah", u.posisi()),
            ("Alamat", u.alamat or "-"),
            ("Omzet / Bulan", format_rupiah(u.omzet_bulanan)),
            ("Karyawan", f"{format_angka(u.jumlah_karyawan)} orang"),
            ("Tahun Berdiri", str(u.tahun_berdiri or "-")),
            ("Produk Unggulan", u.produk_unggulan or "-"),
            ("Koordinat", koordinat),
        ]
        for label, value in fields:
            box = ctk.CTkFrame(wrap, fg_color=C["card_alt"], corner_radius=9)
            box.pack(fill="x", pady=3)
            ctk.CTkLabel(box, text=label, font=font(9, "bold"), text_color=C["muted"],
                         anchor="w").pack(anchor="w", padx=11, pady=(6, 1))
            ctk.CTkLabel(box, text=str(value), font=font(11, "bold"), text_color=C["navy"],
                         anchor="w", justify="left", wraplength=310).pack(
                anchor="w", padx=11, pady=(0, 6))

        actions = ctk.CTkFrame(wrap, fg_color="transparent")
        actions.pack(fill="x", pady=(10, 0))
        ctk.CTkButton(
            actions, text="Detail Lengkap", height=36, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(11, "bold"), command=lambda: self._open_detail(u),
        ).pack(side="left", fill="x", expand=True)
        if self.can_edit:
            ctk.CTkButton(
                actions, text="Ubah", width=66, height=36, corner_radius=10,
                fg_color=C["yellow"], hover_color=C["yellow_dark"], text_color=C["navy"],
                font=font(11, "bold"), command=lambda: self._edit(u),
            ).pack(side="right", padx=(6, 0))

    # ----------------------------------------------------------------- aksi
    def _open_detail(self, u: Umkm) -> None:
        fresh = self.ctx.umkm.get(u.id) if u.id else None
        if fresh is None:
            self.app.toast("Data UMKM tidak ditemukan.", "error")
            self._refresh_points()
            return
        UmkmDetailDialog(self, self.app, fresh, on_edit=self._edit)

    def _edit(self, u: Umkm) -> None:
        fresh = self.ctx.umkm.get(u.id) if u.id else None
        if fresh is None:
            self.app.toast("Data UMKM tidak ditemukan.", "error")
            self._refresh_points()
            return
        UmkmFormDialog(self, self.app, umkm=fresh, on_saved=self._after_save)

    def _after_save(self, saved_id: int) -> None:
        self.app.toast("Data UMKM berhasil disimpan.")
        self.points = self._load_points()
        self._update_count()
        self.map.set_points(self.points, keep_selection=True)
        found = next((p for p in self.points if p.id == saved_id), None)
        self.map.select(found.id if found else None, notify=False)
        self._render_detail(found)
