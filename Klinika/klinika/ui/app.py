"""Aplikasi utama Klinika: jendela, sesi login, navigasi berbasis peran, dan layar penuh."""
import tkinter as tk

import customtkinter as ctk

from ..config import APP_NAME, short_name
from ..core import Database, Services
from .login_view import LoginView
from .sidebar import Sidebar
from .theme import BG, CARD
from .topbar import TopBar
from .widgets import Toast, ask_confirm

PAGES = {
    "dashboard": {
        "label": "Dashboard", "icon": "🏠", "title": "Dashboard",
        "subtitle": "Ringkasan aktivitas klinik hari ini", "roles": None,
    },
    "pasien": {
        "label": "Data Pasien", "icon": "👥", "title": "Data Pasien",
        "subtitle": "Kelola master data dan identitas pasien klinik",
        "roles": {"admin", "dokter", "perawat", "kasir"},
    },
    "pendaftaran": {
        "label": "Pendaftaran", "icon": "📝", "title": "Pendaftaran & Antrean",
        "subtitle": "Daftarkan pasien dan pantau antrean poli hari ini",
        "roles": {"admin", "dokter", "perawat", "kasir"},
    },
    "pemeriksaan": {
        "label": "Pemeriksaan", "icon": "🩺", "title": "Pemeriksaan Pasien",
        "subtitle": "Catat SOAP, diagnosis ICD, dan resep obat",
        "roles": {"admin", "dokter"},
    },
    "farmasi": {
        "label": "Farmasi", "icon": "💊", "title": "Farmasi & Stok Obat",
        "subtitle": "Kelola persediaan obat dan stok masuk",
        "roles": {"admin", "apoteker"},
    },
    "kasir": {
        "label": "Kasir", "icon": "💳", "title": "Kasir & Pembayaran",
        "subtitle": "Proses tagihan pasien dan terima pembayaran",
        "roles": {"admin", "kasir"},
    },
    "laporan": {
        "label": "Laporan", "icon": "📊", "title": "Laporan & Statistik",
        "subtitle": "Analisis kunjungan, pendapatan, dan diagnosis",
        "roles": {"admin", "dokter"},
    },
    "pengguna": {
        "label": "Pengguna", "icon": "👤", "title": "Manajemen Pengguna",
        "subtitle": "Kelola akun staf dan hak akses setiap peran",
        "roles": {"admin"},
    },
    "pengaturan": {
        "label": "Pengaturan", "icon": "⚙️", "title": "Pengaturan",
        "subtitle": "Profil klinik, pencadangan data, dan informasi aplikasi",
        "roles": {"admin"},
    },
}
PAGE_ORDER = ["dashboard", "pasien", "pendaftaran", "pemeriksaan", "farmasi", "kasir",
              "laporan", "pengguna", "pengaturan"]


class KlinikaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} — Clinic Management System")
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        width = min(1440, max(screen_w - 60, 1100))
        height = min(900, max(screen_h - 90, 700))
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 2, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(1180, 700)
        self.configure(fg_color=BG)

        self.services = Services(Database.instance())
        self.user = None
        self.sidebar = None
        self.topbar = None
        self.content = None
        self.login_view = None
        self._current_view = None
        self._current_key = None
        self._fullscreen = False
        self._active_toast = None

        self.bind("<F11>", self._on_f11)
        self.bind("<Escape>", self._on_escape)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        from .views import VIEWS
        self._views = VIEWS
        self.show_login()

    # ------------------------------------------------------------------ login / shell
    def show_login(self, message=None):
        self._fullscreen = False
        try:
            self.attributes("-fullscreen", False)
        except tk.TclError:
            pass
        self.user = None
        self.sidebar = None
        self.topbar = None
        self.content = None
        self._current_view = None
        self._current_key = None
        for child in self.winfo_children():
            child.destroy()
        self.configure(fg_color=CARD)
        self.login_view = LoginView(self, self, notice=message)
        self.login_view.pack(fill="both", expand=True)

    def on_login_success(self, user):
        self.user = user
        for child in self.winfo_children():
            child.destroy()
        self.login_view = None
        self.configure(fg_color=BG)
        self.build_shell()
        self.navigate("dashboard")
        self.after(300, lambda: Toast.show(self, f"Selamat datang, {short_name(user.full_name, 26)}! 👋", "success"))

    def rebuild_shell(self):
        for child in self.winfo_children():
            child.destroy()
        self.sidebar = None
        self.topbar = None
        self.content = None
        self.main_area = None
        self._current_view = None
        self.configure(fg_color=BG)
        self.build_shell()

    def build_shell(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.sidebar = Sidebar(self, self)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)
        self.main_area = main

        self.topbar = TopBar(main, self)
        self.topbar.grid(row=0, column=0, sticky="ew")

        self.content = ctk.CTkScrollableFrame(main, fg_color=BG, corner_radius=0,
                                              scrollbar_button_color="#C9DBF5",
                                              scrollbar_button_hover_color="#A9C4EE")
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------ navigasi
    def can_access(self, key):
        if self.user is None or key not in PAGES:
            return False
        roles = PAGES[key]["roles"]
        return roles is None or self.user.role in roles

    def visible_pages(self):
        return [key for key in PAGE_ORDER if self.can_access(key)]

    def page_meta(self, key):
        return PAGES[key]

    def navigate(self, key, **kwargs):
        if not self.can_access(key):
            key = "dashboard"
            kwargs = {}
        if self._views.get(key) is None:
            key = "dashboard"
            kwargs = {}
        if self._current_view is not None:
            try:
                self._current_view.destroy()
            except tk.TclError:
                pass
            self._current_view = None
        self._current_key = key
        meta = PAGES[key]
        if self.topbar is not None:
            self.topbar.set_page(meta["title"], meta["subtitle"])
        if self.sidebar is not None:
            self.sidebar.set_active(key)
        self._current_view = self._views[key](self.content, self, **kwargs)
        self.after_idle(self._scroll_top)

    def _scroll_top(self):
        try:
            self.content._parent_canvas.yview_moveto(0.0)
        except Exception:
            pass

    # ------------------------------------------------------------------ jendela
    def toggle_fullscreen(self):
        self._fullscreen = not self._fullscreen
        try:
            self.attributes("-fullscreen", self._fullscreen)
        except tk.TclError:
            pass
        if self.topbar is not None:
            self.topbar.set_fullscreen(self._fullscreen)

    def _on_f11(self, event=None):
        self.toggle_fullscreen()
        return "break"

    def _on_escape(self, event=None):
        if self._fullscreen:
            self.toggle_fullscreen()
        return None

    def logout(self):
        name = self.user.full_name if self.user else ""
        if ask_confirm(self, "Keluar dari Klinika", f"Yakin ingin keluar dari akun {name}?", confirm_text="Ya, keluar", danger=True):
            self.show_login("Anda telah keluar dari aplikasi. Sampai jumpa kembali! 👋")

    def _on_close(self):
        try:
            self.services.db.close()
        except Exception:
            pass
        self.destroy()


def run():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    app = KlinikaApp()
    app.mainloop()
