"""Modal form Tambah / Edit data UMKM dengan upload foto & pemilih koordinat peta."""

from __future__ import annotations

from tkinter import filedialog, messagebox
from typing import TYPE_CHECKING, Callable, Optional

import customtkinter as ctk

import config
from models.umkm import UMKM
from utils.image_utils import load_resized_image, save_umkm_photo
from utils.scrolling import make_scrollable_frame
from utils.validators import parse_float, parse_int
from views.map_picker_modal import MapPickerModal

if TYPE_CHECKING:
    from views.main_window import MainWindow


class UMKMFormModal(ctk.CTkToplevel):
    """Dialog scrollable responsif untuk menambah atau memperbarui data UMKM."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        app: "MainWindow",
        umkm: Optional[UMKM] = None,
        initial_lat: Optional[float] = None,
        initial_lng: Optional[float] = None,
        on_saved: Optional[Callable[[UMKM], None]] = None,
    ) -> None:
        super().__init__(master)
        self.app = app
        self.theme = app.theme
        self._editing = umkm
        self._on_saved = on_saved
        self._foto_path = umkm.foto_path if umkm else ""
        self._selected_new_photo: Optional[str] = None

        c = self.theme.colors
        is_edit = umkm is not None
        self.title(f"{'Edit Data UMKM' if is_edit else 'Tambah UMKM Baru'} - {config.APP_CITY}")
        self.geometry("760x680")
        self.minsize(640, 520)
        self.configure(fg_color=c["bg"])
        self.grab_set()
        self.transient(master.winfo_toplevel())

        self._kategori_list = app.kategori_repo.get_all()
        self._kecamatan_list = app.wilayah_repo.get_all()
        self._kat_by_name = {k.nama: k for k in self._kategori_list}
        self._kec_by_name = {w.nama: w for w in self._kecamatan_list}

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        head = ctk.CTkFrame(self, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=0)
        head.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(
            head,
            text=f"{'✏ Edit Data UMKM' if is_edit else '➕ Tambah UMKM Baru'}",
            font=(config.FONT_FAMILY, 16, "bold"),
            text_color=c["text"],
        ).pack(anchor="w", padx=22, pady=(12, 2))
        ctk.CTkLabel(
            head,
            text="Kolom bertanda (*) wajib diisi dengan benar.",
            font=(config.FONT_FAMILY, 10),
            text_color=c["text_muted"],
        ).pack(anchor="w", padx=22, pady=(0, 10))

        # Body Scrollable
        self.scroll = make_scrollable_frame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        self.scroll.grid_columnconfigure((0, 1), weight=1)

        def field(row: int, col: int, label: str, placeholder: str = "", colspan: int = 1) -> ctk.CTkEntry:
            wrap = ctk.CTkFrame(self.scroll, fg_color="transparent")
            wrap.grid(row=row, column=col, columnspan=colspan, sticky="ew", padx=8, pady=6)
            ctk.CTkLabel(wrap, text=label, font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", pady=(0, 3))
            ent = ctk.CTkEntry(wrap, placeholder_text=placeholder, height=36, corner_radius=8)
            ent.pack(fill="x")
            return ent

        def combo(row: int, col: int, label: str, values: list[str]) -> ctk.CTkOptionMenu:
            wrap = ctk.CTkFrame(self.scroll, fg_color="transparent")
            wrap.grid(row=row, column=col, sticky="ew", padx=8, pady=6)
            ctk.CTkLabel(wrap, text=label, font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", pady=(0, 3))
            opt = ctk.CTkOptionMenu(
                wrap, values=values or ["-"], height=36, corner_radius=8,
                fg_color=c["surface"], button_color=c["primary"], button_hover_color=c["primary_hover"],
                text_color=c["text"],
            )
            opt.pack(fill="x")
            return opt

        # Baris 0-2: Identitas
        self.ent_kode = field(0, 0, "Kode UMKM *", "PS-043")
        self.ent_nama = field(0, 1, "Nama Usaha *", "Contoh: Kedai Kopi Merdeka")
        self.ent_pemilik = field(1, 0, "Nama Pemilik *", "Nama lengkap pemilik")
        self.ent_hp = field(1, 1, "No. HP / WhatsApp", "0812-xxxx-xxxx")

        kat_names = [k.nama for k in self._kategori_list]
        kec_names = [w.nama for w in self._kecamatan_list]
        self.opt_kategori = combo(2, 0, "Kategori Usaha *", kat_names)
        self.opt_kecamatan = combo(2, 1, "Kecamatan *", kec_names)

        self.opt_skala = combo(3, 0, "Skala Usaha *", list(config.SKALA_USAHA_LIST))
        self.opt_status = combo(3, 1, "Status Usaha *", list(config.STATUS_USAHA_LIST))

        # Baris 4-5: Lokasi
        self.ent_alamat = field(4, 0, "Alamat Lengkap *", "Jl. Merdeka No. ...", colspan=2)
        self.ent_kelurahan = field(5, 0, "Kelurahan", "Contoh: Dwikora")
        self.ent_jam = field(5, 1, "Jam Operasional", "08:00 - 21:00")

        # Baris 6: Koordinat + Tombol Picker
        coord_card = ctk.CTkFrame(self.scroll, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=12)
        coord_card.grid(row=6, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        coord_card.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(
            coord_card, text="📍 Koordinat Geografis (Kota Pematangsiantar)",
            font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"],
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=12, pady=(10, 4))

        self.ent_lat = ctk.CTkEntry(coord_card, placeholder_text="2.959500", height=36, corner_radius=8)
        self.ent_lat.grid(row=1, column=0, sticky="ew", padx=(12, 6), pady=(0, 12))
        self.ent_lng = ctk.CTkEntry(coord_card, placeholder_text="99.068700", height=36, corner_radius=8)
        self.ent_lng.grid(row=1, column=1, sticky="ew", padx=6, pady=(0, 12))
        ctk.CTkButton(
            coord_card,
            text="🗺 Pilih dari Peta",
            height=36,
            corner_radius=8,
            fg_color=c["accent"],
            hover_color=c["accent_hover"],
            command=self._open_map_picker,
        ).grid(row=1, column=2, padx=(6, 12), pady=(0, 12))

        # Baris 7-8: Bisnis
        self.ent_omzet = field(7, 0, "Estimasi Omzet / Bulan (Rp)", "15000000")
        self.ent_karyawan = field(7, 1, "Jumlah Karyawan", "3")
        self.ent_tahun = field(8, 0, "Tahun Berdiri", "2020")
        self.ent_nib = field(8, 1, "Nomor Induk Berusaha (NIB)", "Opsional")

        # Deskripsi
        desc_wrap = ctk.CTkFrame(self.scroll, fg_color="transparent")
        desc_wrap.grid(row=9, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        ctk.CTkLabel(desc_wrap, text="Deskripsi Singkat Usaha", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", pady=(0, 3))
        self.txt_deskripsi = ctk.CTkTextbox(desc_wrap, height=78, corner_radius=8, border_width=1, border_color=c["border"])
        self.txt_deskripsi.pack(fill="x")

        # Foto Usaha
        photo_card = ctk.CTkFrame(self.scroll, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=12)
        photo_card.grid(row=10, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        photo_card.grid_columnconfigure(1, weight=1)
        self._photo_preview = ctk.CTkLabel(photo_card, text="", width=140, height=90)
        self._photo_preview.grid(row=0, column=0, rowspan=2, padx=12, pady=10)
        ctk.CTkLabel(photo_card, text="Foto Tempat / Produk Usaha (Opsional)", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).grid(row=0, column=1, sticky="sw", padx=6, pady=(12, 2))
        btn_photo_row = ctk.CTkFrame(photo_card, fg_color="transparent")
        btn_photo_row.grid(row=1, column=1, sticky="nw", padx=6, pady=(2, 10))
        ctk.CTkButton(btn_photo_row, text="📁 Pilih Foto", height=32, width=110, command=self._choose_photo, fg_color=c["primary"], hover_color=c["primary_hover"]).pack(side="left")
        ctk.CTkButton(btn_photo_row, text="Hapus Foto", height=32, width=96, command=self._clear_photo, fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"]).pack(side="left", padx=8)

        # Footer Tombol
        footer = ctk.CTkFrame(self, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=0)
        footer.grid(row=2, column=0, sticky="ew")
        ctk.CTkButton(
            footer, text="Batal", height=38, width=110, corner_radius=8,
            fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"],
            command=self.destroy,
        ).pack(side="right", padx=(8, 18), pady=12)
        ctk.CTkButton(
            footer,
            text="💾 Simpan Perubahan" if is_edit else "💾 Simpan UMKM Baru",
            height=38, corner_radius=8,
            font=(config.FONT_FAMILY, 12, "bold"),
            fg_color=c["primary"], hover_color=c["primary_hover"],
            command=self._save,
        ).pack(side="right", pady=12)

        # Pre-fill data
        if is_edit and umkm:
            self.ent_kode.insert(0, umkm.kode)
            self.ent_nama.insert(0, umkm.nama_usaha)
            self.ent_pemilik.insert(0, umkm.nama_pemilik)
            self.ent_hp.insert(0, umkm.no_hp)
            if umkm.kategori_nama in kat_names:
                self.opt_kategori.set(umkm.kategori_nama)
            if umkm.kecamatan_nama in kec_names:
                self.opt_kecamatan.set(umkm.kecamatan_nama)
            self.opt_skala.set(umkm.skala_usaha)
            self.opt_status.set(umkm.status)
            self.ent_alamat.insert(0, umkm.alamat)
            self.ent_kelurahan.insert(0, umkm.kelurahan)
            self.ent_jam.insert(0, umkm.jam_operasional)
            self.ent_lat.insert(0, f"{umkm.latitude:.6f}")
            self.ent_lng.insert(0, f"{umkm.longitude:.6f}")
            self.ent_omzet.insert(0, f"{umkm.omzet_bulanan:.0f}")
            self.ent_karyawan.insert(0, str(umkm.jumlah_karyawan))
            self.ent_tahun.insert(0, str(umkm.tahun_berdiri))
            self.ent_nib.insert(0, umkm.nib)
            self.txt_deskripsi.insert("1.0", umkm.deskripsi)
        else:
            self.ent_kode.insert(0, app.umkm_repo.generate_next_kode())
            self.ent_jam.insert(0, "08:00 - 21:00")
            self.ent_lat.insert(0, f"{(initial_lat or config.DEFAULT_LAT):.6f}")
            self.ent_lng.insert(0, f"{(initial_lng or config.DEFAULT_LNG):.6f}")
            self.ent_omzet.insert(0, "10000000")
            self.ent_karyawan.insert(0, "2")
            self.ent_tahun.insert(0, "2024")

        self._render_photo_preview(self._foto_path)
        self.app.scroll_controller.register_frame(self.scroll)

    def _render_photo_preview(self, path: str) -> None:
        pil = load_resized_image(path, (140, 90), rounded=True)
        if pil is not None:
            self._preview_img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(140, 90))
            self._photo_preview.configure(image=self._preview_img, text="")

    def _choose_photo(self) -> None:
        chosen = filedialog.askopenfilename(
            parent=self,
            title="Pilih Foto Usaha",
            filetypes=[("Gambar", "*.png *.jpg *.jpeg *.webp *.bmp")],
        )
        if chosen:
            self._selected_new_photo = chosen
            self._render_photo_preview(chosen)

    def _clear_photo(self) -> None:
        self._selected_new_photo = None
        self._foto_path = ""
        self._render_photo_preview("")

    def _open_map_picker(self) -> None:
        _, lat = parse_float(self.ent_lat.get(), config.DEFAULT_LAT)
        _, lng = parse_float(self.ent_lng.get(), config.DEFAULT_LNG)
        tile = self.app.settings_repo.get("map_tile", "OpenStreetMap")

        def apply_coords(new_lat: float, new_lng: float) -> None:
            self.ent_lat.delete(0, "end")
            self.ent_lat.insert(0, f"{new_lat:.6f}")
            self.ent_lng.delete(0, "end")
            self.ent_lng.insert(0, f"{new_lng:.6f}")

        MapPickerModal(self, self.theme, initial_lat=lat, initial_lng=lng, tile_name=tile, on_picked=apply_coords)

    def _save(self) -> None:
        ok_lat, lat = parse_float(self.ent_lat.get(), 0.0)
        ok_lng, lng = parse_float(self.ent_lng.get(), 0.0)
        ok_omzet, omzet = parse_float(self.ent_omzet.get(), 0.0)
        ok_kar, kar = parse_int(self.ent_karyawan.get(), 0)
        ok_thn, thn = parse_int(self.ent_tahun.get(), 2020)

        if not (ok_lat and ok_lng):
            messagebox.showerror("Validasi Gagal", "Koordinat latitude dan longitude harus berupa angka.", parent=self)
            return
        if not (ok_omzet and ok_kar and ok_thn):
            messagebox.showerror("Validasi Gagal", "Omzet, jumlah karyawan, dan tahun berdiri harus berupa angka valid.", parent=self)
            return

        kat = self._kat_by_name.get(self.opt_kategori.get())
        kec = self._kec_by_name.get(self.opt_kecamatan.get())
        if kat is None or kec is None or kat.id is None or kec.id is None:
            messagebox.showerror("Validasi Gagal", "Kategori dan kecamatan wajib dipilih.", parent=self)
            return

        kode = self.ent_kode.get().strip().upper()
        foto_saved = self._foto_path
        if self._selected_new_photo:
            try:
                foto_saved = save_umkm_photo(self._selected_new_photo, kode or "umkm")
            except Exception as exc:
                messagebox.showwarning("Foto Gagal Disimpan", f"Foto dilewati: {exc}", parent=self)

        entity = UMKM(
            entity_id=self._editing.id if self._editing else None,
            kode=kode,
            nama_usaha=self.ent_nama.get(),
            nama_pemilik=self.ent_pemilik.get(),
            kategori_id=kat.id,
            kecamatan_id=kec.id,
            skala_usaha=self.opt_skala.get(),
            alamat=self.ent_alamat.get(),
            kelurahan=self.ent_kelurahan.get(),
            no_hp=self.ent_hp.get(),
            jam_operasional=self.ent_jam.get(),
            status=self.opt_status.get(),
            latitude=lat,
            longitude=lng,
            omzet_bulanan=omzet,
            jumlah_karyawan=kar,
            tahun_berdiri=thn,
            nib=self.ent_nib.get(),
            deskripsi=self.txt_deskripsi.get("1.0", "end").strip(),
            foto_path=foto_saved,
            tanggal_input=self._editing.tanggal_input if self._editing else "",
        )

        errors = entity.validate()
        if errors:
            messagebox.showerror("Periksa Data Anda", "\n".join(f"• {e}" for e in errors), parent=self)
            return

        try:
            if self._editing:
                saved = self.app.umkm_repo.update(entity)
                self.app.auth_service.log_action("UPDATE", "Data UMKM", f"Memperbarui {saved.display_summary()}.")
            else:
                saved = self.app.umkm_repo.create(entity)
                self.app.auth_service.log_action("CREATE", "Data UMKM", f"Menambahkan {saved.display_summary()}.")
        except Exception as exc:
            msg = str(exc)
            if "UNIQUE" in msg.upper():
                msg = f"Kode UMKM '{kode}' sudah digunakan. Gunakan kode lain."
            messagebox.showerror("Gagal Menyimpan", msg, parent=self)
            return

        if self._on_saved:
            self._on_saved(saved)
        self.destroy()
