"""Fitur autentikasi pengguna."""

import tkinter as tk
from tkinter import messagebox

from .config import BG, BLUE, BLUE_DARK, DARK, TEXT, WHITE, BORDER

class AuthMixin:
    def show_auth(self, mode="login"):
        self.clear()
        self.auth_mode = mode

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True)

        card = tk.Frame(
            outer, bg=WHITE, padx=38, pady=30,
            highlightthickness=1, highlightbackground=BORDER
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=440)

        tk.Label(card, text="G", bg=WHITE, fg=BLUE,
                 font=("Arial", 38, "bold")).pack()
        tk.Label(card, text="Gramedia.com", bg=WHITE, fg=DARK,
                 font=("Arial", 21, "bold")).pack(pady=(0, 4))
        heading = "Masuk ke akun" if mode == "login" else "Buat akun baru"
        tk.Label(card, text=heading, bg=WHITE, fg=TEXT,
                 font=("Arial", 12)).pack(pady=(0, 18))

        self.auth_name = tk.StringVar()
        self.auth_email = tk.StringVar()
        self.auth_password = tk.StringVar()

        if mode == "register":
            self._auth_field(card, "Nama lengkap", self.auth_name)
        self._auth_field(card, "Email", self.auth_email)
        password_entry = self._auth_field(
            card, "Kata sandi", self.auth_password, show="•"
        )
        password_entry.bind("<Return>", lambda _event: self.submit_auth())

        button_text = "Masuk" if mode == "login" else "Daftar"
        tk.Button(
            card, text=button_text, command=self.submit_auth,
            bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
            activeforeground=WHITE, relief="flat", cursor="hand2",
            font=("Arial", 11, "bold"), pady=10
        ).pack(fill="x", pady=(18, 10))

        switch_text = (
            "Belum punya akun? Daftar" if mode == "login"
            else "Sudah punya akun? Masuk"
        )
        tk.Button(
            card, text=switch_text,
            command=lambda: self.show_auth(
                "register" if mode == "login" else "login"
            ),
            bg=WHITE, fg=BLUE, relief="flat", cursor="hand2"
        ).pack()

        tk.Label(
            card, text="Aplikasi simulasi untuk pembelajaran PBO.",
            bg=WHITE, fg=TEXT, font=("Arial", 8)
        ).pack(pady=(18, 0))

    @staticmethod
    def _auth_field(parent, label, variable, show=None):
        tk.Label(parent, text=label, bg="white", fg=TEXT,
                 font=("Arial", 9, "bold")).pack(anchor="w", pady=(8, 4))
        entry = tk.Entry(
            parent, textvariable=variable, show=show,
            font=("Arial", 11), relief="solid", bd=1
        )
        entry.pack(fill="x", ipady=8)
        return entry

    def submit_auth(self):
        email = self.auth_email.get().strip().lower()
        password = self.auth_password.get()
        if self.auth_mode == "register":
            name = self.auth_name.get().strip()
            if not name or not email or not password:
                messagebox.showwarning(
                    "Data belum lengkap", "Semua kolom wajib diisi.", parent=self
                )
                return
            if "@" not in email or "." not in email.split("@")[-1]:
                messagebox.showwarning(
                    "Email tidak valid", "Masukkan alamat email yang benar.", parent=self
                )
                return
            if len(password) < 8:
                messagebox.showwarning(
                    "Kata sandi terlalu pendek",
                    "Gunakan minimal 8 karakter.", parent=self
                )
                return
            success, message = self.db.register_user(name, email, password)
            if success:
                messagebox.showinfo("Pendaftaran", message, parent=self)
                self.show_auth("login")
            else:
                messagebox.showwarning("Pendaftaran", message, parent=self)
            return

        if not email or not password:
            messagebox.showwarning(
                "Data belum lengkap", "Email dan kata sandi wajib diisi.", parent=self
            )
            return
        user = self.db.authenticate(email, password)
        if not user:
            messagebox.showerror(
                "Gagal masuk", "Email atau kata sandi tidak sesuai.", parent=self
            )
            return
        self.user = user
        self.show_home()
