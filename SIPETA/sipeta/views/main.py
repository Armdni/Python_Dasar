"""Kerangka utama aplikasi: sidebar, header, navigasi halaman, dan toast."""

from __future__ import annotations

from typing import Any, Optional

import customtkinter as ctk
from PIL import Image

from .. import config
from ..theme import C, font
from ..utils import timestamp_nama
from .components import make_avatar
from .dashboard import DashboardPage
from .dialogs import ActivityDialog, ConfirmDialog
from .laporan import LaporanPage
from .pengaturan import PengaturanPage
from .peta import PetaPage
from .umkm import UmkmPage

MENU_ITEMS = [
    ("dashboard", "Dashboard", "▦"),
    ("umkm", "Data UMKM", "▤"),
    ("peta", "Peta Sebaran", "◈"),
    ("laporan", "Laporan", "▥"),
    ("pengaturan", "Pengaturan", "⚙"),
]

PAGE_META = {
    "dashboard": ("Dashboard", "Ringkasan sebaran dan performa UMKM Kota Pematangsiantar"),
    "umkm": ("Data UMKM", "Kelola data usaha mikro, kecil, dan menengah"),
    "peta": ("Peta Sebaran", "Sebaran lokasi UMKM pada peta interaktif"),
    "laporan": ("Laporan", "Rekapitulasi dan ekspor laporan UMKM"),
    "pengaturan": ("Pengaturan", "Profil instansi, cadangan data, dan pengguna"),
}

PAGES = {
    "dashboard": DashboardPage,
    "umkm": UmkmPage,
    "peta": PetaPage,
    "laporan": LaporanPage,
    "pengaturan": PengaturanPage,
}


class MainFrame(ctk.CTkFrame):
    """Tampilan utama setelah login: sidebar teal + area konten."""

    def __init__(self, master: Any, app: Any) -> None:
        super().__init__(master, fg_color=C["page_bg"], corner_radius=0)
        self.app = app
        self.ctx = app.ctx
        self.user = app.user
        self.can_edit = app.can_edit
        self.is_admin = app.is_admin
        self.current: Optional[str] = None
        self.current_kwargs: dict[str, Any] = {}
        self.page: Any = None
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        self._toast_frame: Optional[ctk.CTkFrame] = None
        self._toast_job: Optional[str] = None
        self._logo_image: Any = None

        self._build_sidebar()
        self._build_content()

    # ----------------------------------------------------------------- sidebar
    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(self, width=244, fg_color=C["primary"], corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self.sidebar = sidebar

        # Brand
        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=16, pady=(18, 4))
        try:
            logo = Image.open(config.LOGO_PATH)
            self._logo_image = ctk.CTkImage(light_image=logo, dark_image=logo, size=(46, 46))
            ctk.CTkLabel(brand, image=self._logo_image, text="", width=46).pack(side="left", padx=(2, 8))
        except Exception:
            make_avatar(brand, "S", C["yellow"], size=44, font_size=18,
                        text_color=C["navy"]).pack(side="left", padx=(2, 8))
        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left")
        ctk.CTkLabel(brand_text, text="SIPETA", font=font(19, "bold"),
                     text_color="#FFFFFF", anchor="w").pack(anchor="w")
        ctk.CTkLabel(brand_text, text="Pemetaan UMKM", font=font(9),
                     text_color="#CDEFEE", anchor="w").pack(anchor="w")

        ctk.CTkLabel(sidebar, text="MENU UTAMA", font=font(9, "bold"),
                     text_color="#9FE0DE", anchor="w").pack(anchor="w", padx=22, pady=(18, 6))

        for key, label, glyph in MENU_ITEMS:
            if key == "pengaturan" and not self.is_admin:
                continue
            btn = ctk.CTkButton(
                sidebar, text=f"  {glyph}    {label}", anchor="w", height=42,
                corner_radius=10, fg_color="transparent", hover_color="#1B918F",
                text_color="#DCF5F4", font=font(12, "bold"),
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[key] = btn

        # Bagian bawah sidebar
        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=14, pady=(0, 14))

        promo = ctk.CTkFrame(bottom, fg_color="#1B918F", corner_radius=14)
        promo.pack(fill="x", pady=(0, 10))
        promo_in = ctk.CTkFrame(promo, fg_color="transparent")
        promo_in.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(promo_in, text="Cadangkan Data", font=font(12, "bold"),
                     text_color="#FFFFFF", anchor="w").pack(anchor="w")
        ctk.CTkLabel(promo_in, text="Simpan salinan database agar data UMKM tetap aman.",
                     font=font(9), text_color="#D9F6F5", justify="left",
                     wraplength=164, anchor="w").pack(anchor="w", pady=(2, 0))
        ctk.CTkButton(
            promo_in, text="Backup Sekarang", height=30, corner_radius=8,
            fg_color=C["yellow"], hover_color=C["yellow_dark"], text_color=C["navy"],
            font=font(10, "bold"), command=self._quick_backup,
        ).pack(fill="x", pady=(10, 0))

        user_card = ctk.CTkFrame(bottom, fg_color="#1B918F", corner_radius=12)
        user_card.pack(fill="x")
        user_in = ctk.CTkFrame(user_card, fg_color="transparent")
        user_in.pack(fill="x", padx=10, pady=10)
        make_avatar(user_in, self.user.inisial, C["yellow"], size=36, font_size=12,
                    text_color=C["navy"]).pack(side="left", padx=(0, 10))
        user_text = ctk.CTkFrame(user_in, fg_color="transparent")
        user_text.pack(side="left", fill="x", expand=True)
        nama = self.user.nama if len(self.user.nama) <= 18 else self.user.nama[:17] + "…"
        ctk.CTkLabel(user_text, text=nama, font=font(11, "bold"), text_color="#FFFFFF",
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(user_text, text=self.user.role_label, font=font(9),
                     text_color="#CDEFEE", anchor="w").pack(anchor="w")

        ctk.CTkButton(
            bottom, text="Keluar dari Akun", height=36, corner_radius=10,
            fg_color="#17827F", hover_color="#116967", text_color="#E4FAF9",
            font=font(11, "bold"), command=self._logout,
        ).pack(fill="x", pady=(8, 0))

    # ----------------------------------------------------------------- content
    def _build_content(self) -> None:
        header = ctk.CTkFrame(self, fg_color=C["page_bg"], corner_radius=0)
        header.pack(fill="x", padx=24, pady=(16, 8))

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", fill="y")
        self.lbl_title = ctk.CTkLabel(title_box, text="Dashboard", font=font(21, "bold"),
                                      text_color=C["navy"], anchor="w")
        self.lbl_title.pack(anchor="w")
        self.lbl_subtitle = ctk.CTkLabel(title_box, text="", font=font(11),
                                         text_color=C["muted"], anchor="w")
        self.lbl_subtitle.pack(anchor="w", pady=(1, 0))

        tools = ctk.CTkFrame(header, fg_color="transparent")
        tools.pack(side="right")

        self.btn_full = ctk.CTkButton(
            tools, text="Layar Penuh", width=108, height=38, corner_radius=10,
            fg_color=C["card"], hover_color=C["primary_soft"], text_color=C["navy"],
            border_width=1, border_color=C["border_strong"], font=font(11, "bold"),
            command=self.app.toggle_fullscreen,
        )
        self.btn_full.pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            tools, text="Aktivitas", width=92, height=38, corner_radius=10,
            fg_color=C["card"], hover_color=C["primary_soft"], text_color=C["navy"],
            border_width=1, border_color=C["border_strong"], font=font(11, "bold"),
            command=self._open_activity,
        ).pack(side="right", padx=(8, 0))

        self.entry_search = ctk.CTkEntry(
            tools, width=250, height=38, corner_radius=10,
            placeholder_text="Cari UMKM, pemilik, alamat...",
            fg_color=C["card"], border_width=1, border_color=C["border_strong"],
            text_color=C["navy"], placeholder_text_color=C["muted_light"],
            font=font(11),
        )
        self.entry_search.pack(side="right")
        self.entry_search.bind("<Return>", self._on_search)

        self.page_container = ctk.CTkFrame(self, fg_color=C["page_bg"], corner_radius=0)
        self.page_container.pack(fill="both", expand=True)

    # --------------------------------------------------------------- navigasi
    def navigate(self, name: str, **kwargs: Any) -> None:
        allowed = {"dashboard", "umkm", "peta", "laporan"}
        if self.is_admin:
            allowed.add("pengaturan")
        if name not in allowed:
            name = "dashboard"
        if self.page is not None:
            self.page.destroy()
            self.page = None

        self.current = name
        self.current_kwargs = dict(kwargs)
        title, subtitle = PAGE_META[name]
        self.lbl_title.configure(text=title)
        self.lbl_subtitle.configure(text=subtitle)
        self.app.root.title(f"SIPETA — {title}")

        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(fg_color="#FFFFFF", text_color=C["primary_dark"],
                              hover_color="#F0FAF9")
            else:
                btn.configure(fg_color="transparent", text_color="#DCF5F4",
                              hover_color="#1B918F")

        self.page = PAGES[name](self.page_container, self.app, **kwargs)
        self.page.pack(fill="both", expand=True, padx=22, pady=(2, 14))

    def _on_search(self, _event: Any = None) -> None:
        query = self.entry_search.get().strip()
        self.entry_search.delete(0, "end")
        self.navigate("umkm", search=query)

    # ------------------------------------------------------------------ toast
    def toast(self, message: str, kind: str = "sukses") -> None:
        if self._toast_frame is not None:
            try:
                self._toast_frame.destroy()
            except Exception:
                pass
        if self._toast_job is not None:
            try:
                self.after_cancel(self._toast_job)
            except Exception:
                pass
        palette = {
            "sukses": (C["navy"], "✓"),
            "error": (C["red"], "!"),
            "info": (C["primary_dark"], "i"),
        }
        bg, glyph = palette.get(kind, palette["sukses"])
        frame = ctk.CTkFrame(self, fg_color=bg, corner_radius=12)
        ctk.CTkLabel(frame, text=f"  {glyph}   {message}  ", font=font(11, "bold"),
                     text_color="#FFFFFF").pack(padx=8, pady=10)
        frame.place(relx=1.0, rely=1.0, anchor="se", x=-30, y=-24)
        frame.lift()
        self._toast_frame = frame
        self._toast_job = self.after(3200, self._hide_toast)

    def _hide_toast(self) -> None:
        self._toast_job = None
        if self._toast_frame is not None:
            try:
                self._toast_frame.destroy()
            except Exception:
                pass
            self._toast_frame = None

    # ----------------------------------------------------------------- aksi
    def _quick_backup(self) -> None:
        try:
            dest = config.DATA_DIR / "backup" / f"sipeta_backup_{timestamp_nama()}.db"
            self.ctx.settings.backup(self.user, dest)
            self.toast(f"Cadangan tersimpan: {dest.name}")
        except Exception as exc:
            self.toast(f"Gagal mencadangkan data: {exc}", "error")

    def _open_activity(self) -> None:
        ActivityDialog(self, self.app)

    def _logout(self) -> None:
        if not ConfirmDialog.ask(
            self, title="Keluar dari akun?",
            message="Anda akan kembali ke halaman login. Pastikan semua perubahan sudah tersimpan.",
            confirm_text="Ya, keluar", cancel_text="Batal",
        ):
            return
        self.app.logout()

    def update_fullscreen_label(self, is_fullscreen: bool) -> None:
        self.btn_full.configure(text="Jendela" if is_fullscreen else "Layar Penuh")
