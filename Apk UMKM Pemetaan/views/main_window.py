"""Jendela Utama Aplikasi (Shell Sidebar + Header + Navigasi Halaman + Fullscreen)."""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Tuple

import customtkinter as ctk

import config
from database.connection import DatabaseManager
from database.repositories import (
    ActivityLogRepository,
    KategoriRepository,
    SettingsRepository,
    UMKMRepository,
    UserRepository,
    WilayahRepository,
)
from models.umkm import UMKM
from models.user import User
from services.auth_service import AuthService
from utils.image_utils import generate_app_assets, load_resized_image
from utils.scrolling import SmoothScrollController
from utils.theme import ThemeManager
from views.base_view import BaseView
from views.components.widgets import show_toast
from views.dashboard_view import DashboardView
from views.log_view import LogView
from views.login_view import LoginView
from views.map_view import MapView
from views.master_view import MasterView
from views.report_view import ReportView
from views.settings_view import SettingsView
from views.umkm_view import UMKMView
from views.users_view import UsersView


class MainWindow(ctk.CTk):
    """Root application window dengan dukungan fullscreen (F11/Esc) & smooth scrolling."""

    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self.db = db
        self.kategori_repo = KategoriRepository(db)
        self.wilayah_repo = WilayahRepository(db)
        self.umkm_repo = UMKMRepository(db)
        self.user_repo = UserRepository(db)
        self.log_repo = ActivityLogRepository(db)
        self.settings_repo = SettingsRepository(db)
        self.auth_service = AuthService(self.user_repo, self.log_repo)

        saved_theme = self.settings_repo.get("theme", "light")
        self.theme = ThemeManager(initial_mode=saved_theme)
        self.scroll_controller = SmoothScrollController(self)

        self._fullscreen = False
        self._views: Dict[str, BaseView] = {}
        self._nav_buttons: Dict[str, ctk.CTkButton] = {}
        self._current_page: str = "dashboard"
        self._login_view: LoginView | None = None
        self._shell_frame: ctk.CTkFrame | None = None
        self._clock_after_id: str | None = None

        self.title(f"{config.APP_NAME} — {config.APP_SUBTITLE}")
        self.geometry("1360x780")
        self.minsize(1060, 660)
        self.configure(fg_color=self.theme.colors["bg"])
        self._set_window_icon()
        self.theme.apply_ttk_styles()

        # Shortcut Keyboard global
        self.bind("<F11>", lambda _e: self.toggle_fullscreen())
        self.bind("<Escape>", lambda _e: self.exit_fullscreen())
        self.bind("<Control-f>", self._shortcut_search)
        self.bind("<Control-F>", self._shortcut_search)

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._show_login()

    def _set_window_icon(self) -> None:
        try:
            logo_path, _ = generate_app_assets()
            from PIL import ImageTk

            pil = load_resized_image(logo_path, (64, 64))
            if pil:
                self._icon_photo = ImageTk.PhotoImage(pil)
                self.iconphoto(False, self._icon_photo)
        except Exception:
            pass

    def toggle_fullscreen(self) -> None:
        self._fullscreen = not self._fullscreen
        self.attributes("-fullscreen", self._fullscreen)
        if hasattr(self, "btn_fullscreen") and self.btn_fullscreen.winfo_exists():
            self.btn_fullscreen.configure(
                text="🗗 Keluar Layar Penuh" if self._fullscreen else "⛶ Layar Penuh (F11)"
            )

    def exit_fullscreen(self) -> None:
        if self._fullscreen:
            self._fullscreen = False
            self.attributes("-fullscreen", False)
            if hasattr(self, "btn_fullscreen") and self.btn_fullscreen.winfo_exists():
                self.btn_fullscreen.configure(text="⛶ Layar Penuh (F11)")

    def _shortcut_search(self, _event=None) -> None:
        if self._shell_frame is None:
            return
        self.navigate("umkm")
        view = self._views.get("umkm")
        if isinstance(view, UMKMView):
            view.focus_search()

    def _show_login(self) -> None:
        if self._clock_after_id:
            self.after_cancel(self._clock_after_id)
            self._clock_after_id = None
        if self._shell_frame is not None:
            self._shell_frame.destroy()
            self._shell_frame = None
        self._views.clear()
        self._nav_buttons.clear()

        self._login_view = LoginView(
            self,
            theme=self.theme,
            auth_service=self.auth_service,
            on_login_success=self._on_login_success,
            on_theme_change=lambda m: self.settings_repo.set("theme", m),
        )
        self._login_view.pack(fill="both", expand=True)

    def _on_login_success(self, user: User) -> None:
        if self._login_view is not None:
            self._login_view.destroy()
            self._login_view = None
        self._build_shell(user)
        self.navigate("dashboard")
        show_toast(self, f"Selamat datang kembali, {user.nama_lengkap}!", kind="success")

    def _build_shell(self, user: User) -> None:
        c = self.theme.colors
        self._shell_frame = ctk.CTkFrame(self, fg_color=c["bg"], corner_radius=0)
        self._shell_frame.pack(fill="both", expand=True)
        self._shell_frame.grid_rowconfigure(0, weight=1)
        self._shell_frame.grid_columnconfigure(1, weight=1)

        # Sidebar Modern
        self.sidebar = ctk.CTkFrame(self._shell_frame, width=250, fg_color=c["sidebar"], corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(2, weight=1)

        # Brand
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="ew", padx=18, pady=(20, 14))
        logo_path, _ = generate_app_assets()
        logo_pil = load_resized_image(logo_path, (42, 42))
        if logo_pil:
            self._sb_logo = ctk.CTkImage(light_image=logo_pil, dark_image=logo_pil, size=(42, 42))
            ctk.CTkLabel(brand, image=self._sb_logo, text="").pack(side="left", padx=(0, 10))
        brand_txt = ctk.CTkFrame(brand, fg_color="transparent")
        brand_txt.pack(side="left", fill="x")
        ctk.CTkLabel(brand_txt, text="SI-PETA UMKM", font=(config.FONT_FAMILY, 14, "bold"), text_color="#FFFFFF").pack(anchor="w")
        ctk.CTkLabel(brand_txt, text="Kota Pematangsiantar", font=(config.FONT_FAMILY, 10), text_color="#5EEAD4").pack(anchor="w")

        # Pemisah tipis
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#1E293B").grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))

        # Daftar Menu Navigasi
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.grid(row=2, column=0, sticky="nsew", padx=12)

        menu_items: List[Tuple[str, str, str]] = [
            ("dashboard", "📊  Dashboard", "dashboard:view"),
            ("umkm", "🏪  Data UMKM", "umkm:view"),
            ("map", "🗺  Peta Interaktif", "map:view"),
            ("master", "🗂  Master Data", "master:view"),
            ("report", "📄  Laporan & Ekspor", "report:view"),
            ("users", "👤  Pengguna", "users:manage"),
            ("logs", "🧾  Log Aktivitas", "logs:view"),
            ("settings", "⚙  Pengaturan", "dashboard:view"),
        ]
        for key, label, perm in menu_items:
            if not self.auth_service.can(perm):
                continue
            btn = ctk.CTkButton(
                nav_frame,
                text=label,
                anchor="w",
                height=42,
                corner_radius=10,
                font=(config.FONT_FAMILY, 12, "bold"),
                fg_color="transparent",
                hover_color=c["sidebar_hover"],
                text_color=c["sidebar_text"],
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", pady=3)
            self._nav_buttons[key] = btn

        # Footer Sidebar: Kartu Profil User + Logout
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#1E293B").grid(row=3, column=0, sticky="ew", padx=16, pady=(6, 10))
        user_box = ctk.CTkFrame(self.sidebar, fg_color="#1E293B", corner_radius=12)
        user_box.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 16))
        ctk.CTkLabel(
            user_box, text=user.nama_lengkap, font=(config.FONT_FAMILY, 12, "bold"), text_color="#FFFFFF", anchor="w",
        ).pack(fill="x", padx=12, pady=(10, 0))
        ctk.CTkLabel(
            user_box, text=f"@{user.username}  •  {user.role.value}",
            font=(config.FONT_FAMILY, 10), text_color="#5EEAD4", anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkButton(
            user_box, text="⎋ Keluar (Logout)", height=30, corner_radius=8,
            fg_color="#334155", hover_color="#EF4444", font=(config.FONT_FAMILY, 10, "bold"),
            command=self._logout,
        ).pack(fill="x", padx=10, pady=(0, 10))

        # Area Kanan: Header + Konten
        self.main_area = ctk.CTkFrame(self._shell_frame, fg_color=c["bg"], corner_radius=0)
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        self.header = ctk.CTkFrame(
            self.main_area, height=68, fg_color=c["surface"],
            border_color=c["border"], border_width=1, corner_radius=0,
        )
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)
        self.header.grid_columnconfigure(0, weight=1)

        title_wrap = ctk.CTkFrame(self.header, fg_color="transparent")
        title_wrap.grid(row=0, column=0, sticky="w", padx=22, pady=10)
        self.hdr_title = ctk.CTkLabel(title_wrap, text="Dashboard", font=(config.FONT_FAMILY, 18, "bold"), text_color=c["text"])
        self.hdr_title.pack(anchor="w")
        self.hdr_sub = ctk.CTkLabel(title_wrap, text="", font=(config.FONT_FAMILY, 10), text_color=c["text_muted"])
        self.hdr_sub.pack(anchor="w")

        hdr_actions = ctk.CTkFrame(self.header, fg_color="transparent")
        hdr_actions.grid(row=0, column=1, sticky="e", padx=20)

        self.clock_lbl = ctk.CTkLabel(hdr_actions, text="", font=(config.FONT_FAMILY, 11), text_color=c["text_muted"])
        self.clock_lbl.pack(side="left", padx=(0, 14))

        self.btn_theme = ctk.CTkButton(
            hdr_actions,
            text="☀ Terang" if self.theme.is_dark else "🌙 Gelap",
            width=92, height=34, corner_radius=8,
            fg_color=c["surface_alt"], border_color=c["border"], border_width=1,
            text_color=c["text"], hover_color=c["border"],
            command=self.toggle_theme,
        )
        self.btn_theme.pack(side="left", padx=4)

        self.btn_fullscreen = ctk.CTkButton(
            hdr_actions,
            text="🗗 Keluar Layar Penuh" if self._fullscreen else "⛶ Layar Penuh (F11)",
            width=142, height=34, corner_radius=8,
            fg_color=c["surface_alt"], border_color=c["border"], border_width=1,
            text_color=c["text"], hover_color=c["border"],
            command=self.toggle_fullscreen,
        )
        self.btn_fullscreen.pack(side="left", padx=(4, 0))

        self.content = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self._update_clock()

    def _update_clock(self) -> None:
        if hasattr(self, "clock_lbl") and self.clock_lbl.winfo_exists():
            now = datetime.now()
            self.clock_lbl.configure(text=now.strftime("%d/%m/%Y  •  %H:%M:%S"))
            self._clock_after_id = self.after(1000, self._update_clock)

    def _get_or_create_view(self, key: str) -> BaseView:
        if key in self._views:
            return self._views[key]
        registry = {
            "dashboard": DashboardView,
            "umkm": UMKMView,
            "map": MapView,
            "master": MasterView,
            "report": ReportView,
            "users": UsersView,
            "logs": LogView,
            "settings": SettingsView,
        }
        view_cls = registry[key]
        view = view_cls(self.content, self)
        self._views[key] = view
        return view

    def navigate(self, key: str) -> None:
        if key not in self._nav_buttons:
            return
        c = self.theme.colors
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(fg_color=c["sidebar_active"], text_color=c["sidebar_text_active"])
            else:
                btn.configure(fg_color="transparent", text_color=c["sidebar_text"])

        if self._current_page in self._views:
            self._views[self._current_page].grid_forget()

        self._current_page = key
        view = self._get_or_create_view(key)
        view.grid(row=0, column=0, sticky="nsew")
        self.hdr_title.configure(text=view.page_title)
        self.hdr_sub.configure(text=view.page_subtitle)
        view.on_show()

    def focus_umkm_on_map(self, umkm: UMKM) -> None:
        self.navigate("map")
        map_view = self._views.get("map")
        if isinstance(map_view, MapView):
            map_view.focus_umkm(umkm)

    def toggle_theme(self) -> None:
        mode = self.theme.toggle()
        self.settings_repo.set("theme", mode)
        c = self.theme.colors
        self.configure(fg_color=c["bg"])
        if self._shell_frame:
            self._shell_frame.configure(fg_color=c["bg"])
        if hasattr(self, "main_area"):
            self.main_area.configure(fg_color=c["bg"])
        if hasattr(self, "content"):
            self.theme.sync_widget_colors(self.content)
        if hasattr(self, "header"):
            self.header.configure(fg_color=c["surface"], border_color=c["border"])
            self.hdr_title.configure(text_color=c["text"])
            self.hdr_sub.configure(text_color=c["text_muted"])
            self.clock_lbl.configure(text_color=c["text_muted"])
            self.btn_theme.configure(
                text="☀ Terang" if self.theme.is_dark else "🌙 Gelap",
                fg_color=c["surface_alt"], border_color=c["border"], text_color=c["text"],
            )
            self.btn_fullscreen.configure(
                fg_color=c["surface_alt"], border_color=c["border"], text_color=c["text"],
            )
        for v in self._views.values():
            v.apply_theme()

    def _logout(self) -> None:
        self.auth_service.logout()
        self._show_login()

    def _on_close(self) -> None:
        if self._clock_after_id:
            try:
                self.after_cancel(self._clock_after_id)
            except Exception:
                pass
        self.db.close()
        self.destroy()
