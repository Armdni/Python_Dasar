"""Halaman Pengaturan Sistem, Backup/Restore SQLite & Informasi Arsitektur OOP."""

from __future__ import annotations

from tkinter import filedialog, messagebox
from typing import TYPE_CHECKING

import customtkinter as ctk

import config
from services.backup_service import BackupService
from utils.scrolling import make_scrollable_frame
from utils.validators import parse_float, parse_int
from views.base_view import BaseView
from views.components.widgets import CardFrame, show_toast

if TYPE_CHECKING:
    from views.main_window import MainWindow


class SettingsView(BaseView):
    """Pengaturan tampilan, peta default, cadangan database, dan dokumentasi OOP."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._backup_service = BackupService(app.db)
        c = self.theme.colors

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.scroll = make_scrollable_frame(self, fg_color="transparent")
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure((0, 1), weight=1)
        self.scrollable_frame = self.scroll

        # Kartu Tampilan & Layar
        self.ui_card = CardFrame(self.scroll, self.theme)
        self.ui_card.grid(row=0, column=0, sticky="nsew", padx=(4, 6), pady=(0, 12))
        ctk.CTkLabel(self.ui_card, text="🎨 Tampilan & Layar", font=(config.FONT_FAMILY, 14, "bold"), text_color=c["text"]).pack(anchor="w", padx=18, pady=(14, 10))

        self.btn_theme = ctk.CTkButton(
            self.ui_card,
            text="Ganti ke Mode Gelap" if not self.theme.is_dark else "Ganti ke Mode Terang",
            height=38, corner_radius=8, fg_color=c["primary"], hover_color=c["primary_hover"],
            command=self._toggle_theme,
        )
        self.btn_theme.pack(fill="x", padx=18, pady=5)

        ctk.CTkButton(
            self.ui_card,
            text="⛶ Toggle Fullscreen (F11 / Esc)",
            height=38, corner_radius=8, fg_color=c["accent"], hover_color=c["accent_hover"],
            command=self.app.toggle_fullscreen,
        ).pack(fill="x", padx=18, pady=(5, 16))

        # Kartu Konfigurasi Peta Default
        self.map_card = CardFrame(self.scroll, self.theme)
        self.map_card.grid(row=0, column=1, sticky="nsew", padx=(6, 4), pady=(0, 12))
        ctk.CTkLabel(self.map_card, text="🗺 Peta Default Kota Pematangsiantar", font=(config.FONT_FAMILY, 14, "bold"), text_color=c["text"]).pack(anchor="w", padx=18, pady=(14, 8))

        grid_m = ctk.CTkFrame(self.map_card, fg_color="transparent")
        grid_m.pack(fill="x", padx=18, pady=(0, 8))
        grid_m.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(grid_m, text="Latitude", font=(config.FONT_FAMILY, 10, "bold")).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(grid_m, text="Longitude", font=(config.FONT_FAMILY, 10, "bold")).grid(row=0, column=1, sticky="w", padx=6)
        ctk.CTkLabel(grid_m, text="Zoom (10-18)", font=(config.FONT_FAMILY, 10, "bold")).grid(row=0, column=2, sticky="w")

        self.ent_lat = ctk.CTkEntry(grid_m, height=34, corner_radius=8)
        self.ent_lat.grid(row=1, column=0, sticky="ew", pady=(2, 6))
        self.ent_lng = ctk.CTkEntry(grid_m, height=34, corner_radius=8)
        self.ent_lng.grid(row=1, column=1, sticky="ew", padx=6, pady=(2, 6))
        self.ent_zoom = ctk.CTkEntry(grid_m, height=34, corner_radius=8)
        self.ent_zoom.grid(row=1, column=2, sticky="ew", pady=(2, 6))

        ctk.CTkLabel(self.map_card, text="Penyedia Peta (Tile Server)", font=(config.FONT_FAMILY, 10, "bold")).pack(anchor="w", padx=18)
        self.opt_tile = ctk.CTkOptionMenu(self.map_card, values=list(config.TILE_SERVERS.keys()), height=34, corner_radius=8)
        self.opt_tile.pack(fill="x", padx=18, pady=(2, 10))
        ctk.CTkButton(self.map_card, text="💾 Simpan Pengaturan Peta", height=36, corner_radius=8, fg_color=c["primary"], hover_color=c["primary_hover"], command=self._save_map_settings).pack(fill="x", padx=18, pady=(0, 14))

        # Kartu Backup & Restore Database
        self.db_card = CardFrame(self.scroll, self.theme)
        self.db_card.grid(row=1, column=0, columnspan=2, sticky="ew", padx=4, pady=(0, 12))
        ctk.CTkLabel(self.db_card, text="🗄 Manajemen Database SQLite", font=(config.FONT_FAMILY, 14, "bold"), text_color=c["text"]).pack(anchor="w", padx=18, pady=(14, 2))
        self.db_info_lbl = ctk.CTkLabel(self.db_card, text=f"Lokasi: {config.DB_PATH}", font=(config.FONT_FAMILY, 10), text_color=c["text_muted"])
        self.db_info_lbl.pack(anchor="w", padx=18, pady=(0, 12))

        b_row = ctk.CTkFrame(self.db_card, fg_color="transparent")
        b_row.pack(fill="x", padx=18, pady=(0, 16))
        self.btn_backup = ctk.CTkButton(b_row, text="💾 Backup Database", height=38, corner_radius=8, fg_color=c["success"], hover_color="#059669", command=self._do_backup)
        self.btn_backup.pack(side="left", padx=(0, 8))
        self.btn_restore = ctk.CTkButton(b_row, text="♻ Restore Database", height=38, corner_radius=8, fg_color=c["warning"], hover_color="#D97706", text_color="#0F172A", command=self._do_restore)
        self.btn_restore.pack(side="left", padx=8)
        self.btn_reset = ctk.CTkButton(b_row, text="⚠ Reset Data Demo Siantar", height=38, corner_radius=8, fg_color=c["danger"], hover_color=c["danger_hover"], command=self._do_reset_demo)
        self.btn_reset.pack(side="left", padx=8)

        # Kartu Informasi Arsitektur OOP & Pintasan
        self.about_card = CardFrame(self.scroll, self.theme)
        self.about_card.grid(row=2, column=0, columnspan=2, sticky="ew", padx=4, pady=(0, 16))
        ctk.CTkLabel(self.about_card, text="ℹ Tentang Aplikasi & Penerapan OOP (Untuk Penilaian Dosen)", font=(config.FONT_FAMILY, 14, "bold"), text_color=c["text"]).pack(anchor="w", padx=18, pady=(14, 6))
        oop_text = (
            f"{config.APP_NAME} v{config.APP_VERSION}\n"
            f"• Abstraction: BaseEntity (models/base.py), BaseRepository (database/repositories.py), BaseExporter (services/export_service.py), BaseView (views/base_view.py).\n"
            f"• Inheritance: UMKM, KategoriUsaha, Kecamatan, User, ActivityLog mewarisi BaseEntity; CSV/Excel/PDF/LeafletHTMLExporter mewarisi BaseExporter.\n"
            f"• Polymorphism: Method validate(), to_dict(), display_summary(), export(), refresh(), apply_theme() bekerja seragam lintas subclass.\n"
            f"• Encapsulation: Atribut privat/terlindungi (_id, _password_hash, _omzet_bulanan, dll.) dengan validasi @property getter/setter.\n"
            f"• Design Patterns: Singleton (DatabaseManager), Repository Pattern, Observer Pattern (ThemeManager), Layered/MVC Architecture.\n"
            f"• Pintasan Keyboard: F11 (Fullscreen), Esc (Keluar Fullscreen), Ctrl+F (Pencarian Cepat Data UMKM)."
        )
        ctk.CTkLabel(self.about_card, text=oop_text, font=(config.FONT_FAMILY, 11), text_color=c["text_muted"], justify="left", anchor="w", wraplength=900).pack(anchor="w", padx=18, pady=(0, 16))

    @property
    def page_title(self) -> str:
        return "Pengaturan Sistem"

    @property
    def page_subtitle(self) -> str:
        return "Preferensi tampilan, konfigurasi peta default, backup database & info arsitektur OOP"

    def refresh(self) -> None:
        self.btn_theme.configure(
            text="☀ Ganti ke Mode Terang" if self.theme.is_dark else "🌙 Ganti ke Mode Gelap"
        )
        self.ent_lat.delete(0, "end")
        self.ent_lat.insert(0, self.app.settings_repo.get("map_center_lat", str(config.DEFAULT_LAT)))
        self.ent_lng.delete(0, "end")
        self.ent_lng.insert(0, self.app.settings_repo.get("map_center_lng", str(config.DEFAULT_LNG)))
        self.ent_zoom.delete(0, "end")
        self.ent_zoom.insert(0, self.app.settings_repo.get("map_zoom", str(config.DEFAULT_ZOOM)))
        tile = self.app.settings_repo.get("map_tile", "OpenStreetMap")
        if tile in config.TILE_SERVERS:
            self.opt_tile.set(tile)

        can_bk = self.app.auth_service.can("backup:manage")
        state = "normal" if can_bk else "disabled"
        for b in (self.btn_backup, self.btn_restore, self.btn_reset):
            b.configure(state=state)

        size_kb = config.DB_PATH.stat().st_size / 1024 if config.DB_PATH.exists() else 0.0
        self.db_info_lbl.configure(text=f"Lokasi: {config.DB_PATH}  •  Ukuran: {size_kb:.1f} KB  •  Total UMKM: {self.app.umkm_repo.count_all()}")

    def _toggle_theme(self) -> None:
        self.app.toggle_theme()
        self.refresh()

    def _save_map_settings(self) -> None:
        ok_lat, lat = parse_float(self.ent_lat.get(), config.DEFAULT_LAT)
        ok_lng, lng = parse_float(self.ent_lng.get(), config.DEFAULT_LNG)
        ok_z, zoom = parse_int(self.ent_zoom.get(), config.DEFAULT_ZOOM)
        if not (ok_lat and ok_lng and ok_z):
            messagebox.showerror("Validasi Gagal", "Nilai koordinat dan zoom harus berupa angka.", parent=self)
            return
        zoom = max(10, min(18, zoom))
        self.app.settings_repo.set("map_center_lat", f"{lat:.6f}")
        self.app.settings_repo.set("map_center_lng", f"{lng:.6f}")
        self.app.settings_repo.set("map_zoom", str(zoom))
        self.app.settings_repo.set("map_tile", self.opt_tile.get())
        show_toast(self, "Pengaturan peta default berhasil disimpan.", "success")

    def _do_backup(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self,
            initialdir=str(config.BACKUPS_DIR),
            initialfile="backup_umkm_siantar.db",
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db")],
            title="Simpan Backup Database",
        )
        if not path:
            return
        try:
            saved = self._backup_service.backup(path)
            self.app.auth_service.log_action("BACKUP", "Database", f"Backup disimpan ke {saved.name}.")
            show_toast(self, f"Backup berhasil: {saved.name}", "success")
        except Exception as exc:
            messagebox.showerror("Gagal Backup", str(exc), parent=self)

    def _do_restore(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            initialdir=str(config.BACKUPS_DIR),
            filetypes=[("SQLite Database", "*.db")],
            title="Pilih File Backup Database",
        )
        if not path:
            return
        if not messagebox.askyesno("Konfirmasi Restore", "Database aktif akan diganti dengan file backup ini. Lanjutkan?", parent=self):
            return
        try:
            self._backup_service.restore(path)
            self.app.auth_service.log_action("RESTORE", "Database", f"Restore database dari {path}.")
            self.refresh()
            show_toast(self, "Database berhasil dipulihkan.", "success")
        except Exception as exc:
            messagebox.showerror("Gagal Restore", str(exc), parent=self)

    def _do_reset_demo(self) -> None:
        if not messagebox.askyesno("Konfirmasi Reset", "Seluruh data UMKM saat ini akan dikembalikan ke 42 data awal Kota Pematangsiantar. Lanjutkan?", parent=self):
            return
        self._backup_service.reset_demo_data()
        self.app.auth_service.log_action("SEED", "Database", "Reset data UMKM ke 42 data demo Pematangsiantar.")
        self.refresh()
        show_toast(self, "Data demo Kota Pematangsiantar dipulihkan.", "success")

    def apply_theme(self) -> None:
        for card in (self.ui_card, self.map_card, self.db_card, self.about_card):
            card.apply_theme()
        self.btn_theme.configure(
            text="☀ Ganti ke Mode Terang" if self.theme.is_dark else "🌙 Ganti ke Mode Gelap"
        )
