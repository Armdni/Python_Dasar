"""Halaman Master Data Kategori Usaha & Kecamatan Kota Pematangsiantar."""

from __future__ import annotations

from tkinter import colorchooser, messagebox
from typing import TYPE_CHECKING, Dict, Optional

import customtkinter as ctk

import config
from models.kategori import KategoriUsaha
from models.wilayah import Kecamatan
from utils.validators import parse_float, parse_int
from views.base_view import BaseView
from views.components.widgets import CardFrame, StyledTreeview, show_toast

if TYPE_CHECKING:
    from views.main_window import MainWindow


class MasterView(BaseView):
    """Kelola data referensi kategori (warna marker) dan 8 kecamatan Pematangsiantar."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._kat_map: Dict[str, KategoriUsaha] = {}
        self._kec_map: Dict[str, Kecamatan] = {}
        self._editing_kat_id: Optional[int] = None
        self._editing_kec_id: Optional[int] = None
        self._selected_color: str = "#0D9488"

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tabs = ctk.CTkTabview(self, corner_radius=14)
        self.tabs.grid(row=0, column=0, sticky="nsew", padx=4, pady=(0, 6))
        self.tab_kat = self.tabs.add("Kategori Usaha")
        self.tab_kec = self.tabs.add("Kecamatan Pematangsiantar")

        self._build_kategori_tab()
        self._build_kecamatan_tab()

    @property
    def page_title(self) -> str:
        return "Master Data Referensi"

    @property
    def page_subtitle(self) -> str:
        return "Kelola kategori usaha (warna marker peta) dan wilayah kecamatan Kota Pematangsiantar"

    def _build_kategori_tab(self) -> None:
        c = self.theme.colors
        self.tab_kat.grid_rowconfigure(0, weight=1)
        self.tab_kat.grid_columnconfigure(0, weight=3)
        self.tab_kat.grid_columnconfigure(1, weight=2)

        left = CardFrame(self.tab_kat, self.theme)
        left.grid(row=0, column=0, sticky="nsew", padx=(4, 6), pady=6)
        left.grid_rowconfigure(0, weight=1)
        left.grid_columnconfigure(0, weight=1)

        self.kat_table = StyledTreeview(
            left,
            self.theme,
            columns=[
                ("nama", "Nama Kategori", 190, "w"),
                ("warna", "Warna Marker", 105, "center"),
                ("jumlah", "Jml UMKM", 80, "center"),
                ("deskripsi", "Deskripsi", 220, "w"),
            ],
            show_horizontal=False,
            on_select=self._load_selected_kat,
        )
        self.kat_table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        right = CardFrame(self.tab_kat, self.theme)
        right.grid(row=0, column=1, sticky="new", padx=(6, 4), pady=6)
        ctk.CTkLabel(right, text="Form Kategori Usaha", font=(config.FONT_FAMILY, 13, "bold"), text_color=c["text"]).pack(anchor="w", padx=16, pady=(14, 10))

        ctk.CTkLabel(right, text="Nama Kategori *", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", padx=16)
        self.ent_kat_nama = ctk.CTkEntry(right, placeholder_text="Contoh: Teknologi & Digital", height=36, corner_radius=8)
        self.ent_kat_nama.pack(fill="x", padx=16, pady=(3, 10))

        ctk.CTkLabel(right, text="Warna Marker Peta", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", padx=16)
        col_row = ctk.CTkFrame(right, fg_color="transparent")
        col_row.pack(fill="x", padx=16, pady=(3, 10))
        self.color_preview = ctk.CTkLabel(col_row, text="  ", width=36, height=34, fg_color=self._selected_color, corner_radius=8)
        self.color_preview.pack(side="left")
        self.ent_kat_warna = ctk.CTkEntry(col_row, height=34, corner_radius=8)
        self.ent_kat_warna.insert(0, self._selected_color)
        self.ent_kat_warna.pack(side="left", fill="x", expand=True, padx=8)
        ctk.CTkButton(col_row, text="Pilih Warna", width=92, height=34, corner_radius=8, command=self._pick_color).pack(side="right")

        ctk.CTkLabel(right, text="Deskripsi", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", padx=16)
        self.ent_kat_desc = ctk.CTkEntry(right, placeholder_text="Keterangan singkat kategori", height=36, corner_radius=8)
        self.ent_kat_desc.pack(fill="x", padx=16, pady=(3, 14))

        btn_row = ctk.CTkFrame(right, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 14))
        self.btn_kat_save = ctk.CTkButton(btn_row, text="💾 Simpan", height=36, corner_radius=8, fg_color=c["primary"], hover_color=c["primary_hover"], command=self._save_kat)
        self.btn_kat_save.pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(btn_row, text="Baru", width=66, height=36, corner_radius=8, fg_color=c["surface_alt"], text_color=c["text"], command=self._reset_kat_form).pack(side="left", padx=4)
        self.btn_kat_del = ctk.CTkButton(btn_row, text="Hapus", width=70, height=36, corner_radius=8, fg_color=c["danger"], hover_color=c["danger_hover"], command=self._delete_kat)
        self.btn_kat_del.pack(side="left", padx=(4, 0))

    def _build_kecamatan_tab(self) -> None:
        c = self.theme.colors
        self.tab_kec.grid_rowconfigure(0, weight=1)
        self.tab_kec.grid_columnconfigure(0, weight=3)
        self.tab_kec.grid_columnconfigure(1, weight=2)

        left = CardFrame(self.tab_kec, self.theme)
        left.grid(row=0, column=0, sticky="nsew", padx=(4, 6), pady=6)
        left.grid_rowconfigure(0, weight=1)
        left.grid_columnconfigure(0, weight=1)

        self.kec_table = StyledTreeview(
            left,
            self.theme,
            columns=[
                ("nama", "Nama Kecamatan", 170, "w"),
                ("kode_pos", "Kode Pos", 85, "center"),
                ("kel", "Kelurahan", 78, "center"),
                ("luas", "Luas (km²)", 82, "center"),
                ("jumlah", "Jml UMKM", 80, "center"),
                ("coords", "Pusat (Lat, Lng)", 150, "center"),
            ],
            show_horizontal=False,
            on_select=self._load_selected_kec,
        )
        self.kec_table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        right = CardFrame(self.tab_kec, self.theme)
        right.grid(row=0, column=1, sticky="new", padx=(6, 4), pady=6)
        ctk.CTkLabel(right, text="Form Kecamatan", font=(config.FONT_FAMILY, 13, "bold"), text_color=c["text"]).pack(anchor="w", padx=16, pady=(14, 10))

        def inp(label: str, ph: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(right, text=label, font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", padx=16)
            e = ctk.CTkEntry(right, placeholder_text=ph, height=34, corner_radius=8)
            e.pack(fill="x", padx=16, pady=(2, 8))
            return e

        self.ent_kec_nama = inp("Nama Kecamatan *", "Contoh: Siantar Barat")
        self.ent_kec_pos = inp("Kode Pos", "21111")
        self.ent_kec_kel = inp("Jumlah Kelurahan", "8")
        self.ent_kec_luas = inp("Luas Wilayah (km²)", "3.21")
        self.ent_kec_lat = inp("Latitude Pusat", "2.9618")
        self.ent_kec_lng = inp("Longitude Pusat", "99.0558")

        btn_row = ctk.CTkFrame(right, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(6, 14))
        self.btn_kec_save = ctk.CTkButton(btn_row, text="💾 Simpan", height=36, corner_radius=8, fg_color=c["primary"], hover_color=c["primary_hover"], command=self._save_kec)
        self.btn_kec_save.pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(btn_row, text="Baru", width=66, height=36, corner_radius=8, fg_color=c["surface_alt"], text_color=c["text"], command=self._reset_kec_form).pack(side="left", padx=4)
        self.btn_kec_del = ctk.CTkButton(btn_row, text="Hapus", width=70, height=36, corner_radius=8, fg_color=c["danger"], hover_color=c["danger_hover"], command=self._delete_kec)
        self.btn_kec_del.pack(side="left", padx=(4, 0))

    def refresh(self) -> None:
        can_edit = self.app.auth_service.can("master:edit")
        state = "normal" if can_edit else "disabled"
        for b in (self.btn_kat_save, self.btn_kat_del, self.btn_kec_save, self.btn_kec_del):
            b.configure(state=state)

        self._kat_map.clear()
        kat_rows = []
        for k in self.app.kategori_repo.get_all():
            self._kat_map[str(k.id)] = k
            cnt = self.app.kategori_repo.count_usage(k.id) if k.id else 0
            kat_rows.append((str(k.id), (k.nama, k.warna_marker, cnt, k.deskripsi), ()))
        self.kat_table.set_rows(kat_rows)

        self._kec_map.clear()
        kec_rows = []
        for w in self.app.wilayah_repo.get_all():
            self._kec_map[str(w.id)] = w
            cnt = self.app.wilayah_repo.count_usage(w.id) if w.id else 0
            kec_rows.append((str(w.id), (w.nama, w.kode_pos, w.jumlah_kelurahan, f"{w.luas_km2:.2f}", cnt, f"{w.center_lat:.4f}, {w.center_lng:.4f}"), ()))
        self.kec_table.set_rows(kec_rows)

    def _pick_color(self) -> None:
        rgb, hex_code = colorchooser.askcolor(color=self._selected_color, parent=self)
        if hex_code:
            self._selected_color = hex_code.upper()
            self.ent_kat_warna.delete(0, "end")
            self.ent_kat_warna.insert(0, self._selected_color)
            self.color_preview.configure(fg_color=self._selected_color)

    def _load_selected_kat(self) -> None:
        iid = self.kat_table.get_selected_iid()
        if not iid or iid not in self._kat_map:
            return
        k = self._kat_map[iid]
        self._editing_kat_id = k.id
        self.ent_kat_nama.delete(0, "end")
        self.ent_kat_nama.insert(0, k.nama)
        self.ent_kat_warna.delete(0, "end")
        self.ent_kat_warna.insert(0, k.warna_marker)
        self._selected_color = k.warna_marker
        self.color_preview.configure(fg_color=k.warna_marker)
        self.ent_kat_desc.delete(0, "end")
        self.ent_kat_desc.insert(0, k.deskripsi)

    def _reset_kat_form(self) -> None:
        self._editing_kat_id = None
        self.ent_kat_nama.delete(0, "end")
        self.ent_kat_desc.delete(0, "end")
        self._selected_color = "#0D9488"
        self.ent_kat_warna.delete(0, "end")
        self.ent_kat_warna.insert(0, self._selected_color)
        self.color_preview.configure(fg_color=self._selected_color)

    def _save_kat(self) -> None:
        entity = KategoriUsaha(
            entity_id=self._editing_kat_id,
            nama=self.ent_kat_nama.get(),
            warna_marker=self.ent_kat_warna.get(),
            deskripsi=self.ent_kat_desc.get(),
        )
        try:
            if self._editing_kat_id:
                self.app.kategori_repo.update(entity)
                self.app.auth_service.log_action("UPDATE", "Master Kategori", f"Mengubah kategori {entity.nama}.")
            else:
                self.app.kategori_repo.create(entity)
                self.app.auth_service.log_action("CREATE", "Master Kategori", f"Menambah kategori {entity.nama}.")
            self._reset_kat_form()
            self.refresh()
            show_toast(self, "Kategori berhasil disimpan.", "success")
        except Exception as exc:
            messagebox.showerror("Gagal Menyimpan", str(exc), parent=self)

    def _delete_kat(self) -> None:
        if not self._editing_kat_id:
            show_toast(self, "Pilih kategori dari tabel terlebih dahulu.", "warning")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus kategori terpilih?", parent=self):
            return
        try:
            self.app.kategori_repo.delete(self._editing_kat_id)
            self.app.auth_service.log_action("DELETE", "Master Kategori", f"Menghapus kategori ID {self._editing_kat_id}.")
            self._reset_kat_form()
            self.refresh()
            show_toast(self, "Kategori dihapus.", "info")
        except Exception as exc:
            messagebox.showerror("Tidak Dapat Dihapus", str(exc), parent=self)

    def _load_selected_kec(self) -> None:
        iid = self.kec_table.get_selected_iid()
        if not iid or iid not in self._kec_map:
            return
        w = self._kec_map[iid]
        self._editing_kec_id = w.id
        for ent, val in [
            (self.ent_kec_nama, w.nama),
            (self.ent_kec_pos, w.kode_pos),
            (self.ent_kec_kel, str(w.jumlah_kelurahan)),
            (self.ent_kec_luas, f"{w.luas_km2:.2f}"),
            (self.ent_kec_lat, f"{w.center_lat:.6f}"),
            (self.ent_kec_lng, f"{w.center_lng:.6f}"),
        ]:
            ent.delete(0, "end")
            ent.insert(0, val)

    def _reset_kec_form(self) -> None:
        self._editing_kec_id = None
        for ent in (self.ent_kec_nama, self.ent_kec_pos, self.ent_kec_kel, self.ent_kec_luas, self.ent_kec_lat, self.ent_kec_lng):
            ent.delete(0, "end")

    def _save_kec(self) -> None:
        ok_kel, kel = parse_int(self.ent_kec_kel.get(), 0)
        ok_luas, luas = parse_float(self.ent_kec_luas.get(), 0.0)
        ok_lat, lat = parse_float(self.ent_kec_lat.get(), config.DEFAULT_LAT)
        ok_lng, lng = parse_float(self.ent_kec_lng.get(), config.DEFAULT_LNG)
        if not (ok_kel and ok_luas and ok_lat and ok_lng):
            messagebox.showerror("Validasi Gagal", "Pastikan angka kelurahan, luas, dan koordinat valid.", parent=self)
            return
        entity = Kecamatan(
            entity_id=self._editing_kec_id,
            nama=self.ent_kec_nama.get(),
            kode_pos=self.ent_kec_pos.get(),
            jumlah_kelurahan=kel,
            center_lat=lat,
            center_lng=lng,
            luas_km2=luas,
        )
        try:
            if self._editing_kec_id:
                self.app.wilayah_repo.update(entity)
                self.app.auth_service.log_action("UPDATE", "Master Kecamatan", f"Mengubah kecamatan {entity.nama}.")
            else:
                self.app.wilayah_repo.create(entity)
                self.app.auth_service.log_action("CREATE", "Master Kecamatan", f"Menambah kecamatan {entity.nama}.")
            self._reset_kec_form()
            self.refresh()
            show_toast(self, "Data kecamatan berhasil disimpan.", "success")
        except Exception as exc:
            messagebox.showerror("Gagal Menyimpan", str(exc), parent=self)

    def _delete_kec(self) -> None:
        if not self._editing_kec_id:
            show_toast(self, "Pilih kecamatan dari tabel terlebih dahulu.", "warning")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus kecamatan terpilih?", parent=self):
            return
        try:
            self.app.wilayah_repo.delete(self._editing_kec_id)
            self.app.auth_service.log_action("DELETE", "Master Kecamatan", f"Menghapus kecamatan ID {self._editing_kec_id}.")
            self._reset_kec_form()
            self.refresh()
            show_toast(self, "Kecamatan dihapus.", "info")
        except Exception as exc:
            messagebox.showerror("Tidak Dapat Dihapus", str(exc), parent=self)

    def apply_theme(self) -> None:
        self.kat_table.apply_theme()
        self.kec_table.apply_theme()
