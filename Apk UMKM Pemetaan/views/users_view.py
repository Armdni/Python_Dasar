"""Halaman Manajemen Pengguna & Hak Akses (khusus Admin)."""

from __future__ import annotations

from tkinter import messagebox
from typing import TYPE_CHECKING, Dict, Optional

import customtkinter as ctk

import config
from models.user import Role, User
from views.base_view import BaseView
from views.components.widgets import CardFrame, StyledTreeview, show_toast

if TYPE_CHECKING:
    from views.main_window import MainWindow


class UsersView(BaseView):
    """Kelola akun pengguna, peran RBAC, status aktif, dan reset password."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._users_map: Dict[str, User] = {}
        self._editing_id: Optional[int] = None

        c = self.theme.colors
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)

        self.table_card = CardFrame(self, self.theme)
        self.table_card.grid(row=0, column=0, sticky="nsew", padx=(4, 6), pady=(0, 6))
        self.table_card.grid_rowconfigure(0, weight=1)
        self.table_card.grid_columnconfigure(0, weight=1)

        self.table = StyledTreeview(
            self.table_card,
            self.theme,
            columns=[
                ("username", "Username", 120, "w"),
                ("nama", "Nama Lengkap", 185, "w"),
                ("role", "Peran", 95, "center"),
                ("aktif", "Status", 80, "center"),
                ("last_login", "Login Terakhir", 145, "center"),
            ],
            show_horizontal=False,
            on_select=self._load_selected,
        )
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.form_card = CardFrame(self, self.theme)
        self.form_card.grid(row=0, column=1, sticky="new", padx=(6, 4), pady=(0, 6))

        ctk.CTkLabel(self.form_card, text="Form Pengguna", font=(config.FONT_FAMILY, 13, "bold"), text_color=c["text"]).pack(anchor="w", padx=16, pady=(14, 10))

        def inp(label: str, ph: str = "", show: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(self.form_card, text=label, font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", padx=16)
            e = ctk.CTkEntry(self.form_card, placeholder_text=ph, show=show, height=34, corner_radius=8)
            e.pack(fill="x", padx=16, pady=(2, 8))
            return e

        self.ent_user = inp("Username *", "tanpa spasi, min 3 huruf")
        self.ent_nama = inp("Nama Lengkap *", "Nama pengguna")
        self.ent_email = inp("Email", "opsional@siantar.id")
        self.ent_pwd = inp("Password (wajib saat tambah baru)", "min 4 karakter", show="•")

        ctk.CTkLabel(self.form_card, text="Peran (Role)", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["text"]).pack(anchor="w", padx=16)
        self.opt_role = ctk.CTkOptionMenu(self.form_card, values=[r.value for r in Role], height=34, corner_radius=8)
        self.opt_role.pack(fill="x", padx=16, pady=(2, 8))

        self.chk_aktif = ctk.CTkCheckBox(self.form_card, text="Akun Aktif", font=(config.FONT_FAMILY, 11))
        self.chk_aktif.select()
        self.chk_aktif.pack(anchor="w", padx=16, pady=(4, 12))

        btns = ctk.CTkFrame(self.form_card, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(btns, text="💾 Simpan", height=36, corner_radius=8, fg_color=c["primary"], hover_color=c["primary_hover"], command=self._save).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(btns, text="Baru", width=66, height=36, corner_radius=8, fg_color=c["surface_alt"], text_color=c["text"], command=self._reset).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Hapus", width=70, height=36, corner_radius=8, fg_color=c["danger"], hover_color=c["danger_hover"], command=self._delete).pack(side="left", padx=(4, 0))

    @property
    def page_title(self) -> str:
        return "Manajemen Pengguna"

    @property
    def page_subtitle(self) -> str:
        return "Kelola akun Admin, Surveyor, dan Pimpinan beserta password terenkripsi PBKDF2"

    def refresh(self) -> None:
        self._users_map.clear()
        rows = []
        for u in self.app.user_repo.get_all():
            self._users_map[str(u.id)] = u
            rows.append((str(u.id), (u.username, u.nama_lengkap, u.role.value, "Aktif" if u.aktif else "Nonaktif", u.last_login or "-"), ("aktif" if u.aktif else "nonaktif",)))
        self.table.set_rows(rows)

    def _load_selected(self) -> None:
        iid = self.table.get_selected_iid()
        if not iid or iid not in self._users_map:
            return
        u = self._users_map[iid]
        self._editing_id = u.id
        self.ent_user.delete(0, "end")
        self.ent_user.insert(0, u.username)
        self.ent_nama.delete(0, "end")
        self.ent_nama.insert(0, u.nama_lengkap)
        self.ent_email.delete(0, "end")
        self.ent_email.insert(0, u.email)
        self.ent_pwd.delete(0, "end")
        self.opt_role.set(u.role.value)
        if u.aktif:
            self.chk_aktif.select()
        else:
            self.chk_aktif.deselect()

    def _reset(self) -> None:
        self._editing_id = None
        for e in (self.ent_user, self.ent_nama, self.ent_email, self.ent_pwd):
            e.delete(0, "end")
        self.opt_role.set(Role.SURVEYOR.value)
        self.chk_aktif.select()

    def _save(self) -> None:
        pwd = self.ent_pwd.get()
        role = Role(self.opt_role.get())
        aktif = bool(self.chk_aktif.get())
        try:
            if self._editing_id is None:
                self.app.auth_service.create_user(
                    username=self.ent_user.get(),
                    nama_lengkap=self.ent_nama.get(),
                    role=role,
                    password=pwd,
                    email=self.ent_email.get(),
                    aktif=aktif,
                )
                show_toast(self, "Pengguna baru ditambahkan.", "success")
            else:
                user = self.app.user_repo.get_by_id(self._editing_id)
                if not user:
                    return
                user.username = self.ent_user.get()
                user.nama_lengkap = self.ent_nama.get()
                user.email = self.ent_email.get()
                user.role = role
                user.aktif = aktif
                if pwd.strip():
                    user.set_password_hash(self.app.auth_service.hash_password(pwd))
                self.app.user_repo.update(user)
                self.app.auth_service.log_action("UPDATE", "Pengguna", f"Memperbarui akun @{user.username}.")
                show_toast(self, "Data pengguna diperbarui.", "success")
            self._reset()
            self.refresh()
        except Exception as exc:
            messagebox.showerror("Gagal Menyimpan", str(exc), parent=self)

    def _delete(self) -> None:
        if not self._editing_id:
            return
        cur = self.app.auth_service.current_user
        if cur and cur.id == self._editing_id:
            messagebox.showwarning("Tidak Diizinkan", "Anda tidak dapat menghapus akun yang sedang login.", parent=self)
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus akun pengguna ini?", parent=self):
            return
        self.app.user_repo.delete(self._editing_id)
        self.app.auth_service.log_action("DELETE", "Pengguna", f"Menghapus pengguna ID {self._editing_id}.")
        self._reset()
        self.refresh()
        show_toast(self, "Pengguna dihapus.", "info")

    def apply_theme(self) -> None:
        self.table_card.apply_theme()
        self.form_card.apply_theme()
        self.table.apply_theme()
