"""Konfigurasi palet warna, tipografi, dan jalur direktori LuluCraft.

Palet terinspirasi dari estetika artisanal hangat (linen cream, terracotta,
deep olive, dan espresso brown) agar aplikasi terasa natural dan elegan.
"""
from __future__ import annotations

import os
import sys
import tkinter as tk
from tkinter import font as tkfont
from typing import Tuple


class Paths:
    """Kumpulan jalur file aplikasi yang aman di Windows, macOS, dan Linux."""

    ROOT_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ASSETS_DIR: str = os.path.join(ROOT_DIR, "assets")
    PRODUCTS_IMG_DIR: str = os.path.join(ASSETS_DIR, "products")
    DATA_DIR: str = os.path.join(ROOT_DIR, "data")
    EXPORTS_DIR: str = os.path.join(ROOT_DIR, "exports")
    DB_PATH: str = os.path.join(DATA_DIR, "lulucraft.db")

    LOGO_CIRCLE: str = os.path.join(ASSETS_DIR, "logo_lulucraft.png")
    LOGO_PDF: str = os.path.join(ASSETS_DIR, "logo_pdf.jpg")
    APP_ICON: str = os.path.join(ASSETS_DIR, "app_icon.png")
    LOGIN_HERO: str = os.path.join(ASSETS_DIR, "login_hero.jpg")
    DASHBOARD_BANNER: str = os.path.join(ASSETS_DIR, "dashboard_banner.jpg")

    @classmethod
    def ensure_dirs(cls) -> None:
        """Memastikan folder data dan exports tersedia."""
        os.makedirs(cls.DATA_DIR, exist_ok=True)
        os.makedirs(cls.EXPORTS_DIR, exist_ok=True)

    @classmethod
    def product_image(cls, filename: str) -> str:
        """Mengembalikan path lengkap gambar produk."""
        if not filename:
            return cls.LOGO_CIRCLE
        if os.path.isabs(filename) and os.path.exists(filename):
            return filename
        candidate = os.path.join(cls.PRODUCTS_IMG_DIR, filename)
        return candidate if os.path.exists(candidate) else cls.LOGO_CIRCLE


class Theme:
    """Palet warna hangat dan konstanta tata letak LuluCraft."""

    # Warna utama latar & permukaan
    BG_CREAM = "#F7F3EC"          # Linen cream utama
    BG_WARM_ALT = "#F1EAE0"       # Latar band alternatif
    BG_CARD = "#FFFFFF"           # Kartu putih hangat
    BG_CARD_SOFT = "#FAF7F2"      # Permukaan kartu lembut
    BG_SIDEBAR = "#EFE8DC"        # Header/panel lembut
    BORDER = "#E0D6C7"            # Garis pemisah hangat
    BORDER_DARK = "#CBBCA8"       # Border aksen lembut

    # Warna merek (Terracotta & Deep Olive)
    ANNOUNCEMENT_BAR = "#4A2A1A"  # Bar pengumuman atas (dark terracotta/espresso)
    TERRACOTTA = "#9C5230"        # Aksen utama CTA & badge bestseller
    TERRACOTTA_HOVER = "#7E4125"
    TERRACOTTA_SOFT = "#F3E4DB"

    OLIVE = "#5B6145"             # Aksen sekunder / banner / status sukses
    OLIVE_HOVER = "#474C36"
    OLIVE_SOFT = "#E7EADF"

    # Warna teks
    TEXT_PRIMARY = "#2D241E"      # Espresso brown
    TEXT_SECONDARY = "#6E5E52"    # Taupe hangat
    TEXT_MUTED = "#96877A"        # Muted caption
    TEXT_LIGHT = "#FAF7F2"        # Teks di atas tombol gelap

    # Warna status semantik
    SUCCESS = "#557249"
    SUCCESS_BG = "#E6EDE2"
    WARNING = "#B97D2E"
    WARNING_BG = "#F8ECD8"
    DANGER = "#A33E33"
    DANGER_BG = "#F6E2DF"
    INFO = "#556E78"
    INFO_BG = "#E4ECEF"
    GOLD = "#C48F45"

    # Warna chart matplotlib
    CHART_PALETTE = [
        "#9C5230",
        "#5B6145",
        "#C48F45",
        "#8B6E5A",
        "#6D7F6B",
        "#B87654",
    ]

    # Spacing & radius
    RADIUS_SM = 8
    RADIUS_MD = 12
    RADIUS_LG = 16


# Cache nama font terbaik yang tersedia di OS pengguna
_FONT_CACHE: dict[str, str] = {}


def _detect_family(candidates: list[str], fallback: str) -> str:
    """Memilih keluarga font pertama yang terinstal pada sistem."""
    try:
        root = tk._default_root  # type: ignore[attr-defined]
        if root is None:
            return fallback
        available = {name.lower(): name for name in tkfont.families(root)}
        for cand in candidates:
            if cand.lower() in available:
                return available[cand.lower()]
    except Exception:
        pass
    return fallback


def get_serif_family() -> str:
    """Font serif elegan untuk judul editorial dan merek."""
    if "serif" not in _FONT_CACHE:
        cands = (
            ["Georgia", "Playfair Display", "Liberation Serif", "DejaVu Serif", "Times New Roman"]
            if sys.platform != "darwin"
            else ["Georgia", "Times New Roman", "Palatino", "Liberation Serif"]
        )
        _FONT_CACHE["serif"] = _detect_family(cands, "Liberation Serif")
    return _FONT_CACHE["serif"]


def get_sans_family() -> str:
    """Font sans-serif bersih untuk isi, tabel, angka, dan tombol."""
    if "sans" not in _FONT_CACHE:
        cands = (
            ["Segoe UI", "Inter", "Liberation Sans", "DejaVu Sans", "Arial"]
            if sys.platform == "win32"
            else ["Inter", "SF Pro Text", "Helvetica Neue", "Liberation Sans", "DejaVu Sans"]
        )
        _FONT_CACHE["sans"] = _detect_family(cands, "Liberation Sans")
    return _FONT_CACHE["sans"]


def font_serif(size: int, weight: str = "normal", slant: str = "roman") -> Tuple[str, int, str]:
    """Tuple font serif untuk widget CustomTkinter/Tkinter."""
    style = weight if slant == "roman" else f"{weight} {slant}".strip()
    if style == "normal roman" or not style:
        style = "normal"
    return (get_serif_family(), size, style)


def font_sans(size: int, weight: str = "normal", slant: str = "roman") -> Tuple[str, int, str]:
    """Tuple font sans-serif untuk widget CustomTkinter/Tkinter."""
    style = weight if slant == "roman" else f"{weight} {slant}".strip()
    if style == "normal roman" or not style:
        style = "normal"
    return (get_sans_family(), size, style)
