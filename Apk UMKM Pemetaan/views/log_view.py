"""Halaman Log Aktivitas / Audit Trail sistem."""

from __future__ import annotations

from tkinter import messagebox
from typing import TYPE_CHECKING

import customtkinter as ctk

import config
from views.base_view import BaseView
from views.components.widgets import CardFrame, StyledTreeview, show_toast

if TYPE_CHECKING:
    from views.main_window import MainWindow


class LogView(BaseView):
    """Menampilkan riwayat aktivitas login, CRUD, impor, ekspor, dan backup."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        c = self.theme.colors
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.bar_card = CardFrame(self, self.theme)
        self.bar_card.grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 10))
        bar = ctk.CTkFrame(self.bar_card, fg_color="transparent")
        bar.pack(fill="x", padx=14, pady=10)

        self.ent_search = ctk.CTkEntry(bar, placeholder_text="Cari username, modul, atau keterangan...", width=280, height=34, corner_radius=8)
        self.ent_search.pack(side="left", padx=(0, 6))
        self.ent_search.bind("<KeyRelease>", lambda _e: self.refresh())

        self.opt_aksi = ctk.CTkOptionMenu(
            bar, values=["Semua", "LOGIN", "LOGOUT", "CREATE", "UPDATE", "DELETE", "EXPORT", "IMPORT", "BACKUP", "RESTORE", "SEED"],
            width=140, height=34, corner_radius=8, command=lambda _v: self.refresh(),
        )
        self.opt_aksi.pack(side="left", padx=4)

        ctk.CTkButton(bar, text="↻ Segarkan", width=96, height=34, corner_radius=8, fg_color=c["primary"], hover_color=c["primary_hover"], command=self.refresh).pack(side="left", padx=6)
        self.btn_clear = ctk.CTkButton(bar, text="🗑 Bersihkan Log", width=124, height=34, corner_radius=8, fg_color=c["danger"], hover_color=c["danger_hover"], command=self._clear_logs)
        self.btn_clear.pack(side="right")

        self.table_card = CardFrame(self, self.theme)
        self.table_card.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 6))
        self.table_card.grid_rowconfigure(0, weight=1)
        self.table_card.grid_columnconfigure(0, weight=1)

        self.table = StyledTreeview(
            self.table_card,
            self.theme,
            columns=[
                ("waktu", "Waktu", 155, "center"),
                ("user", "Pengguna", 110, "center"),
                ("aksi", "Aksi", 95, "center"),
                ("modul", "Modul", 130, "center"),
                ("keterangan", "Keterangan", 460, "w"),
            ],
            height=18,
        )
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    @property
    def page_title(self) -> str:
        return "Log Aktivitas Sistem"

    @property
    def page_subtitle(self) -> str:
        return "Audit trail riwayat operasi pengguna untuk transparansi dan keamanan data"

    def refresh(self) -> None:
        self.btn_clear.configure(state="normal" if self.app.auth_service.can("settings:manage") else "disabled")
        logs = self.app.log_repo.search(keyword=self.ent_search.get(), aksi=self.opt_aksi.get(), limit=300)
        rows = [(str(lg.id), (lg.created_at, lg.username, lg.aksi, lg.modul, lg.keterangan), ()) for lg in logs]
        self.table.set_rows(rows)

    def _clear_logs(self) -> None:
        if messagebox.askyesno("Konfirmasi", "Hapus seluruh riwayat log aktivitas?", parent=self):
            self.app.log_repo.clear_all()
            self.app.auth_service.log_action("DELETE", "Log", "Membersihkan seluruh log lama.")
            self.refresh()
            show_toast(self, "Log aktivitas dibersihkan.", "info")

    def apply_theme(self) -> None:
        self.bar_card.apply_theme()
        self.table_card.apply_theme()
        self.table.apply_theme()
