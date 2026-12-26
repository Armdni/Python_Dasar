"""Shell navigasi utama LuluCraft responsif dengan dukungan Fullscreen & transisi cepat."""
from __future__ import annotations

from typing import Callable, Dict, List, Optional, Set, Tuple

import customtkinter as ctk

from config.theme import Paths, Theme, font_sans, font_serif
from database.db_manager import DatabaseManager
from models.user import Pengguna
from services.analytics_service import AnalyticsService
from services.auth_service import AuthService
from services.craft_service import CraftService
from services.order_service import OrderService
from utils.image_helper import load_circle_ctk_image
from views.catalog_view import CatalogView
from views.components import apply_treeview_style, bind_click_recursive
from views.custom_order_view import CustomOrderView
from views.customers_view import CustomersExpensesView
from views.dashboard_view import DashboardView
from views.hpp_calculator_view import HPPCalculatorView
from views.inventory_view import InventoryView
from views.pos_view import POSView
from views.reports_view import ReportsView
from views.settings_view import SettingsView

# Label ringkas agar seluruh menu tetap muat rapi di layar 1024px–1920px
NAV_ITEMS: List[Tuple[str, str]] = [
    ("dashboard", "Dashboard"),
    ("catalog", "Katalog"),
    ("pos", "Kasir"),
    ("custom_orders", "PO Custom"),
    ("inventory", "Bahan"),
    ("hpp", "HPP"),
    ("customers", "Pelanggan"),
    ("reports", "Laporan"),
    ("settings", "Pengaturan"),
]


class MainWindow(ctk.CTkFrame):
    """Kerangka utama aplikasi dengan top strip, header grid anti-potong, dan navigasi role-based."""

    def __init__(
        self,
        master,
        db: DatabaseManager,
        auth_service: AuthService,
        craft_service: CraftService,
        order_service: OrderService,
        analytics_service: AnalyticsService,
        user: Pengguna,
        on_logout: Callable[[], None],
        on_toggle_fullscreen: Optional[Callable[[], bool]] = None,
        is_fullscreen: bool = False,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._db = db
        self._auth = auth_service
        self._craft = craft_service
        self._orders = order_service
        self._analytics = analytics_service
        self._user = user
        self._on_logout = on_logout
        self._on_toggle_fullscreen = on_toggle_fullscreen
        self._active_key = "dashboard"
        self._nav_buttons: Dict[str, ctk.CTkButton] = {}
        self._views: Dict[str, ctk.CTkFrame] = {}
        self._dirty_views: Set[str] = set()
        self._btn_fs: Optional[ctk.CTkButton] = None

        apply_treeview_style()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_announcement_bar()
        self._build_header(is_fullscreen)

        self.content = ctk.CTkFrame(self, fg_color=Theme.BG_CREAM, corner_radius=0)
        self.content.grid(row=2, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.navigate("dashboard")

    def _build_announcement_bar(self) -> None:
        bar = ctk.CTkFrame(self, fg_color=Theme.ANNOUNCEMENT_BAR, height=26, corner_radius=0)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        text = self._craft.get_settings().get(
            "announcement",
            "LuluCraft Studio  •  Kerajinan Tangan Penuh Kasih, Dibuat dalam Batch Kecil",
        )
        self.lbl_ann = ctk.CTkLabel(bar, text=text, font=font_sans(10), text_color="#F3E6D8")
        self.lbl_ann.pack(expand=True)

    def _build_header(self, is_fullscreen: bool) -> None:
        hdr = ctk.CTkFrame(
            self,
            fg_color=Theme.BG_CARD_SOFT,
            corner_radius=0,
            border_width=0,
        )
        hdr.grid(row=1, column=0, sticky="ew")
        hdr.grid_columnconfigure(0, weight=1)

        # Layout 3 kolom dengan grid() agar tombol kanan TIDAK PERNAH terpotong keluar layar
        inner = ctk.CTkFrame(hdr, fg_color="transparent")
        inner.grid(row=0, column=0, sticky="ew", padx=14, pady=6)
        inner.grid_columnconfigure(1, weight=1)

        # Kolom 0: Brand kiri
        brand = ctk.CTkFrame(inner, fg_color="transparent", cursor="hand2")
        brand.grid(row=0, column=0, sticky="w", padx=(0, 8))

        logo = load_circle_ctk_image(Paths.LOGO_CIRCLE, 40, border_color=Theme.BORDER_DARK, border_width=1)
        lbl_logo = ctk.CTkLabel(brand, text="", image=logo, cursor="hand2")
        lbl_logo.pack(side="left", padx=(0, 8))

        btxt = ctk.CTkFrame(brand, fg_color="transparent")
        btxt.pack(side="left")
        self.lbl_brand = ctk.CTkLabel(
            btxt,
            text=self._craft.get_settings().get("store_name", "LuluCraft").upper(),
            font=font_serif(14, "bold"),
            text_color=Theme.TEXT_PRIMARY,
            cursor="hand2",
        )
        self.lbl_brand.pack(anchor="w")
        self.lbl_tag = ctk.CTkLabel(
            btxt,
            text=self._craft.get_settings().get("store_tagline", "HANDMADE • HEARTMADE"),
            font=font_sans(7, "bold"),
            text_color=Theme.TERRACOTTA,
            cursor="hand2",
        )
        self.lbl_tag.pack(anchor="w")
        bind_click_recursive(brand, lambda: self.navigate("dashboard"))

        # Kolom 1: Navigasi horizontal tengah (difilter berdasarkan POLYMORPHISM hak_akses())
        nav_wrap = ctk.CTkFrame(inner, fg_color="transparent")
        nav_wrap.grid(row=0, column=1, sticky="ew", padx=4)

        nav_center = ctk.CTkFrame(nav_wrap, fg_color="transparent")
        nav_center.pack(anchor="center")

        allowed = set(self._user.hak_akses())
        for key, label in NAV_ITEMS:
            if key not in allowed:
                continue
            btn = ctk.CTkButton(
                nav_center,
                text=f" {label} ",
                height=32,
                width=0,
                corner_radius=8,
                font=font_sans(10, "bold"),
                cursor="hand2",
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(side="left", padx=1)
            self._nav_buttons[key] = btn

        # Kolom 2: User pill, Fullscreen toggle & Keluar
        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.grid(row=0, column=2, sticky="e", padx=(8, 0))

        first_name = self._user.nama_lengkap.split("(")[0].strip().split()[0]
        role_short = "Admin" if self._user.peran == "admin" else "Staf"
        user_pill = ctk.CTkFrame(
            right,
            fg_color=Theme.BG_WARM_ALT,
            corner_radius=14,
            border_width=1,
            border_color=Theme.BORDER,
        )
        user_pill.pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            user_pill,
            text=f"{first_name} • {role_short}",
            font=font_sans(10, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        ).pack(padx=10, pady=4)

        if self._on_toggle_fullscreen:
            self._btn_fs = ctk.CTkButton(
                right,
                text="🗗 Normal" if is_fullscreen else "⛶ Full",
                width=72,
                height=30,
                corner_radius=8,
                fg_color=Theme.BG_WARM_ALT,
                hover_color=Theme.BORDER,
                border_width=1,
                border_color=Theme.BORDER_DARK,
                text_color=Theme.TEXT_PRIMARY,
                font=font_sans(10, "bold"),
                cursor="hand2",
                command=self._on_toggle_fullscreen,
            )
            self._btn_fs.pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            right,
            text="Keluar",
            width=60,
            height=30,
            corner_radius=8,
            fg_color="transparent",
            hover_color=Theme.DANGER_BG,
            border_width=1,
            border_color=Theme.BORDER_DARK,
            text_color=Theme.DANGER,
            font=font_sans(10, "bold"),
            cursor="hand2",
            command=self._on_logout,
        ).pack(side="left")

        # Garis batas bawah tipis
        border_bottom = ctk.CTkFrame(hdr, fg_color=Theme.BORDER, height=1, corner_radius=0)
        border_bottom.grid(row=1, column=0, sticky="ew")

    def sync_fullscreen_button(self, is_fullscreen: bool) -> None:
        if self._btn_fs is not None:
            self._btn_fs.configure(text="🗗 Normal" if is_fullscreen else "⛶ Full")

    def _update_nav_styles(self) -> None:
        for key, btn in self._nav_buttons.items():
            if key == self._active_key:
                btn.configure(
                    fg_color=Theme.TERRACOTTA_SOFT,
                    hover_color=Theme.TERRACOTTA_SOFT,
                    text_color=Theme.TERRACOTTA,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=Theme.BG_WARM_ALT,
                    text_color=Theme.TEXT_SECONDARY,
                )

    def _get_or_create_view(self, key: str) -> Tuple[ctk.CTkFrame, bool]:
        if key in self._views:
            return self._views[key], False
        if key == "dashboard":
            view = DashboardView(self.content, self._craft, self._analytics, self.navigate)
        elif key == "catalog":
            view = CatalogView(self.content, self._craft, self._user, self._on_data_changed)
        elif key == "pos":
            view = POSView(self.content, self._craft, self._orders, self._user, self._on_data_changed)
        elif key == "custom_orders":
            view = CustomOrderView(self.content, self._orders, self._user, self._on_data_changed)
        elif key == "inventory":
            view = InventoryView(self.content, self._craft, self._user, self._on_data_changed)
        elif key == "hpp":
            view = HPPCalculatorView(self.content, self._craft, self._on_data_changed)
        elif key == "customers":
            view = CustomersExpensesView(self.content, self._craft, self._user, self._on_data_changed)
        elif key == "reports":
            view = ReportsView(self.content, self._craft, self._orders, self._analytics)
        elif key == "settings":
            view = SettingsView(self.content, self._db, self._auth, self._craft, self._on_settings_updated)
        else:
            view = DashboardView(self.content, self._craft, self._analytics, self.navigate)

        self._views[key] = view
        return view, True

    def navigate(self, key: str, param: Optional[str] = None) -> None:
        if key not in self._user.hak_akses():
            key = "dashboard"

        prev_key = self._active_key
        self._active_key = key
        self._update_nav_styles()
        # Segera repaint tombol navigasi aktif sebelum merender halaman berat
        self.update_idletasks()

        # Sembunyikan view lama dengan grid_remove() agar tidak mencuri event scroll/klik
        if prev_key in self._views and prev_key != key:
            self._views[prev_key].grid_remove()

        view, newly_created = self._get_or_create_view(key)
        view.grid(row=0, column=0, sticky="nsew")

        if key == "catalog" and param and hasattr(view, "set_category"):
            view.set_category(param)  # type: ignore[attr-defined]
            self._dirty_views.discard(key)
        elif not newly_created and key in self._dirty_views and hasattr(view, "refresh"):
            view.refresh()  # type: ignore[attr-defined]
            self._dirty_views.discard(key)

        if hasattr(view, "refresh_scrollregion"):
            self.after(60, view.refresh_scrollregion)  # type: ignore[attr-defined]

    def _on_data_changed(self) -> None:
        # Tandai view lain sebagai dirty — refresh lazy hanya saat dibuka agar UI tidak freeze
        for k in self._views:
            if k != self._active_key:
                self._dirty_views.add(k)

    def _on_settings_updated(self) -> None:
        st = self._craft.get_settings()
        self.lbl_ann.configure(text=st.get("announcement", "LuluCraft Studio"))
        self.lbl_brand.configure(text=st.get("store_name", "LuluCraft").upper())
        self.lbl_tag.configure(text=st.get("store_tagline", "HANDMADE • HEARTMADE"))
