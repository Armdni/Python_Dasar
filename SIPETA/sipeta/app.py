"""Titik masuk aplikasi SIPETA: inisialisasi jendela, login, dan tampilan."""

from __future__ import annotations

import sys
from typing import Any, Optional

import customtkinter as ctk
from PIL import Image, ImageTk

from . import config
from .logo import ensure_logo
from .services import AppContext
from .theme import C
from .utils import ensure_dirs, greeting
from .views.login import LoginView
from .views.main import MainFrame


class SipetaApp:
    """Kontroler utama aplikasi: menyimpan sesi pengguna dan mengatur tampilan."""

    def __init__(self) -> None:
        ctk.set_appearance_mode("light")
        ensure_dirs()
        ensure_logo(config.ASSETS_DIR)

        self.ctx = AppContext()
        self.user: Any = None
        self.main: Optional[MainFrame] = None
        self.login_view: Optional[LoginView] = None
        self._fullscreen = False
        self._icon: Any = None

        self.root = ctk.CTk()
        self.root.title(f"{config.APP_NAME} — Masuk")
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = min(1360, sw - 60), min(850, sh - 90)
        self.root.geometry(f"{w}x{h}+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 2 - 20)}")
        self.root.minsize(1180, 740)
        self.root.configure(fg_color=C["cyan_bg"])
        self._set_icon()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind_all("<F11>", self.toggle_fullscreen)
        self.root.bind_all("<Escape>", self._on_escape)
        self.show_login()

    # ------------------------------------------------------------- properties
    @property
    def can_edit(self) -> bool:
        """True jika pengguna boleh menambah/mengubah/menghapus data UMKM."""
        return self.user is not None and self.user.role in ("admin", "operator")

    @property
    def is_admin(self) -> bool:
        return self.user is not None and self.user.role == "admin"

    # ------------------------------------------------------------------ window
    def _set_icon(self) -> None:
        try:
            image = Image.open(config.LOGO_PATH).resize((64, 64), Image.LANCZOS)
            self._icon = ImageTk.PhotoImage(image)
            self.root.iconphoto(True, self._icon)
        except Exception:
            pass

    def _maximize(self) -> None:
        self.root.update_idletasks()
        try:
            if sys.platform.startswith("win"):
                self.root.state("zoomed")
            else:
                self.root.attributes("-zoomed", True)
        except Exception:
            try:
                self.root.geometry("1440x900+30+20")
            except Exception:
                pass

    def toggle_fullscreen(self, _event: Any = None) -> str:
        self._fullscreen = not self._fullscreen
        try:
            self.root.attributes("-fullscreen", self._fullscreen)
        except Exception:
            pass
        if self.main is not None:
            self.main.update_fullscreen_label(self._fullscreen)
        return "break"

    def _on_escape(self, _event: Any = None) -> Optional[str]:
        if self._fullscreen:
            self.toggle_fullscreen()
            return "break"
        return None

    def _on_close(self) -> None:
        try:
            if self.user is not None:
                self.ctx.auth.logout(self.user)
        except Exception:
            pass
        try:
            self.ctx.close()
        finally:
            self.root.destroy()

    # ------------------------------------------------------------------ alur
    def show_login(self) -> None:
        self.root.configure(fg_color=C["cyan_bg"])
        self.root.title(f"{config.APP_NAME} — Masuk")
        self.login_view = LoginView(self.root, self.ctx, self._on_login_success)
        self.login_view.pack(fill="both", expand=True)

    def _on_login_success(self, user: Any) -> None:
        if self.login_view is not None:
            self.login_view.destroy()
            self.login_view = None
        self.user = user
        self.root.configure(fg_color=C["page_bg"])
        self.main = MainFrame(self.root, self)
        self.main.pack(fill="both", expand=True)
        self._maximize()
        self.main.navigate("dashboard")
        nama_depan = (user.nama.split() or ["Pengguna"])[0]
        self.root.after(400, lambda: self.toast(
            f"{greeting()}, {nama_depan}! Selamat bekerja di SIPETA.", "info"))

    def logout(self) -> None:
        if self.user is not None:
            try:
                self.ctx.auth.logout(self.user)
            except Exception:
                pass
        if self.main is not None:
            self.main.destroy()
            self.main = None
        self.user = None
        self.show_login()

    # ------------------------------------------------------------- delegasi UI
    def toast(self, message: str, kind: str = "sukses") -> None:
        if self.main is not None:
            self.main.toast(message, kind)

    def navigate(self, name: str, **kwargs: Any) -> None:
        if self.main is not None:
            self.main.navigate(name, **kwargs)


def run() -> None:
    """Jalankan aplikasi desktop SIPETA."""
    app = SipetaApp()
    app.root.mainloop()
