"""Halaman Manajemen Pengguna: daftar akun staf, tambah/edit, aktif/nonaktifkan, dan hapus."""
import customtkinter as ctk

from ...config import ROLE_KEYS, ROLES, tanggal_singkat
from ...core.errors import ServiceError
from ..theme import MUTED, PRIMARY, SOFT_2, SUCCESS, SUCCESS_BG, TEXT, font, role_badge
from ..widgets import (
    BaseView, Card, DataTable, FormDialog, ask_confirm, combo, entry, field_box, primary_button, show_error,
    wrapped_label,
)


class UsersView(BaseView):
    page_key = "pengguna"

    def build(self, **kwargs):
        toolbar = ctk.CTkFrame(self.body, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        toolbar.grid_columnconfigure(0, weight=1)
        self.summary_lbl = ctk.CTkLabel(toolbar, text="", font=font(12), text_color=MUTED, anchor="w")
        self.summary_lbl.grid(row=0, column=0, sticky="w")
        primary_button(toolbar, "＋  Pengguna Baru", command=self._add, width=186).grid(row=0, column=1, sticky="e")

        card = Card(self.body)
        card.grid(row=1, column=0, sticky="ew")
        self.table = DataTable(
            card.body,
            [("Nama Lengkap", 3, "w"), ("Username", 2, "w"), ("Peran", 0, "w"), ("Status", 0, "w"),
             ("Terdaftar", 0, "w")],
            empty_text="Belum ada pengguna terdaftar.", has_actions=True,
        )
        self.table.pack(fill="x")
        self._load()

    def _load(self):
        users = self.svc.users.list()
        active = sum(1 for u in users if u.is_active)
        self.summary_lbl.configure(text=f"{len(users)} akun terdaftar  ·  {active} aktif  ·  {len(users) - active} nonaktif")
        self.table.clear()
        me = self.app.user.id
        for user in users:
            actions = [("Edit", "primary", lambda u=user: self._open_form(u))]
            if user.id != me:
                if user.is_active:
                    actions.append(("Nonaktifkan", "warning", lambda u=user: self._toggle(u)))
                else:
                    actions.append(("Aktifkan", "success", lambda u=user: self._toggle(u)))
                actions.append(("Hapus", "danger", lambda u=user: self._delete(u)))
            self.table.add_row(
                [
                    ("strong", user.full_name),
                    ("muted", user.username),
                    role_badge(user.role),
                    ("badge", "Aktif", SUCCESS, SUCCESS_BG) if user.is_active else ("badge", "Nonaktif", MUTED, "#EEF2F8"),
                    ("muted", tanggal_singkat(user.created_at)),
                ],
                actions=actions,
            )

    # ---------------------------------------------------------------- tambah / edit
    def _add(self):
        self._open_form(None)

    def _open_form(self, user=None):
        editing = user is not None
        is_self = editing and user.id == self.app.user.id
        subtitle = (f"Akun {user.username} · {user.role_label}" if editing else
                    "Buat akun staf baru. Password akan disimpan sebagai hash PBKDF2 dengan salt acak.")
        if is_self:
            subtitle = "Anda sedang mengedit akun sendiri — peran dan status akun tidak dapat diubah."
        dialog = FormDialog(
            self.app, "Edit Pengguna" if editing else "Pengguna Baru", subtitle=subtitle,
            width=600, height=610, submit_text="Simpan Pengguna",
        )
        body = dialog.body

        name_box = field_box(body, "Nama Lengkap *", row=0, col=0, colspan=2)
        name_e = entry(name_box, "Contoh: dr. Ayu Lestari")
        name_e.grid(row=1, column=0, sticky="ew")

        user_box = field_box(body, "Username *", row=1, col=0, padx=(0, 12))
        user_e = entry(user_box, "Minimal 3 karakter, tanpa spasi")
        user_e.grid(row=1, column=0, sticky="ew")

        role_box = field_box(body, "Peran *", row=1, col=1)
        role_cb = combo(role_box, list(ROLES.values()))
        role_cb.grid(row=1, column=0, sticky="ew")

        pw_box = field_box(body, "Password *" if not editing else "Password Baru", row=2, col=0, padx=(0, 12))
        pw_e = entry(pw_box, "Minimal 5 karakter" if not editing else "Kosongkan bila tidak diubah", show="•")
        pw_e.grid(row=1, column=0, sticky="ew")

        status_box = field_box(body, "Status Akun", row=2, col=1)
        switch = ctk.CTkSwitch(status_box, text="Akun aktif", font=font(12), progress_color=PRIMARY,
                               button_color="#FFFFFF", text_color=TEXT)
        switch.grid(row=1, column=0, sticky="w", pady=(8, 0))

        wrapped_label(body, "Pengguna nonaktif tidak dapat masuk ke aplikasi, tetapi riwayat datanya tetap tersimpan.",
                      width=440, size=11, color=MUTED, bg=dialog.cget("fg_color")).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(2, 0))

        if editing:
            name_e.insert(0, user.full_name)
            user_e.insert(0, user.username)
            role_cb.set(ROLES.get(user.role, "Dokter"))
            if user.is_active:
                switch.select()
            if is_self:
                role_cb.configure(state="disabled")
                switch.configure(state="disabled")
        else:
            role_cb.set(ROLES["perawat"])
            switch.select()

        def save():
            role_key = ROLE_KEYS.get(role_cb.get(), "dokter")
            is_active = bool(switch.get())
            if is_self:
                role_key, is_active = user.role, True
            data = {
                "full_name": name_e.get(), "username": user_e.get(), "role": role_key,
                "password": pw_e.get(), "is_active": is_active,
            }
            try:
                if editing:
                    self.svc.users.update(user.id, data, actor_id=self.app.user.id)
                else:
                    self.svc.users.create(data)
            except ServiceError as exc:
                dialog.set_error(str(exc))
                return
            dialog.close()
            name = data["full_name"].strip()
            if is_self:
                self.app.user = self.svc.users.get(user.id)
                self.app.rebuild_shell()
                self.app.navigate("pengguna")
            else:
                self.refresh()
            self.toast(f"Pengguna {name} berhasil {'diperbarui' if editing else 'ditambahkan'}.")

        dialog._on_submit = save
        dialog.show_dialog(focus=name_e)

    # ---------------------------------------------------------------- aktif / nonaktif
    def _toggle(self, user):
        if user.is_active:
            confirmed = ask_confirm(
                self.app, "Nonaktifkan Akun",
                f"Nonaktifkan akun {user.full_name} ({user.username})? Pengguna tidak akan bisa masuk hingga "
                f"diaktifkan kembali.", confirm_text="Ya, nonaktifkan", danger=True,
            )
            if not confirmed:
                return
        try:
            self.svc.users.set_active(user.id, not user.is_active, actor_id=self.app.user.id)
        except ServiceError as exc:
            show_error(self.app, "Gagal Mengubah Status", str(exc))
            return
        self.toast(f"Akun {user.username} {'diaktifkan kembali' if not user.is_active else 'dinonaktifkan'}.", "info")
        self.refresh()

    # ---------------------------------------------------------------- hapus
    def _delete(self, user):
        confirmed = ask_confirm(
            self.app, "Hapus Pengguna",
            f"Akun {user.full_name} ({user.username}) akan dihapus permanen. Lanjutkan?",
            confirm_text="Ya, hapus", danger=True,
        )
        if not confirmed:
            return
        try:
            self.svc.users.delete(user.id, actor_id=self.app.user.id)
        except ServiceError as exc:
            show_error(self.app, "Tidak Dapat Menghapus", str(exc))
            return
        self.toast(f"Akun {user.username} telah dihapus.", "info")
        self.refresh()
