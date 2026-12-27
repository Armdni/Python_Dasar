"""Halaman Pengaturan (khusus admin): profil instansi, cadangan data, pengguna."""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog
from typing import Any

import customtkinter as ctk
from PIL import Image

from .. import config
from ..models import User
from ..services import ValidationError
from ..theme import C, ROLE_LABELS, font
from ..utils import (export_laporan_excel, export_umkm_csv, format_angka,
                     timestamp_nama)
from .components import make_avatar, make_card, make_pill, status_pill
from .dialogs import (ConfirmDialog, ResetPasswordDialog, UserFormDialog)

ROLE_PILL = {
    "admin": (C["primary_soft"], C["primary_dark"]),
    "operator": (C["blue_soft"], C["blue_text"]),
    "pimpinan": (C["pink_soft"], C["pink_text"]),
}
ROLE_AVATAR = {"admin": C["primary"], "operator": C["blue"], "pimpinan": "#E56B9F"}


def format_bytes(size: int) -> str:
    if size >= 1_048_576:
        return f"{size / 1_048_576:.2f} MB".replace(".", ",")
    if size >= 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size} B"


class PengaturanPage(ctk.CTkScrollableFrame):
    """Pengaturan aplikasi: profil instansi, backup, ekspor, dan pengguna."""

    def __init__(self, master: Any, app: Any) -> None:
        super().__init__(
            master, fg_color=C["page_bg"], corner_radius=0,
            scrollbar_button_color=C["scrollbar"],
            scrollbar_button_hover_color=C["scrollbar_hover"],
        )
        self.app = app
        self.ctx = app.ctx
        self._logo_image: Any = None
        if not app.is_admin:
            self._build_denied()
            return
        self._build()

    def _build_denied(self) -> None:
        card = make_card(self)
        card.pack(fill="x")
        box = ctk.CTkFrame(card, fg_color="transparent")
        box.pack(fill="x", padx=22, pady=26)
        ctk.CTkLabel(box, text="Akses Dibatasi", font=font(15, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text="Halaman pengaturan hanya dapat diakses oleh administrator.",
                     font=font(11), text_color=C["muted"], anchor="w").pack(anchor="w", pady=(4, 0))

    # ------------------------------------------------------------------ layout
    def _build(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")
        row.grid_columnconfigure(0, weight=3, uniform="top")
        row.grid_columnconfigure(1, weight=2, uniform="top")
        self._build_profile_card(row)
        self._build_data_card(row)
        self._build_users_card()
        self._build_about_card()

    @staticmethod
    def _card_head(card: Any, title: str, subtitle: str) -> ctk.CTkFrame:
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 8))
        box = ctk.CTkFrame(head, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text=title, font=font(14, "bold"), text_color=C["navy"],
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text=subtitle, font=font(10), text_color=C["muted"],
                     anchor="w").pack(anchor="w")
        return head

    def _build_profile_card(self, row: Any) -> None:
        card = make_card(row)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self._card_head(card, "Profil Instansi",
                        "Informasi instansi yang tampil pada laporan dan berkas ekspor.")
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        profil = self.ctx.settings.profil()
        fields = [
            ("Nama Instansi", "nama_instansi", "Nama instansi"),
            ("Alamat Instansi", "alamat_instansi", "Alamat kantor"),
            ("Kepala Dinas", "kepala_dinas", "Nama kepala dinas"),
        ]
        self.profile_entries: dict[str, ctk.CTkEntry] = {}
        for label, key, placeholder in fields:
            ctk.CTkLabel(body, text=label, font=font(10, "bold"), text_color=C["text"],
                         anchor="w").pack(anchor="w", pady=(6, 4))
            entry = ctk.CTkEntry(
                body, height=38, corner_radius=10, placeholder_text=placeholder,
                fg_color=C["card_alt"], border_width=1, border_color=C["border_strong"],
                text_color=C["navy"], placeholder_text_color=C["muted_light"], font=font(11),
            )
            entry.pack(fill="x")
            entry.insert(0, profil.get(key, ""))
            self.profile_entries[key] = entry

        self.lbl_profile_error = ctk.CTkLabel(body, text="", font=font(10, "bold"),
                                              text_color=C["red_text"], anchor="w",
                                              justify="left", wraplength=460)
        self.lbl_profile_error.pack(fill="x", pady=(8, 0))
        ctk.CTkButton(
            body, text="Simpan Profil", width=140, height=38, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(11, "bold"), command=self._save_profile,
        ).pack(anchor="e", pady=(6, 0))

    def _build_data_card(self, row: Any) -> None:
        card = make_card(row)
        card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self._card_head(card, "Data & Cadangan",
                        "Kelola database dan ekspor data aplikasi.")
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=(0, 16))

        try:
            lokasi = str(config.DB_PATH.relative_to(config.BASE_DIR))
        except ValueError:
            lokasi = str(config.DB_PATH)
        info = [
            ("Lokasi Database", lokasi.replace("\\", "/")),
            ("Ukuran Berkas", format_bytes(self.ctx.settings.ukuran_database())),
            ("Jumlah UMKM", f"{format_angka(self.ctx.umkm.count())} usaha terdata"),
            ("Log Aktivitas", f"{format_angka(self.ctx.log_repo.count())} catatan"),
        ]
        for label, value in info:
            box = ctk.CTkFrame(body, fg_color=C["card_alt"], corner_radius=9)
            box.pack(fill="x", pady=3)
            ctk.CTkLabel(box, text=label, font=font(9, "bold"), text_color=C["muted"],
                         anchor="w").pack(anchor="w", padx=11, pady=(6, 1))
            ctk.CTkLabel(box, text=value, font=font(11, "bold"), text_color=C["navy"],
                         anchor="w").pack(anchor="w", padx=11, pady=(0, 6))

        ctk.CTkButton(
            body, text="Cadangkan Database (.db)", height=38, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(11, "bold"), command=self._backup,
        ).pack(fill="x", pady=(12, 0))
        ctk.CTkButton(
            body, text="Ekspor Laporan Excel", height=36, corner_radius=10,
            fg_color=C["yellow"], hover_color=C["yellow_dark"], text_color=C["navy"],
            font=font(11, "bold"), command=self._export_excel,
        ).pack(fill="x", pady=(8, 0))
        ctk.CTkButton(
            body, text="Ekspor Data UMKM (CSV)", height=36, corner_radius=10,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(11, "bold"), command=self._export_csv,
        ).pack(fill="x", pady=(8, 0))

    def _build_users_card(self) -> None:
        card = make_card(self)
        card.pack(fill="x", pady=(14, 0))
        head = self._card_head(card, "Manajemen Pengguna",
                               "Tambah akun, atur peran, reset password, atau nonaktifkan pengguna.")
        ctk.CTkButton(
            head, text="+  Tambah Pengguna", width=150, height=36, corner_radius=10,
            fg_color=C["primary"], hover_color=C["primary_dark"], text_color="#FFFFFF",
            font=font(11, "bold"), command=self._add_user,
        ).pack(side="right")
        self.lbl_user_count = make_pill(head, "0 Akun", C["primary_soft"], C["primary_dark"],
                                        font_size=9, min_width=70)
        self.lbl_user_count.pack(side="right", padx=(0, 8))

        self.users_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.users_frame.pack(fill="x", padx=14, pady=(0, 12))
        self._reload_users()

    def _reload_users(self) -> None:
        for child in self.users_frame.winfo_children():
            child.destroy()
        users = self.ctx.auth.list_users()
        self.lbl_user_count.configure(text=f"{len(users)} Akun")
        for user in users:
            self._build_user_row(user)

    def _build_user_row(self, user: User) -> None:
        row = ctk.CTkFrame(self.users_frame, fg_color=C["card_alt"], corner_radius=10)
        row.pack(fill="x", pady=3)

        make_avatar(row, user.inisial, ROLE_AVATAR.get(user.role, C["primary"]),
                    size=34, font_size=11).pack(side="left", padx=(10, 10), pady=8)
        box = ctk.CTkFrame(row, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True, pady=6)
        ctk.CTkLabel(box, text=user.nama, font=font(11, "bold"), text_color=C["navy"],
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(box, text=f"@{user.username}", font=font(9), text_color=C["muted"],
                     anchor="w").pack(anchor="w")

        is_self = user.id == self.app.user.id
        if not is_self:
            ctk.CTkButton(
                row, text="Hapus", width=54, height=30, corner_radius=8,
                fg_color=C["red_soft"], hover_color="#FBDDE1", text_color=C["red_text"],
                font=font(9, "bold"), command=lambda u=user: self._delete_user(u),
            ).pack(side="right", padx=(3, 10))
        toggle_text = "Nonaktifkan" if user.aktif else "Aktifkan"
        toggle = ctk.CTkButton(
            row, text=toggle_text, width=88, height=30, corner_radius=8,
            fg_color=C["yellow_soft"], hover_color="#FBEABB", text_color=C["yellow_text"],
            font=font(9, "bold"), command=lambda u=user: self._toggle_user(u),
        )
        toggle.pack(side="right", padx=3)
        if is_self:
            toggle.configure(state="disabled")
        ctk.CTkButton(
            row, text="Reset Password", width=108, height=30, corner_radius=8,
            fg_color=C["primary_soft"], hover_color=C["primary_soft2"],
            text_color=C["primary_dark"], font=font(9, "bold"),
            command=lambda u=user: self._reset_password(u),
        ).pack(side="right", padx=3)

        status_pill(row, "Aktif" if user.aktif else "Nonaktif").pack(side="right", padx=(0, 8))
        bg, fg = ROLE_PILL.get(user.role, (C["primary_soft"], C["primary_dark"]))
        make_pill(row, ROLE_LABELS.get(user.role, user.role.title()), bg, fg,
                  font_size=9, min_width=64).pack(side="right", padx=(0, 6))

    def _build_about_card(self) -> None:
        card = make_card(self)
        card.pack(fill="x", pady=(14, 6))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=14)
        try:
            logo = Image.open(config.LOGO_PATH)
            self._logo_image = ctk.CTkImage(light_image=logo, dark_image=logo, size=(44, 44))
            ctk.CTkLabel(inner, image=self._logo_image, text="").pack(side="left", padx=(0, 12))
        except Exception:
            pass
        box = ctk.CTkFrame(inner, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text=f"SIPETA v{config.APP_VERSION}", font=font(12, "bold"),
                     text_color=C["navy"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(
            box,
            text="Sistem Pemetaan dan Pendataan UMKM Kota Pematangsiantar · "
                 "Dibangun dengan Python, CustomTkinter, dan SQLite.",
            font=font(9), text_color=C["muted"], anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            inner, text=f"{config.TOTAL_KECAMATAN} kecamatan · {config.TOTAL_KELURAHAN} kelurahan",
            font=font(9, "bold"), text_color=C["primary_dark"],
        ).pack(side="right")

    # ----------------------------------------------------------------- aksi
    def _save_profile(self) -> None:
        self.lbl_profile_error.configure(text="")
        values = {key: entry.get().strip() for key, entry in self.profile_entries.items()}
        try:
            self.ctx.settings.simpan_profil(
                self.app.user, values["nama_instansi"], values["alamat_instansi"],
                values["kepala_dinas"],
            )
        except ValidationError as exc:
            self.lbl_profile_error.configure(text="• " + "\n• ".join(exc.errors))
            return
        self.app.toast("Profil instansi berhasil disimpan.")

    def _backup(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Cadangan Database", defaultextension=".db",
            initialfile=f"sipeta_backup_{timestamp_nama()}.db",
            filetypes=[("Database SQLite", "*.db")],
        )
        if not path:
            return
        try:
            self.ctx.settings.backup(self.app.user, path)
            self.app.toast(f"Cadangan database tersimpan: {Path(path).name}")
        except Exception as exc:
            self.app.toast(f"Gagal mencadangkan database: {exc}", "error")

    def _export_excel(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, title="Simpan Laporan Excel", defaultextension=".xlsx",
            initialfile=f"Laporan_UMKM_{timestamp_nama()}.xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if not path:
            return
        try:
            export_laporan_excel(path, self.ctx.laporan.rekap(), self.ctx.settings.profil())
            self.app.toast(f"Laporan Excel berhasil disimpan: {Path(path).name}")
        except Exception as exc:
            self.app.toast(f"Gagal mengekspor Excel: {exc}", "error")

    def _export_csv(self) -> None:
        rows = self.ctx.umkm.list()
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

    def _add_user(self) -> None:
        UserFormDialog(self, self.app, on_created=self._after_add_user)

    def _after_add_user(self) -> None:
        self.app.toast("Pengguna baru berhasil ditambahkan.")
        self._reload_users()

    def _reset_password(self, user: User) -> None:
        ResetPasswordDialog(
            self, self.app, user,
            on_done=lambda: self.app.toast(f"Password @{user.username} berhasil direset."),
        )

    def _toggle_user(self, user: User) -> None:
        try:
            self.ctx.auth.set_active(self.app.user, user.id, not user.aktif)
        except ValidationError as exc:
            self.app.toast(str(exc), "error")
            return
        aksi = "diaktifkan" if not user.aktif else "dinonaktifkan"
        self.app.toast(f"Akun @{user.username} berhasil {aksi}.")
        self._reload_users()

    def _delete_user(self, user: User) -> None:
        if not ConfirmDialog.ask(
            self, title="Hapus pengguna?",
            message=(f'Akun "{user.nama}" (@{user.username}) akan dihapus permanen dan '
                     "tidak dapat masuk lagi ke aplikasi."),
            confirm_text="Ya, hapus", danger=True,
        ):
            return
        try:
            self.ctx.auth.delete_user(self.app.user, user.id)
        except ValidationError as exc:
            self.app.toast(str(exc), "error")
            return
        self.app.toast(f"Akun @{user.username} berhasil dihapus.")
        self._reload_users()
