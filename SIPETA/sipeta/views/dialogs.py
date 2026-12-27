"""Dialog modal SIPETA: konfirmasi, formulir UMKM, detail, dan pengguna."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, Optional

import customtkinter as ctk

from .. import config
from ..models import Umkm, User
from ..services import ValidationError
from ..theme import C, font
from ..utils import (format_angka, format_rupiah, parse_koordinat, time_ago,
                     to_int, truncate)
from .components import make_avatar, make_card, skala_pill, status_pill


# ---------------------------------------------------------------------------
# Basis dialog
# ---------------------------------------------------------------------------
class BaseDialog(ctk.CTkToplevel):
    def __init__(self, parent: Any, title: str, width: int = 560, height: int = 600) -> None:
        super().__init__(parent, fg_color=C["page_bg"])
        self.title(title)
        self._closed = False
        self.result: Any = None
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel() if hasattr(parent, "winfo_toplevel") else parent)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._center(parent, width, height)
        self.after(80, self._activate)

    def _center(self, parent: Any, width: int, height: int) -> None:
        try:
            parent.update_idletasks()
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = max(1, parent.winfo_width())
            ph = max(1, parent.winfo_height())
        except Exception:
            px, py, pw, ph = 0, 0, 1280, 800
        x = px + max(0, (pw - width) // 2)
        y = py + max(0, (ph - height) // 2 - 10)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _activate(self) -> None:
        if self._closed:
            return
        try:
            self.grab_set()
            self.lift()
            self.focus_force()
        except Exception:
            pass

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()


class ConfirmDialog(BaseDialog):
    def __init__(self, parent: Any, title: str = "Konfirmasi", message: str = "",
                 confirm_text: str = "Ya, lanjutkan", cancel_text: str = "Batal",
                 danger: bool = False) -> None:
        super().__init__(parent, title, 460, 268)
        self.result = False
        card = make_card(self)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=22, pady=20)

        badge_bg = C["red_soft"] if danger else C["yellow_soft"]
        badge_fg = C["red_text"] if danger else C["yellow_text"]
        badge = make_avatar(inner, "!" if danger else "?", badge_bg, size=42,
                            font_size=18, text_color=badge_fg)
        badge.pack(anchor="w")
        ctk.CTkLabel(inner, text=title, font=font(17, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w", pady=(12, 4))
        ctk.CTkLabel(inner, text=message, font=font(12), text_color=C["muted"],
                     justify="left", wraplength=360, anchor="w").pack(anchor="w")

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(fill="x", padx=22, pady=(0, 20))
        btn_cancel = ctk.CTkButton(
            actions, text=cancel_text, height=38, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(12, "bold"),
            command=self.close,
        )
        btn_cancel.pack(side="right", padx=(8, 0))
        confirm_color = C["red"] if danger else C["primary"]
        confirm_hover = "#D14C58" if danger else C["primary_dark"]
        btn_ok = ctk.CTkButton(
            actions, text=confirm_text, height=38, corner_radius=10,
            fg_color=confirm_color, hover_color=confirm_hover,
            text_color="#FFFFFF", font=font(12, "bold"),
            command=self._confirm,
        )
        btn_ok.pack(side="right")

    def _confirm(self) -> None:
        self.result = True
        self.close()

    @classmethod
    def ask(cls, parent: Any, **kwargs: Any) -> bool:
        dialog = cls(parent, **kwargs)
        try:
            parent.wait_window(dialog)
        except Exception:
            pass
        return bool(dialog.result)


# ---------------------------------------------------------------------------
# Helper form
# ---------------------------------------------------------------------------
def _label_field(parent: Any, text: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(parent, text=text, font=font(11, "bold"),
                        text_color=C["text"], anchor="w")


def _entry(parent: Any, placeholder: str = "", **kwargs: Any) -> ctk.CTkEntry:
    return ctk.CTkEntry(
        parent, placeholder_text=placeholder, height=38, corner_radius=10,
        fg_color=C["card_alt"], border_width=1, border_color=C["border_strong"],
        text_color=C["navy"], placeholder_text_color=C["muted_light"],
        font=font(12), **kwargs,
    )


# ---------------------------------------------------------------------------
# Formulir tambah / ubah UMKM
# ---------------------------------------------------------------------------
class UmkmFormDialog(BaseDialog):
    def __init__(self, parent: Any, app: Any, umkm: Optional[Umkm] = None,
                 on_saved: Optional[Callable[[int], None]] = None) -> None:
        judul = "Ubah Data UMKM" if umkm else "Tambah UMKM Baru"
        super().__init__(parent, f"SIPETA — {judul}", 780, 820)
        self.app = app
        self.umkm = umkm
        self.on_saved = on_saved
        self.ctx = app.ctx
        self._build()

    def _build(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=18, pady=16)

        header = ctk.CTkFrame(container, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(header, text="Ubah Data UMKM" if self.umkm else "Tambah UMKM Baru",
                     font=font(19, "bold"), text_color=C["navy"]).pack(anchor="w")
        ctk.CTkLabel(header, text="Lengkapi informasi usaha dan titik koordinat lokasinya.",
                     font=font(11), text_color=C["muted"]).pack(anchor="w", pady=(2, 0))

        card = make_card(container)
        card.pack(fill="both", expand=True)

        form = ctk.CTkScrollableFrame(
            card, fg_color=C["card"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        form.pack(fill="both", expand=True, padx=16, pady=12)
        form.grid_columnconfigure(0, weight=1, uniform="col")
        form.grid_columnconfigure(1, weight=1, uniform="col")

        data = self.umkm.to_form_dict() if self.umkm else {
            "nama_usaha": "", "pemilik": "", "nik": "", "no_hp": "", "alamat": "",
            "skala": "Mikro", "status": "Aktif", "tahun_berdiri": datetime.now().year,
            "jumlah_karyawan": 0, "omzet": 0, "produk_unggulan": "", "deskripsi": "",
        }

        # --- baris 1: nama usaha
        self.e_nama = self._add_text_field(form, 0, 0, "Nama Usaha *", "Contoh: Kedai Kopi Sidamanik", data["nama_usaha"], span=2)

        # --- baris 2: pemilik & no hp
        self.e_pemilik = self._add_text_field(form, 1, 0, "Nama Pemilik *", "Nama pemilik usaha", data["pemilik"])
        self.e_hp = self._add_text_field(form, 1, 1, "Nomor HP", "0812xxxxxxxx", data["no_hp"])

        # --- baris 3: NIK & tahun berdiri
        self.e_nik = self._add_text_field(form, 2, 0, "NIK Pemilik (opsional)", "16 digit angka", data["nik"])
        self.e_tahun = self._add_text_field(form, 2, 1, "Tahun Berdiri *", "2020", str(data["tahun_berdiri"] or datetime.now().year))

        # --- baris 4: kategori & skala
        self.kategori_list = self.ctx.kategori_repo.list_all()
        self.kategori_map = {k.nama: k.id for k in self.kategori_list}
        self.kategori_var = ctk.StringVar(value=(self.umkm.kategori_nama if self.umkm and self.umkm.kategori_nama else self.kategori_list[0].nama))
        self._add_option_field(form, 3, 0, "Kategori Usaha *", self.kategori_var, list(self.kategori_map))

        self.skala_var = ctk.StringVar(value=data["skala"] or "Mikro")
        self._add_option_field(form, 3, 1, "Skala Usaha *", self.skala_var, list(config.SKALA_USAHA))

        # --- baris 5: kecamatan & kelurahan
        self.kecamatan_list = self.ctx.wilayah_repo.list_kecamatan()
        self.kecamatan_map = {k.nama: k for k in self.kecamatan_list}
        default_kec = self.umkm.kecamatan_nama if self.umkm and self.umkm.kecamatan_nama else self.kecamatan_list[0].nama
        self.kecamatan_var = ctk.StringVar(value=default_kec)
        self._add_option_field(form, 4, 0, "Kecamatan *", self.kecamatan_var,
                               list(self.kecamatan_map), command=self._on_kecamatan_change)

        self.kelurahan_map: dict[str, int] = {}
        self.kelurahan_var = ctk.StringVar(value="")
        kel_wrap = ctk.CTkFrame(form, fg_color="transparent")
        kel_wrap.grid(row=4, column=1, sticky="ew", padx=8, pady=4)
        _label_field(kel_wrap, "Kelurahan *").pack(anchor="w", pady=(0, 4))
        self.kel_combo = ctk.CTkComboBox(
            kel_wrap, variable=self.kelurahan_var, values=[""], height=38, corner_radius=10,
            fg_color=C["card_alt"], border_width=1, border_color=C["border_strong"],
            button_color=C["primary"], button_hover_color=C["primary_dark"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], text_color=C["navy"], font=font(12),
            dropdown_font=font(11), state="readonly",
        )
        self.kel_combo.pack(fill="x")
        self._fill_kelurahan(default_kec, data.get("kelurahan_id"))

        # --- baris 6: alamat
        self.e_alamat = self._add_text_field(form, 5, 0, "Alamat Usaha", "Nama jalan, nomor, patokan", data["alamat"], span=2)

        # --- baris 7: koordinat
        coord_header = ctk.CTkFrame(form, fg_color="transparent")
        coord_header.grid(row=6, column=0, columnspan=2, sticky="ew", padx=8, pady=(8, 0))
        ctk.CTkLabel(coord_header, text="Koordinat Lokasi *", font=font(11, "bold"),
                     text_color=C["text"]).pack(side="left")
        ctk.CTkButton(
            coord_header, text="Gunakan titik kecamatan", height=24, width=160,
            corner_radius=8, fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(10, "bold"),
            command=self._use_kecamatan_coords,
        ).pack(side="right")
        lat_val = "" if data.get("latitude") is None else f"{float(data['latitude']):.6f}"
        lon_val = "" if data.get("longitude") is None else f"{float(data['longitude']):.6f}"
        self.e_lat = self._add_text_field(form, 7, 0, "Latitude (Lintang)", "Contoh: 2.955800", lat_val)
        self.e_lon = self._add_text_field(form, 7, 1, "Longitude (Bujur)", "Contoh: 99.058500", lon_val)

        # --- baris 8: karyawan & omzet
        self.e_karyawan = self._add_text_field(form, 8, 0, "Jumlah Karyawan", "0", str(data["jumlah_karyawan"]))
        self.e_omzet = self._add_text_field(form, 8, 1, "Omzet / Bulan (Rp) *", "Contoh: 5000000", str(int(data["omzet"] or 0)))

        # --- baris 9: produk unggulan
        self.e_produk = self._add_text_field(form, 9, 0, "Produk Unggulan", "Contoh: Kopi Sidamanik", data["produk_unggulan"], span=2)

        # --- baris 10: deskripsi
        desc_wrap = ctk.CTkFrame(form, fg_color="transparent")
        desc_wrap.grid(row=10, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        _label_field(desc_wrap, "Deskripsi Singkat").pack(anchor="w", pady=(0, 4))
        self.t_deskripsi = ctk.CTkTextbox(
            desc_wrap, height=84, corner_radius=10, fg_color=C["card_alt"],
            border_width=1, border_color=C["border_strong"], text_color=C["navy"],
            font=font(12), wrap="word",
        )
        self.t_deskripsi.pack(fill="x")
        if data.get("deskripsi"):
            self.t_deskripsi.insert("1.0", data["deskripsi"])

        # --- status
        status_wrap = ctk.CTkFrame(form, fg_color="transparent")
        status_wrap.grid(row=11, column=0, columnspan=2, sticky="ew", padx=8, pady=(6, 4))
        _label_field(status_wrap, "Status Usaha").pack(anchor="w", pady=(0, 4))
        self.status_var = ctk.StringVar(value=data["status"] or "Aktif")
        self.status_switch = ctk.CTkSegmentedButton(
            status_wrap, values=list(config.STATUS_USAHA), variable=self.status_var,
            height=36, corner_radius=10, fg_color=C["primary_soft"],
            selected_color=C["primary"], selected_hover_color=C["primary_dark"],
            unselected_color=C["primary_soft"], unselected_hover_color=C["primary_soft2"],
            text_color="#FFFFFF", font=font(12, "bold"),
        )
        self.status_switch.pack(anchor="w")

        # --- error & tombol
        self.lbl_error = ctk.CTkLabel(container, text="", font=font(11, "bold"),
                                      text_color=C["red_text"], justify="left",
                                      anchor="w", wraplength=700)
        self.lbl_error.pack(fill="x", pady=(8, 4))
        for entry in (self.e_nama, self.e_pemilik, self.e_nik, self.e_hp, self.e_alamat,
                      self.e_tahun, self.e_lat, self.e_lon, self.e_karyawan,
                      self.e_omzet, self.e_produk):
            entry.bind("<KeyRelease>", lambda _e: self.lbl_error.configure(text=""))

        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack(fill="x")
        ctk.CTkButton(
            actions, text="Batal", height=42, width=110, corner_radius=11,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(12, "bold"), command=self.close,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            actions, text="Simpan Data" if not self.umkm else "Simpan Perubahan",
            height=42, width=160, corner_radius=11, fg_color=C["primary"],
            hover_color=C["primary_dark"], text_color="#FFFFFF", font=font(12, "bold"),
            command=self._save,
        ).pack(side="right")

        self.bind("<Return>", lambda _e: self._save())
        self.after(120, self.e_nama.focus_set)

    # ------------------------------------------------------------------ fields
    def _add_text_field(self, parent: Any, row: int, col: int, label: str,
                        placeholder: str, value: Any = "", span: int = 1) -> ctk.CTkEntry:
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        wrapper.grid(row=row, column=col, columnspan=span, sticky="ew", padx=8, pady=4)
        _label_field(wrapper, label).pack(anchor="w", pady=(0, 4))
        entry = _entry(wrapper, placeholder)
        entry.pack(fill="x")
        if value not in (None, ""):
            entry.insert(0, str(value))
        return entry

    def _add_option_field(self, parent: Any, row: int, col: int, label: str,
                          variable: ctk.StringVar, values: list[str],
                          command: Optional[Callable[[str], None]] = None) -> ctk.CTkOptionMenu:
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        wrapper.grid(row=row, column=col, sticky="ew", padx=8, pady=4)
        _label_field(wrapper, label).pack(anchor="w", pady=(0, 4))
        option = ctk.CTkOptionMenu(
            wrapper, variable=variable, values=values, height=38, corner_radius=10,
            fg_color=C["card_alt"], button_color=C["primary"],
            button_hover_color=C["primary_dark"], text_color=C["navy"],
            dropdown_fg_color=C["card"], dropdown_hover_color=C["primary_soft"],
            dropdown_text_color=C["navy"], font=font(12), dropdown_font=font(11),
            dynamic_resizing=False, command=command,
        )
        option.pack(fill="x")
        return option

    # ---------------------------------------------------------------- events
    def _fill_kelurahan(self, kecamatan_nama: str, selected_id: Optional[int] = None) -> None:
        kec = self.kecamatan_map.get(kecamatan_nama)
        kelurahan = self.ctx.wilayah_repo.list_kelurahan(kec.id if kec else None)
        self.kelurahan_map = {k.nama: k.id for k in kelurahan}
        names = list(self.kelurahan_map) or [""]
        self.kel_combo.configure(values=names)
        chosen = names[0]
        if selected_id:
            for nama, kid in self.kelurahan_map.items():
                if kid == selected_id:
                    chosen = nama
                    break
        self.kelurahan_var.set(chosen)

    def _on_kecamatan_change(self, value: str) -> None:
        self._fill_kelurahan(value)

    def _use_kecamatan_coords(self) -> None:
        kec = self.kecamatan_map.get(self.kecamatan_var.get())
        if not kec:
            return
        self.e_lat.delete(0, "end")
        self.e_lat.insert(0, f"{kec.latitude:.6f}")
        self.e_lon.delete(0, "end")
        self.e_lon.insert(0, f"{kec.longitude:.6f}")

    def _save(self) -> None:
        self.lbl_error.configure(text="")
        nama = self.e_nama.get().strip()
        pemilik = self.e_pemilik.get().strip()
        kategori_id = self.kategori_map.get(self.kategori_var.get())
        kecamatan = self.kecamatan_map.get(self.kecamatan_var.get())
        kelurahan_id = self.kelurahan_map.get(self.kelurahan_var.get())
        tahun_raw = self.e_tahun.get().strip()
        data = {
            "nama_usaha": nama,
            "pemilik": pemilik,
            "nik": self.e_nik.get().strip(),
            "no_hp": self.e_hp.get().strip(),
            "kategori_id": kategori_id,
            "kecamatan_id": kecamatan.id if kecamatan else None,
            "kelurahan_id": kelurahan_id,
            "alamat": self.e_alamat.get().strip(),
            "latitude": parse_koordinat(self.e_lat.get()),
            "longitude": parse_koordinat(self.e_lon.get()),
            "skala": self.skala_var.get(),
            "status": self.status_var.get(),
            "tahun_berdiri": to_int(tahun_raw, 0) if tahun_raw.isdigit() else -1,
            "jumlah_karyawan": to_int(self.e_karyawan.get(), -1),
            "omzet": to_int(self.e_omzet.get(), -1),
            "produk_unggulan": self.e_produk.get().strip(),
            "deskripsi": self.t_deskripsi.get("1.0", "end").strip(),
        }
        try:
            saved_id = self.ctx.umkm.save(data, self.app.user,
                                          self.umkm.id if self.umkm else None)
        except ValidationError as exc:
            self.lbl_error.configure(text="• " + "\n• ".join(exc.errors))
            return
        self.result = saved_id
        if self.on_saved:
            self.on_saved(saved_id)
        self.close()


# ---------------------------------------------------------------------------
# Dialog detail UMKM
# ---------------------------------------------------------------------------
class UmkmDetailDialog(BaseDialog):
    def __init__(self, parent: Any, app: Any, umkm: Umkm,
                 on_edit: Optional[Callable[[Umkm], None]] = None,
                 on_show_map: Optional[Callable[[Umkm], None]] = None) -> None:
        super().__init__(parent, f"SIPETA — Detail {umkm.nama_usaha}", 620, 760)
        self.app = app
        self.umkm = umkm
        self.on_edit = on_edit
        self.on_show_map = on_show_map
        self._build()

    def _build(self) -> None:
        umkm = self.umkm
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=18, pady=16)

        # Header
        card = make_card(container)
        card.pack(fill="both", expand=True)
        head = ctk.CTkFrame(card, fg_color=C["primary_tint"], corner_radius=17)
        head.pack(fill="x", padx=1, pady=1)
        head_inner = ctk.CTkFrame(head, fg_color="transparent")
        head_inner.pack(fill="x", padx=20, pady=16)
        avatar = make_avatar(head_inner, umkm.inisial, umkm.kategori_warna or C["primary"],
                             size=54, font_size=17)
        avatar.pack(side="left", padx=(0, 14))
        title_box = ctk.CTkFrame(head_inner, fg_color="transparent")
        title_box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(title_box, text=umkm.nama_usaha, font=font(19, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(title_box, text=f"{umkm.kategori_nama or '-'} · {umkm.posisi()}",
                     font=font(11), text_color=C["muted"], anchor="w").pack(anchor="w", pady=(2, 0))
        pills = ctk.CTkFrame(head_inner, fg_color="transparent")
        pills.pack(side="right")
        status_pill(pills, umkm.status).pack(side="right", padx=(6, 0))
        skala_pill(pills, umkm.skala).pack(side="right")

        body = ctk.CTkScrollableFrame(
            card, fg_color=C["card"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        body.pack(fill="both", expand=True, padx=14, pady=10)
        body.grid_columnconfigure(0, weight=1, uniform="d")
        body.grid_columnconfigure(1, weight=1, uniform="d")

        rows: list[tuple[str, str, int]] = [
            ("Nama Pemilik", umkm.pemilik or "-", 2),
            ("NIK Pemilik", umkm.nik or "-", 1),
            ("Nomor HP", umkm.no_hp or "-", 1),
            ("Kategori", umkm.kategori_nama or "-", 1),
            ("Skala Usaha", umkm.skala, 1),
            ("Tahun Berdiri", str(umkm.tahun_berdiri or "-"), 1),
            ("Jumlah Karyawan", f"{format_angka(umkm.jumlah_karyawan)} orang", 1),
            ("Omzet per Bulan", format_rupiah(umkm.omzet_bulanan), 1),
            ("Kecamatan", umkm.kecamatan_nama or "-", 1),
            ("Kelurahan", umkm.kelurahan_nama or "-", 1),
            ("Alamat", umkm.alamat or "-", 2),
            ("Koordinat", f"{umkm.latitude:.6f}, {umkm.longitude:.6f}" if umkm.latitude is not None and umkm.longitude is not None else "-", 1),
            ("Tanggal Pendataan", umkm.created_at or "-", 1),
            ("Produk Unggulan", umkm.produk_unggulan or "-", 2),
            ("Deskripsi", umkm.deskripsi or "-", 2),
        ]
        # Susun grid: item span 2 memakai baris sendiri, item lain dua kolom
        r = 0
        i = 0
        while i < len(rows):
            label, value, span = rows[i]
            if span == 2:
                self._detail_item(body, r, 0, label, value, colspan=2)
                r += 1
                i += 1
                continue
            self._detail_item(body, r, 0, label, value)
            if i + 1 < len(rows) and rows[i + 1][2] == 1:
                label2, value2, _ = rows[i + 1]
                self._detail_item(body, r, 1, label2, value2)
                i += 2
            else:
                i += 1
            r += 1

        # Tombol aksi
        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack(fill="x", pady=(10, 0))
        ctk.CTkButton(
            actions, text="Tutup", height=40, width=96, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(12, "bold"), command=self.close,
        ).pack(side="right", padx=(8, 0))
        if getattr(self.app, "can_edit", False):
            ctk.CTkButton(
                actions, text="Ubah Data", height=40, width=120, corner_radius=10,
                fg_color=C["yellow"], hover_color=C["yellow_dark"],
                text_color=C["navy"], font=font(12, "bold"),
                command=self._edit,
            ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            actions, text="Lihat di Peta", height=40, width=130, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"],
            text_color="#FFFFFF", font=font(12, "bold"), command=self._show_map,
        ).pack(side="right")

    def _detail_item(self, parent: Any, row: int, col: int, label: str,
                     value: str, colspan: int = 1) -> None:
        box = ctk.CTkFrame(parent, fg_color=C["card_alt"], corner_radius=10)
        box.grid(row=row, column=col, columnspan=colspan, sticky="ew", padx=6, pady=4)
        ctk.CTkLabel(box, text=label, font=font(10, "bold"),
                     text_color=C["muted"], anchor="w").pack(anchor="w", padx=12, pady=(8, 1))
        ctk.CTkLabel(box, text=str(value), font=font(12, "bold"), text_color=C["navy"],
                     anchor="w", justify="left", wraplength=500).pack(anchor="w", padx=12, pady=(0, 8))

    def _edit(self) -> None:
        callback = self.on_edit
        self.close()
        if callback:
            callback(self.umkm)

    def _show_map(self) -> None:
        callback = self.on_show_map
        self.close()
        if callback:
            callback(self.umkm)


# ---------------------------------------------------------------------------
# Dialog pengguna
# ---------------------------------------------------------------------------
class UserFormDialog(BaseDialog):
    def __init__(self, parent: Any, app: Any,
                 on_created: Optional[Callable[[], None]] = None) -> None:
        super().__init__(parent, "SIPETA — Tambah Pengguna", 480, 620)
        self.app = app
        self.on_created = on_created
        self._build()

    def _build(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=18, pady=16)

        ctk.CTkLabel(container, text="Tambah Pengguna", font=font(19, "bold"),
                     text_color=C["navy"]).pack(anchor="w")
        ctk.CTkLabel(container, text="Akun baru dapat langsung digunakan untuk masuk.",
                     font=font(11), text_color=C["muted"]).pack(anchor="w", pady=(2, 10))

        card = make_card(container)
        card.pack(fill="both", expand=True)
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=16)

        def add(label: str, placeholder: str = "", show: str = "") -> ctk.CTkEntry:
            _label_field(form, label).pack(anchor="w", pady=(6, 4))
            entry = _entry(form, placeholder, show=show)
            entry.pack(fill="x")
            return entry

        self.e_username = add("Username *", "contoh: operator2")
        self.e_nama = add("Nama Lengkap *", "Nama pengguna")
        _label_field(form, "Peran *").pack(anchor="w", pady=(10, 4))
        self.role_var = ctk.StringVar(value="operator")
        ctk.CTkOptionMenu(
            form, variable=self.role_var, values=list(config.ROLE_PILIHAN),
            height=38, corner_radius=10, fg_color=C["card_alt"],
            button_color=C["primary"], button_hover_color=C["primary_dark"],
            text_color=C["navy"], dropdown_fg_color=C["card"],
            dropdown_hover_color=C["primary_soft"], dropdown_text_color=C["navy"],
            font=font(12), dropdown_font=font(11), dynamic_resizing=False,
        ).pack(fill="x")
        self.e_password = add("Password *", "Minimal 6 karakter", show="•")
        self.e_confirm = add("Ulangi Password *", "Ketik ulang password", show="•")

        self.lbl_error = ctk.CTkLabel(container, text="", font=font(11, "bold"),
                                      text_color=C["red_text"], justify="left",
                                      anchor="w", wraplength=420)
        self.lbl_error.pack(fill="x", pady=(8, 4))
        for entry in (self.e_username, self.e_nama, self.e_password, self.e_confirm):
            entry.bind("<KeyRelease>", lambda _e: self.lbl_error.configure(text=""))

        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack(fill="x")
        ctk.CTkButton(
            actions, text="Batal", height=40, width=96, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(12, "bold"), command=self.close,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            actions, text="Simpan Pengguna", height=40, width=150, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"],
            text_color="#FFFFFF", font=font(12, "bold"), command=self._save,
        ).pack(side="right")

    def _save(self) -> None:
        self.lbl_error.configure(text="")
        username = self.e_username.get().strip().lower()
        nama = self.e_nama.get().strip()
        password = self.e_password.get()
        if password != self.e_confirm.get():
            self.lbl_error.configure(text="• Konfirmasi password tidak sama.")
            return
        try:
            self.app.ctx.auth.create_user(self.app.user, username, nama,
                                          self.role_var.get(), password)
        except ValidationError as exc:
            self.lbl_error.configure(text="• " + "\n• ".join(exc.errors))
            return
        self.result = True
        if self.on_created:
            self.on_created()
        self.close()


class ResetPasswordDialog(BaseDialog):
    def __init__(self, parent: Any, app: Any, target: User,
                 on_done: Optional[Callable[[], None]] = None) -> None:
        super().__init__(parent, "SIPETA — Reset Password", 440, 380)
        self.app = app
        self.target = target
        self.on_done = on_done
        self._build()

    def _build(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=18, pady=16)
        ctk.CTkLabel(container, text="Reset Password", font=font(18, "bold"),
                     text_color=C["navy"]).pack(anchor="w")
        ctk.CTkLabel(container, text=f"Pengguna: {self.target.nama} (@{self.target.username})",
                     font=font(11), text_color=C["muted"]).pack(anchor="w", pady=(2, 10))
        card = make_card(container)
        card.pack(fill="both", expand=True)
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=16)
        _label_field(form, "Password Baru *").pack(anchor="w", pady=(0, 4))
        self.e_password = _entry(form, "Minimal 6 karakter", show="•")
        self.e_password.pack(fill="x")
        _label_field(form, "Ulangi Password *").pack(anchor="w", pady=(10, 4))
        self.e_confirm = _entry(form, "Ketik ulang password", show="•")
        self.e_confirm.pack(fill="x")
        self.lbl_error = ctk.CTkLabel(container, text="", font=font(11, "bold"),
                                      text_color=C["red_text"], anchor="w")
        self.lbl_error.pack(fill="x", pady=(8, 2))
        for entry in (self.e_password, self.e_confirm):
            entry.bind("<KeyRelease>", lambda _e: self.lbl_error.configure(text=""))
        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack(fill="x")
        ctk.CTkButton(
            actions, text="Batal", height=38, width=90, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(12, "bold"), command=self.close,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            actions, text="Simpan Password", height=38, width=150, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"],
            text_color="#FFFFFF", font=font(12, "bold"), command=self._save,
        ).pack(side="right")

    def _save(self) -> None:
        self.lbl_error.configure(text="")
        pwd = self.e_password.get()
        if pwd != self.e_confirm.get():
            self.lbl_error.configure(text="• Konfirmasi password tidak sama.")
            return
        try:
            self.app.ctx.auth.reset_password(self.app.user, self.target.id, pwd)
        except ValidationError as exc:
            self.lbl_error.configure(text="• " + "\n• ".join(exc.errors))
            return
        self.result = True
        if self.on_done:
            self.on_done()
        self.close()


class ActivityDialog(BaseDialog):
    """Menampilkan riwayat aktivitas pengguna."""

    def __init__(self, parent: Any, app: Any) -> None:
        super().__init__(parent, "SIPETA — Aktivitas Terbaru", 520, 600)
        self.app = app
        self._build()

    def _build(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=18, pady=16)
        ctk.CTkLabel(container, text="Aktivitas Terbaru", font=font(19, "bold"),
                     text_color=C["navy"]).pack(anchor="w")
        ctk.CTkLabel(container, text="Catatan aktivitas pengguna di aplikasi SIPETA.",
                     font=font(11), text_color=C["muted"]).pack(anchor="w", pady=(2, 10))
        card = make_card(container)
        card.pack(fill="both", expand=True)
        list_frame = ctk.CTkScrollableFrame(
            card, fg_color=C["card"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        list_frame.pack(fill="both", expand=True, padx=12, pady=10)
        logs = self.app.ctx.log_repo.recent(40)
        if not logs:
            ctk.CTkLabel(list_frame, text="Belum ada aktivitas.", font=font(12),
                         text_color=C["muted"]).pack(pady=20)
        palette = [C["primary"], C["blue"], C["orange"], C["purple"], C["green"]]
        for index, log in enumerate(logs):
            row = ctk.CTkFrame(list_frame, fg_color=C["card_alt"], corner_radius=10)
            row.pack(fill="x", pady=4)
            color = palette[index % len(palette)]
            badge = make_avatar(row, (log.username or "S")[:1].upper(), color,
                                size=32, font_size=12)
            badge.pack(side="left", padx=(10, 10), pady=8)
            text_box = ctk.CTkFrame(row, fg_color="transparent")
            text_box.pack(side="left", fill="x", expand=True, pady=6)
            ctk.CTkLabel(text_box, text=f"{log.username} · {log.aksi}",
                         font=font(11, "bold"), text_color=C["navy"],
                         anchor="w").pack(anchor="w")
            ctk.CTkLabel(text_box, text=log.keterangan or "-", font=font(10),
                         text_color=C["muted"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(row, text=time_ago(log.waktu), font=font(9),
                         text_color=C["muted"]).pack(side="right", padx=12)
        ctk.CTkButton(
            container, text="Tutup", height=40, width=96, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(12, "bold"), command=self.close,
        ).pack(anchor="e", pady=(10, 0))
