"""Palet warna, tipografi, dan konstanta tampilan SIPETA."""

from __future__ import annotations

import tkinter.font as tkfont
from typing import Any

import customtkinter as ctk

# ---------------------------------------------------------------------------
# Palet warna (terinspirasi desain cerah & modern)
# ---------------------------------------------------------------------------
C = {
    "primary": "#20A2A0",
    "primary_dark": "#17827F",
    "primary_darker": "#116967",
    "primary_hover": "#1B918F",
    "primary_soft": "#E2F5F3",
    "primary_soft2": "#C7EAE8",
    "primary_tint": "#F0FAF9",
    "cyan_bg": "#DCF7FF",
    "page_bg": "#F2FAFC",
    "card": "#FFFFFF",
    "card_alt": "#F7FCFD",
    "border": "#E3F0F4",
    "border_strong": "#CFE5EA",
    "navy": "#182047",
    "text": "#2B3555",
    "muted": "#7A89A6",
    "muted_light": "#A9B6CC",
    "yellow": "#FCE176",
    "yellow_dark": "#F2C94C",
    "yellow_soft": "#FFF6D8",
    "yellow_text": "#8A6A10",
    "pink": "#FAB7C8",
    "pink_soft": "#FDE9EF",
    "pink_text": "#C25679",
    "blue": "#4C9FF0",
    "blue_soft": "#E3F1FD",
    "blue_text": "#2F7BC4",
    "green": "#35B37E",
    "green_soft": "#E2F6EC",
    "green_text": "#1F8A5C",
    "red": "#E8616D",
    "red_soft": "#FDECEE",
    "red_text": "#C74652",
    "orange": "#F2994A",
    "orange_soft": "#FFF0DF",
    "purple": "#8B7CF6",
    "purple_soft": "#EEEBFF",
    "map_land": "#EAF5F0",
    "map_water": "#B9E3F5",
    "map_park": "#D9EFE0",
    "map_road": "#FFFFFF",
    "map_road_edge": "#DEEBE6",
    "map_main_road": "#FBE7A1",
    "scrollbar": "#BFE7E4",
    "scrollbar_hover": "#93D6D2",
}

# Warna tetap per kategori (dipakai di chart, peta, dan badge)
CATEGORY_COLORS = {
    "Kuliner": "#F2994A",
    "Fashion": "#E56B9F",
    "Kerajinan": "#8B7CF6",
    "Jasa": "#4C9FF0",
    "Perdagangan": "#20A2A0",
    "Pertanian": "#4FB477",
    "Kesehatan": "#E8616D",
}

FALLBACK_PALETTE = [
    "#F2994A", "#E56B9F", "#8B7CF6", "#4C9FF0",
    "#20A2A0", "#4FB477", "#E8616D", "#F2C94C",
]

SKALA_COLORS = {
    "Mikro": ("#E2F5F3", "#17827F"),
    "Kecil": ("#FFF6D8", "#8A6A10"),
    "Menengah": ("#EEEBFF", "#5A49D6"),
}

ROLE_LABELS = {
    "admin": "Administrator",
    "operator": "Operator Data",
    "pimpinan": "Pimpinan",
}

# ---------------------------------------------------------------------------
# Tipografi
# ---------------------------------------------------------------------------
_FONT_FAMILY: str | None = None


def font_family() -> str:
    """Pilih font modern yang tersedia di sistem operasi."""
    global _FONT_FAMILY
    if _FONT_FAMILY is None:
        try:
            families = set(tkfont.families())
        except Exception:  # pragma: no cover - sebelum root dibuat
            families = set()
        for candidate in ("Segoe UI", "Inter", "Plus Jakarta Sans",
                          "Helvetica Neue", "DejaVu Sans", "Arial"):
            if candidate in families:
                _FONT_FAMILY = candidate
                break
        else:
            _FONT_FAMILY = "TkDefaultFont"
    return _FONT_FAMILY


def font(size: int = 13, weight: str = "normal", slant: str = "roman") -> Any:
    """Buat CTkFont dengan keluarga font aplikasi."""
    return ctk.CTkFont(family=font_family(), size=size, weight=weight, slant=slant)


def category_color(nama: str) -> str:
    """Warna kategori berdasarkan nama, dengan fallback palet."""
    if nama in CATEGORY_COLORS:
        return CATEGORY_COLORS[nama]
    idx = sum(ord(ch) for ch in nama) % len(FALLBACK_PALETTE)
    return FALLBACK_PALETTE[idx]
