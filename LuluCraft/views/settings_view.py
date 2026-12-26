"""Halaman Pengaturan Toko, Manajemen Akun, Backup DB, & Dokumentasi OOP."""
from __future__ import annotations

from datetime import datetime
from tkinter import filedialog, messagebox
from typing import Callable, Optional

import customtkinter as ctk

from config.theme import Paths, Theme, font_sans, font_serif
from database.db_manager import DatabaseManager
from services.auth_service import AuthService
from services.craft_service import CraftService
from views.components import (
    Card,
    SectionHeader,
    SmoothScrollFrame,
    make_modal,
    olive_button,
    outline_button,
    primary_button,
    styled_entry,
    styled_option_menu,
)


class SettingsView(SmoothScrollFrame):
    """Pengaturan identitas toko, akun staf, backup basis data SQLite, & ringkasan OOP."""

    def __init__(
        self,
        master,
        db: DatabaseManager,
        auth_service: AuthService,
        craft_service: CraftService,
        on_settings_updated: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._db = db
        self._auth = auth_service
        self._craft = craft_service
        self._on_updated = on_settings_updated

        self.grid_columnconfigure(0, weight=1)
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        SectionHeader(
            self,
            title="Pengaturan Studio & Sistem",
            subtitle="Identitas toko pada struk PDF, manajemen akun kasir/admin, cadangan database, dan info arsitektur OOP",
        ).pack(fill="x", padx=22, pady=(14, 10))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=22, pady=(0, 14))
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        # Identitas Toko
        c_store = Card(grid, corner_radius=14)
        c_store.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(c_store, text="Identitas Toko (Header Struk & Laporan)", font=font_serif(15, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", padx=18, pady=(16, 8))

        def fld(parent, lbl: str) -> ctk.CTkEntry:
            ctk.CTkLabel(parent, text=lbl, font=font_sans(10, "bold"), text_color=Theme.TEXT_SECONDARY).pack(anchor="w", padx=18, pady=(5, 2))
            e = styled_entry(parent, height=34)
            e.pack(fill="x", padx=18)
            return e

        self.e_name = fld(c_store, "Nama Toko")
        self.e_tag = fld(c_store, "Tagline")
        self.e_addr = fld(c_store, "Alamat")
        self.e_phone = fld(c_store, "Telepon / WhatsApp")
        self.e_ig = fld(c_store, "Instagram")
        self.e_ann = fld(c_store, "Teks Banner Atas")

        btns = ctk.CTkFrame(c_store, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=(14, 18))
        primary_button(btns, "Simpan Pengaturan", self._save_store, height=36).pack(side="left")
        olive_button(btns, "Backup Database", self._backup_db, height=36).pack(side="right")

        # Manajemen Pengguna
        c_users = Card(grid, corner_radius=14)
        c_users.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        uh = ctk.CTkFrame(c_users, fg_color="transparent")
        uh.pack(fill="x", padx=18, pady=(16, 8))
        ctk.CTkLabel(uh, text="Akun Pengguna (RBAC)", font=font_serif(15, "bold"), text_color=Theme.TEXT_PRIMARY).pack(side="left")
        olive_button(uh, "+ Tambah Akun", self._add_user_modal, height=32).pack(side="right")

        self.users_box = ctk.CTkFrame(c_users, fg_color="transparent")
        self.users_box.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        # Ringkasan Penerapan OOP
        c_oop = Card(self, corner_radius=14, fg_color=Theme.BG_WARM_ALT)
        c_oop.pack(fill="x", padx=22, pady=(4, 22))
        ctk.CTkLabel(c_oop, text="Arsitektur Pemrograman Berorientasi Objek (LuluCraft)", font=font_serif(15, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(14, 4))
        oop_text = (
            "• Abstraction     :  Abstract Base Class Entitas, Pengguna, dan ProdukKerajinan (modul abc.ABC)\n"
            "• Encapsulation   :  Atribut privat (_harga_jual, _stok, _password_hash) dengan @property & validasi ketat\n"
            "• Inheritance     :  Admin & Kasir ← Pengguna  |  ProdukRajut, ProdukAromaterapi, ProdukDekorasi, ProdukAksesori, PaketHampers ← ProdukKerajinan\n"
            "• Polymorphism    :  Override info_spesifikasi(), tarif_tenaga_kerja_jam(), hak_akses(), dan boleh_kelola_sistem()\n"
            "• Composition     :  Transaksi memiliki kumpulan ItemTransaksi; PaketHampers merangkum daftar produk komponen\n"
            "• Smooth UX & UI  :  Router mousewheel terpusat (SmoothScrollFrame), mode Fullscreen (F11 / Esc), & grid responsif\n"
            "• Security & DB   :  Hash password PBKDF2-HMAC-SHA256 + SQLite bertransaksi atomik (commit/rollback otomatis)"
        )
        ctk.CTkLabel(
            c_oop,
            text=oop_text,
            font=font_sans(11),
            text_color=Theme.TEXT_SECONDARY,
            justify="left",
            wraplength=980,
            anchor="w",
        ).pack(fill="x", padx=20, pady=(0, 16))

    def refresh(self) -> None:
        st = self._craft.get_settings()
        for entry, key, fb in [
            (self.e_name, "store_name", "LuluCraft"),
            (self.e_tag, "store_tagline", "HANDMADE • HEARTMADE"),
            (self.e_addr, "store_address", ""),
            (self.e_phone, "store_phone", ""),
            (self.e_ig, "store_instagram", ""),
            (self.e_ann, "announcement", ""),
        ]:
            entry.delete(0, "end")
            entry.insert(0, st.get(key, fb))

        for w in self.users_box.winfo_children():
            w.destroy()
        for u in self._auth.list_users():
            row = ctk.CTkFrame(self.users_box, fg_color=Theme.BG_CARD_SOFT, corner_radius=8, border_width=1, border_color=Theme.BORDER)
            row.pack(fill="x", pady=4)
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(info, text=f"{u.nama_lengkap}  (@{u.username})", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w")
            status = "Aktif" if u.aktif else "Nonaktif"
            ctk.CTkLabel(info, text=f"{u.label_peran()}  •  Status: {status}", font=font_sans(10), text_color=Theme.OLIVE if u.aktif else Theme.DANGER).pack(anchor="w")

            if u.id != (self._auth.current_user.id if self._auth.current_user else None):
                outline_button(
                    row,
                    "Nonaktifkan" if u.aktif else "Aktifkan",
                    lambda uid=u.id: self._toggle_user(uid),
                    height=30,
                ).pack(side="right", padx=12)

        self.after(50, self.refresh_scrollregion)

    def _save_store(self) -> None:
        self._craft.update_settings({
            "store_name": self.e_name.get().strip() or "LuluCraft",
            "store_tagline": self.e_tag.get().strip(),
            "store_address": self.e_addr.get().strip(),
            "store_phone": self.e_phone.get().strip(),
            "store_instagram": self.e_ig.get().strip(),
            "announcement": self.e_ann.get().strip(),
        })
        if self._on_updated:
            self._on_updated()
        messagebox.showinfo("Tersimpan", "Pengaturan toko berhasil diperbarui.")

    def _backup_db(self) -> None:
        default_name = f"backup_lulucraft_{datetime.now().strftime('%Y%m%d_%H%M')}.db"
        target = filedialog.asksaveasfilename(
            title="Simpan Cadangan Database SQLite",
            initialdir=Paths.EXPORTS_DIR,
            initialfile=default_name,
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db")],
        )
        if not target:
            return
        self._db.backup_to(target)
        messagebox.showinfo("Backup Berhasil", f"Database berhasil dicadangkan ke:\n{target}")

    def _toggle_user(self, uid: int | None) -> None:
        if uid is None:
            return
        try:
            self._auth.toggle_active(uid)
        except ValueError as err:
            messagebox.showerror("Gagal", str(err))
            return
        self.refresh()

    def _add_user_modal(self) -> None:
        win = make_modal(self, "Tambah Akun Pengguna", width=420, height=420)
        body = SmoothScrollFrame(win, fg_color=Theme.BG_CREAM)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        def fld(lbl: str, ph: str = "", show: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(body, text=lbl, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(5, 2))
            e = styled_entry(body, placeholder=ph, show=show, height=36)
            e.pack(fill="x")
            return e

        e_un = fld("Username * (tanpa spasi)", "staf_baru")
        e_nm = fld("Nama Lengkap *", "Nama staf")
        e_pw = fld("Password * (min. 5 karakter)", "••••••", show="•")

        ctk.CTkLabel(body, text="Peran", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
        opt_role = styled_option_menu(body, values=["kasir", "admin"], height=36, fg_color=Theme.BG_CARD, button_color=Theme.OLIVE)
        opt_role.pack(fill="x")

        lbl_err = ctk.CTkLabel(body, text="", font=font_sans(10), text_color=Theme.DANGER)
        lbl_err.pack(anchor="w", pady=(6, 2))

        def save() -> None:
            try:
                self._auth.create_user(e_un.get(), e_nm.get(), e_pw.get(), opt_role.get())
            except Exception as err:
                lbl_err.configure(text=f"• {err}")
                return
            win.destroy()
            self.refresh()

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", pady=(10, 4))
        primary_button(row, "Buat Akun", save, height=38).pack(side="right", padx=(8, 0))
        outline_button(row, "Batal", win.destroy, height=38).pack(side="right")
