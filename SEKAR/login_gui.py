"""Jendela autentikasi SEKAR."""
import os
import tkinter as tk
from tkinter import ttk


class HalamanLogin:
    BG = "#F3F6F8"
    WHITE = "#FFFFFF"
    PRIMARY = "#16A6A3"
    DARK = "#062F32"
    TEXT = "#172B2D"
    MUTED = "#718487"
    BORDER = "#E4EAED"
    ERROR = "#D95F5F"

    def __init__(self, root, database, on_success):
        self.root = root
        self.database = database
        self.on_success = on_success
        self.window = tk.Toplevel(root)
        self.window.title("Masuk | SEKAR")
        self.window.geometry("1040x690")
        self.window.minsize(900, 620)
        self.window.resizable(True, True)
        self.window.configure(bg=self.BG)
        self.window.protocol("WM_DELETE_WINDOW", root.destroy)
        self._configure_style()
        self._center()
        self._build()

    def _configure_style(self):
        style = ttk.Style(self.window)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Login.TEntry", padding=(13, 12), font=("Segoe UI", 10),
                        fieldbackground="#F8FAFB", foreground=self.TEXT,
                        bordercolor=self.BORDER, lightcolor=self.BORDER,
                        darkcolor=self.BORDER)
        style.configure("Login.TButton", font=("Segoe UI", 10, "bold"),
                        padding=(14, 13), background=self.PRIMARY,
                        foreground=self.WHITE, borderwidth=0)
        style.map("Login.TButton", background=[("active", "#108985")],
                  foreground=[("active", self.WHITE)])

    def _center(self):
        self.window.update_idletasks()
        width, height = 1040, 690
        x = (self.window.winfo_screenwidth() - width) // 2
        y = (self.window.winfo_screenheight() - height) // 2
        self.window.geometry(f"{width}x{height}+{max(0,x)}+{max(0,y)}")

    def _build(self):
        shell = tk.Frame(self.window, bg=self.WHITE)
        shell.pack(fill="both", expand=True)

        brand = tk.Frame(shell, bg=self.DARK, width=370)
        brand.pack(side="left", fill="y")
        brand.pack_propagate(False)
        logo_path = os.path.join(os.path.dirname(__file__), "assets", "sekar_logo.png")
        try:
            self.logo_image = tk.PhotoImage(file=logo_path)
            if self.logo_image.width() > 100:
                self.logo_image = self.logo_image.subsample(
                    max(1, self.logo_image.width() // 84),
                    max(1, self.logo_image.height() // 84))
            tk.Label(brand, image=self.logo_image, bg=self.DARK, bd=0).pack(
                anchor="w", padx=45, pady=(66, 24))
        except tk.TclError:
            tk.Label(brand, text="S", bg="#E7F7F5", fg=self.DARK,
                     font=("Segoe UI", 30, "bold"), width=3, height=2).pack(
                         anchor="w", padx=45, pady=(66, 24))

        tk.Label(brand, text="SEKAR", bg=self.DARK, fg=self.WHITE,
                 font=("Segoe UI", 27, "bold")).pack(anchor="w", padx=45)
        tk.Label(brand, text="SOCIAL ASSISTANCE\nDECISION SUPPORT", bg=self.DARK,
                 fg="#9BC6C2", font=("Segoe UI", 9, "bold"),
                 justify="left").pack(anchor="w", padx=47, pady=(7, 27))
        tk.Frame(brand, bg="#1A6562", width=58, height=3).pack(
            anchor="w", padx=46, pady=(0, 24))
        tk.Label(brand, text="Seleksi bantuan sosial", bg=self.DARK,
                 fg="#E6F1EF", font=("Segoe UI", 13)).pack(anchor="w", padx=46, pady=3)
        tk.Label(brand, text="yang lebih terukur,", bg=self.DARK,
                 fg="#E6F1EF", font=("Segoe UI", 13)).pack(anchor="w", padx=46, pady=3)
        tk.Label(brand, text="transparan, dan tepat sasaran.", bg=self.DARK,
                 fg="#E6F1EF", font=("Segoe UI", 13)).pack(anchor="w", padx=46, pady=3)
        tk.Label(brand, text="ANALYTICAL HIERARCHY PROCESS  ·  AHP", bg=self.DARK,
                 fg="#83AAA7", font=("Segoe UI", 7, "bold")).pack(
                     side="bottom", anchor="w", padx=46, pady=32)

        panel = tk.Frame(shell, bg=self.WHITE)
        panel.pack(side="left", fill="both", expand=True)
        form = tk.Frame(panel, bg=self.WHITE, width=430)
        form.place(relx=0.5, rely=0.49, anchor="center", width=430)

        tk.Label(form, text="Selamat datang kembali", bg=self.WHITE,
                 fg=self.TEXT, font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(form, text="Masuk ke ruang kerja SEKAR untuk melanjutkan.",
                 bg=self.WHITE, fg=self.MUTED, font=("Segoe UI", 9)).pack(
                     anchor="w", pady=(8, 35))

        tk.Label(form, text="USERNAME", bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 8))
        self.username = ttk.Entry(form, style="Login.TEntry")
        self.username.pack(fill="x", ipady=4, pady=(0, 22))

        tk.Label(form, text="PASSWORD", bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 8))
        self.password = ttk.Entry(form, show="•", style="Login.TEntry")
        self.password.pack(fill="x", ipady=4, pady=(0, 9))

        self.message = tk.Label(form, text="", bg=self.WHITE, fg=self.ERROR,
                                font=("Segoe UI", 8), anchor="w", wraplength=420)
        self.message.pack(fill="x", pady=(0, 5))
        ttk.Button(form, text="Masuk ke Dashboard     →", style="Login.TButton",
                   command=self.login).pack(fill="x", ipady=3, pady=(12, 22))
        tk.Frame(form, bg=self.BORDER, height=1).pack(fill="x", pady=(0, 15))
        tk.Label(form, text="AKUN DEMO", bg=self.WHITE, fg="#98A8AA",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Label(form, text="Username: admin     Password: admin123", bg=self.WHITE,
                 fg=self.MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 0))

        self.password.bind("<Return>", lambda _event: self.login())
        self.username.bind("<Return>", lambda _event: self.password.focus_set())
        self.username.focus_set()

    def login(self):
        user = self.database.authenticate(self.username.get(), self.password.get())
        if user:
            self.window.destroy()
            self.on_success(user)
        else:
            self.message.config(text="Username atau password tidak sesuai. Silakan coba kembali.")
            self.password.delete(0, tk.END)
            self.password.focus_set()
