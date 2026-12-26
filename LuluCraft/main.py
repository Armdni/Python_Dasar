"""Entry point aplikasi desktop LuluCraft (UMKM Kerajinan Tangan).

Jalankan dari terminal Visual Studio Code:
    python main.py

Pintasan layar penuh:
    F11 : Aktifkan / nonaktifkan mode Fullscreen
    Esc : Keluar dari mode Fullscreen
"""
from __future__ import annotations

import os
import sys

import customtkinter as ctk
from PIL import Image, ImageTk

from config.theme import Paths, Theme
from database.db_manager import DatabaseManager
from database.seeder import seed_database
from models.user import Pengguna
from services.analytics_service import AnalyticsService
from services.auth_service import AuthService
from services.craft_service import CraftService
from services.order_service import OrderService
from views.components import install_global_scroll_router
from views.login_view import LoginView
from views.main_window import MainWindow


class LuluCraftApp(ctk.CTk):
    """Kelas utama aplikasi desktop yang mengorkestrasi seluruh lapisan MVC/Service."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        # Status layar penuh (F11) & maximize awal
        self._is_fullscreen: bool = False
        self._was_maximized: bool = True

        self.title("LuluCraft — Sistem Manajemen UMKM Kerajinan")
        self.configure(fg_color=Theme.BG_CREAM)

        # Hitung ukuran awal aman agar tidak pernah terpotong di layar laptop / DPI tinggi
        self._configure_initial_window()

        # Pasang satu router mousewheel global agar scroll lancar di seluruh halaman
        install_global_scroll_router(self)

        # Pintasan keyboard layar penuh lintas OS
        self.bind("<F11>", self._on_f11)
        self.bind("<Escape>", self._on_escape)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Pasang ikon aplikasi dari logo bunga lili & kelinci
        self._icon_photo = None
        if os.path.exists(Paths.APP_ICON):
            try:
                with Image.open(Paths.APP_ICON) as pil_icon:
                    self._icon_photo = ImageTk.PhotoImage(pil_icon.copy())
                self.iconphoto(True, self._icon_photo)
            except Exception:
                pass

        # Inisialisasi basis data & seluruh service OOP
        Paths.ensure_dirs()
        self.db = DatabaseManager(Paths.DB_PATH)
        seed_database(self.db)

        self.auth_service = AuthService(self.db)
        self.craft_service = CraftService(self.db)
        self.order_service = OrderService(self.db)
        self.analytics_service = AnalyticsService(self.db)

        self._active_screen: ctk.CTkFrame | None = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.show_login()

        # Buka otomatis dalam keadaan Maximize agar tampilan lega & penuh di semua layar
        self.after(80, self.maximize_window)

    def _configure_initial_window(self) -> None:
        """Menyesuaikan ukuran dasar jendela dengan resolusi layar & skala DPI pengguna."""
        sw = max(800, self.winfo_screenwidth())
        sh = max(560, self.winfo_screenheight())

        # Skala CTk pada Windows (mis. 1.25 / 1.5) ikut memperbesar ukuran logis
        try:
            scale = float(ctk.ScalingTracker.get_window_scaling(self))
        except Exception:
            scale = 1.0
        scale = max(1.0, scale)

        logical_sw = int(sw / scale)
        logical_sh = int(sh / scale)

        # Ukuran minimum aman agar jendela selalu bisa diperkecil maupun di-maximize
        min_w = min(840, max(640, logical_sw - 40))
        min_h = min(520, max(440, logical_sh - 70))
        self.minsize(min_w, min_h)

        # Geometri fallback saat user keluar dari maximize
        init_w = min(1240, max(min_w, int(logical_sw * 0.94)))
        init_h = min(740, max(min_h, int(logical_sh * 0.88)))
        pos_x = max(0, (logical_sw - init_w) // 2)
        pos_y = max(0, (logical_sh - init_h) // 2 - 12)
        self.geometry(f"{init_w}x{init_h}+{pos_x}+{pos_y}")
        self.resizable(True, True)

    def maximize_window(self) -> None:
        """Memaksimalkan jendela mengikuti ukuran penuh layar kerja OS."""
        if self._is_fullscreen:
            return
        try:
            if sys.platform.startswith("win") or sys.platform == "darwin":
                self.state("zoomed")
            else:
                try:
                    self.attributes("-zoomed", True)
                except Exception:
                    sw = self.winfo_screenwidth()
                    sh = self.winfo_screenheight()
                    self.geometry(f"{sw}x{sh}+0+0")
            self._was_maximized = True
        except Exception:
            try:
                sw = self.winfo_screenwidth()
                sh = self.winfo_screenheight()
                self.geometry(f"{sw}x{sh}+0+0")
            except Exception:
                pass

    @property
    def is_fullscreen(self) -> bool:
        return self._is_fullscreen

    def toggle_fullscreen(self) -> bool:
        """Mengaktifkan / menonaktifkan mode Fullscreen penuh (seperti tombol F11)."""
        self._is_fullscreen = not self._is_fullscreen
        try:
            self.attributes("-fullscreen", self._is_fullscreen)
            if not self._is_fullscreen and self._was_maximized:
                self.after(40, self.maximize_window)
        except Exception:
            # Fallback jika WM tidak mendukung -fullscreen
            if self._is_fullscreen:
                sw = self.winfo_screenwidth()
                sh = self.winfo_screenheight()
                self.geometry(f"{sw}x{sh}+0+0")
            else:
                self.maximize_window()

        if self._active_screen is not None and hasattr(self._active_screen, "sync_fullscreen_button"):
            self._active_screen.sync_fullscreen_button(self._is_fullscreen)  # type: ignore[attr-defined]
        return self._is_fullscreen

    def _on_f11(self, _event=None) -> str:
        self.toggle_fullscreen()
        return "break"

    def _on_escape(self, _event=None) -> None:
        if self._is_fullscreen:
            self.toggle_fullscreen()

    def _on_close(self) -> None:
        try:
            self.quit()
        finally:
            self.destroy()

    def _clear_screen(self) -> None:
        if self._active_screen is not None:
            self._active_screen.destroy()
            self._active_screen = None

    def show_login(self) -> None:
        self._clear_screen()
        self.title("LuluCraft — Masuk ke Studio")
        login = LoginView(
            self,
            self.auth_service,
            self._on_login_success,
            on_toggle_fullscreen=self.toggle_fullscreen,
            is_fullscreen=self._is_fullscreen,
        )
        login.grid(row=0, column=0, sticky="nsew")
        self._active_screen = login

    def _on_login_success(self, user: Pengguna) -> None:
        self._clear_screen()
        self.title(f"LuluCraft — Studio Manajemen ({user.nama_lengkap})")
        shell = MainWindow(
            self,
            db=self.db,
            auth_service=self.auth_service,
            craft_service=self.craft_service,
            order_service=self.order_service,
            analytics_service=self.analytics_service,
            user=user,
            on_logout=self._on_logout,
            on_toggle_fullscreen=self.toggle_fullscreen,
            is_fullscreen=self._is_fullscreen,
        )
        shell.grid(row=0, column=0, sticky="nsew")
        self._active_screen = shell
        if not self._is_fullscreen:
            self.after(30, self.maximize_window)

    def _on_logout(self) -> None:
        self.auth_service.logout()
        self.show_login()


def main() -> None:
    app = LuluCraftApp()
    app.mainloop()


if __name__ == "__main__":
    main()
