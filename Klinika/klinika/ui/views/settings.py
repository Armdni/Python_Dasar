"""Halaman Pengaturan: profil klinik, pencadangan/pemulihan database, dan informasi aplikasi."""
import sqlite3
from datetime import date
from tkinter import filedialog

import customtkinter as ctk

from ...config import APP_NAME, APP_VERSION
from ..theme import CARD, MUTED, PRIMARY, TEXT, font
from ..widgets import (
    BaseView, Card, MicroscopeLogo, ask_confirm, danger_button, entry, field_box, primary_button, show_error,
    show_info, warning_button, wrapped_label,
)


class SettingsView(BaseView):
    page_key = "pengaturan"

    def build(self, **kwargs):
        values = self.svc.settings.get_all()
        self._build_profile(values)
        self._build_backup()
        self._build_about()

    # ---------------------------------------------------------------- profil klinik
    def _build_profile(self, values):
        card = Card(self.body)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        body = card.body
        body.grid_columnconfigure(0, weight=1, uniform="prof")
        body.grid_columnconfigure(1, weight=1, uniform="prof")

        header = ctk.CTkFrame(body, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(header, text="🏥  Profil Klinik", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(header, text="Informasi ini ditampilkan di dasbor dan dapat dicantumkan pada laporan.",
                     font=font(11), text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 0))

        name_box = field_box(body, "Nama Klinik", row=1, col=0, padx=(0, 12))
        self.name_e = entry(name_box, "Nama klinik")
        self.name_e.insert(0, values.get("clinic_name", ""))
        self.name_e.grid(row=1, column=0, sticky="ew")

        tag_box = field_box(body, "Tagline", row=1, col=1)
        self.tag_e = entry(tag_box, "Slogan singkat klinik")
        self.tag_e.insert(0, values.get("clinic_tagline", ""))
        self.tag_e.grid(row=1, column=0, sticky="ew")

        addr_box = field_box(body, "Alamat", row=2, col=0, padx=(0, 12))
        self.addr_e = entry(addr_box, "Alamat lengkap klinik")
        self.addr_e.insert(0, values.get("clinic_address", ""))
        self.addr_e.grid(row=1, column=0, sticky="ew")

        phone_box = field_box(body, "Telepon", row=2, col=1)
        self.phone_e = entry(phone_box, "Nomor telepon klinik")
        self.phone_e.insert(0, values.get("clinic_phone", ""))
        self.phone_e.grid(row=1, column=0, sticky="ew")

        actions = ctk.CTkFrame(body, fg_color="transparent")
        actions.grid(row=3, column=0, columnspan=2, sticky="ew")
        primary_button(actions, "💾  Simpan Profil", command=self._save_profile, width=190).pack(side="right")

    def _save_profile(self):
        data = {
            "clinic_name": self.name_e.get(), "clinic_tagline": self.tag_e.get(),
            "clinic_address": self.addr_e.get(), "clinic_phone": self.phone_e.get(),
        }
        if not data["clinic_name"].strip():
            show_error(self.app, "Profil Belum Lengkap", "Nama klinik tidak boleh kosong.")
            return
        self.svc.settings.save_profile(data)
        self.toast("Profil klinik berhasil disimpan.")

    # ---------------------------------------------------------------- data & pencadangan
    def _build_backup(self):
        card = Card(self.body)
        card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        body = card.body
        ctk.CTkLabel(body, text="🗄️  Data & Pencadangan", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(body, text="Cadangkan database SQLite secara berkala agar data pasien, rekam medis, dan "
                                "transaksi tetap aman.", font=font(11), text_color=MUTED, anchor="w").pack(
            fill="x", pady=(2, 0))

        buttons = ctk.CTkFrame(body, fg_color="transparent")
        buttons.pack(fill="x", pady=(14, 12))
        primary_button(buttons, "💾  Backup Database", command=self._backup, width=190).pack(side="left")
        warning_button(buttons, "♻  Restore dari Backup", command=self._restore, width=212).pack(
            side="left", padx=(10, 0))
        danger_button(buttons, "🗑  Reset ke Data Demo", command=self._reset_demo, width=198).pack(
            side="left", padx=(10, 0))

        wrapped_label(body, f"Lokasi database aktif:  {self.svc.db.path}", width=760, size=11, color=MUTED,
                      bg=CARD).pack(fill="x")

    def _backup(self):
        default_name = f"klinika_backup_{date.today().strftime('%Y%m%d')}.db"
        path = filedialog.asksaveasfilename(
            parent=self.app, title="Simpan Backup Database", defaultextension=".db", initialfile=default_name,
            filetypes=[("Database SQLite", "*.db")],
        )
        if not path:
            return
        try:
            self.svc.db.backup(path)
        except (OSError, sqlite3.Error) as exc:
            show_error(self.app, "Backup Gagal", f"Backup tidak dapat dibuat: {exc}")
            return
        show_info(self.app, "Backup Berhasil", f"Database berhasil dicadangkan ke:\n{path}", kind="success",
                  icon="✓", preformatted=True)

    def _restore(self):
        path = filedialog.askopenfilename(
            parent=self.app, title="Pilih File Backup Database",
            filetypes=[("Database SQLite", "*.db"), ("Semua File", "*.*")],
        )
        if not path:
            return
        confirmed = ask_confirm(
            self.app, "Restore Database",
            "Seluruh data saat ini akan diganti dengan data dari file backup yang dipilih. Lanjutkan?",
            confirm_text="Ya, restore", danger=True,
        )
        if not confirmed:
            return
        try:
            self.svc.db.restore(path)
        except (ValueError, OSError, sqlite3.Error) as exc:
            show_error(self.app, "Restore Gagal", str(exc))
            return
        self.app.show_login("Database berhasil dipulihkan dari backup. Silakan masuk kembali. 🔐")

    def _reset_demo(self):
        confirmed = ask_confirm(
            self.app, "Reset ke Data Demo",
            "Semua data saat ini (pasien, kunjungan, obat, transaksi, dan pengguna) akan dihapus dan diganti "
            "dengan data demo awal Klinika. Lanjutkan?", confirm_text="Ya, reset", danger=True,
        )
        if not confirmed:
            return
        try:
            self.svc.db.reset_demo()
        except Exception as exc:
            show_error(self.app, "Reset Gagal", str(exc))
            return
        self.app.show_login("Data demo berhasil dimuat ulang. Silakan masuk kembali. 🔐")

    # ---------------------------------------------------------------- tentang aplikasi
    def _build_about(self):
        card = Card(self.body)
        card.grid(row=2, column=0, sticky="ew")
        row = ctk.CTkFrame(card.body, fg_color="transparent")
        row.pack(fill="x")
        MicroscopeLogo(row, size=64, bg=CARD, main=PRIMARY, light="#9CC2FF", dark="#0B2B5B").pack(
            side="left", padx=(0, 16))
        col = ctk.CTkFrame(row, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(col, text=f"{APP_NAME} versi {APP_VERSION}", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        wrapped_label(col, "Sistem Informasi Manajemen Klinik berbasis Python berorientasi objek dengan "
                           "CustomTkinter, SQLite, dan arsitektur berlapis (Repository – Service – UI).",
                      width=640, size=12, color=MUTED, bg=CARD).pack(fill="x", pady=(3, 6))
        wrapped_label(col, "⌨  Tekan F11 kapan saja untuk mengaktifkan atau keluar dari mode layar penuh (Esc juga bisa).\n"
                           "🔐  Password disimpan sebagai hash PBKDF2-HMAC-SHA256 dengan salt acak.",
                      width=640, size=11, color=MUTED, bg=CARD).pack(fill="x")
