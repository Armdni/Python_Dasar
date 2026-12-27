"""Palet warna, tipografi, dan gaya badge untuk tema terang Klinika."""
import customtkinter as ctk

from ..config import ROLES

FONT_FAMILY = "Segoe UI"

# --- warna utama (terinspirasi desain biru-putih yang cerah & modern) ---
PRIMARY = "#1F5FD6"
PRIMARY_HOVER = "#1749AD"
PRIMARY_LIGHT = "#8FB8FF"
SOFT = "#E8F1FF"
SOFT_2 = "#F5F9FF"
NAVY = "#0B2B5B"
BG = "#F3F7FD"
CARD = "#FFFFFF"
BORDER = "#DCE7F7"
GRID_LINE = "#E8EFFA"
TEXT = "#102A4C"
MUTED = "#64789A"

# --- warna semantik ---
SUCCESS = "#0E9F6E"
SUCCESS_BG = "#E3F7EF"
SUCCESS_HOVER = "#CBF0E0"
WARNING = "#B45309"
WARNING_BG = "#FEF3DC"
WARNING_HOVER = "#FCE8BF"
DANGER = "#DC3545"
DANGER_BG = "#FDE8EA"
DANGER_HOVER = "#FAD3D7"
PURPLE = "#6C4CE0"
PURPLE_BG = "#EEE9FD"
TEAL = "#0E8F9B"
TEAL_BG = "#DFF5F7"
ORANGE = "#C2410C"
ORANGE_BG = "#FFEDD5"

STATUS_STYLE = {
    "Menunggu": (WARNING, WARNING_BG),
    "Diperiksa": (PRIMARY, SOFT),
    "Farmasi": (PURPLE, PURPLE_BG),
    "Selesai": (SUCCESS, SUCCESS_BG),
    "Batal": (DANGER, DANGER_BG),
}

ROLE_STYLE = {
    "admin": (PRIMARY, SOFT),
    "dokter": (TEAL, TEAL_BG),
    "perawat": (PURPLE, PURPLE_BG),
    "apoteker": (ORANGE, ORANGE_BG),
    "kasir": (SUCCESS, SUCCESS_BG),
}

METHOD_STYLE = {
    "Tunai": (SUCCESS, SUCCESS_BG),
    "QRIS": (PRIMARY, SOFT),
    "Kartu Debit": (PURPLE, PURPLE_BG),
    "BPJS / Asuransi": (TEAL, TEAL_BG),
}

_FONTS: dict = {}


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    """Cache CTkFont agar objek font tidak dibuat berulang kali."""
    key = (size, weight)
    if key not in _FONTS:
        _FONTS[key] = ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)
    return _FONTS[key]


def status_badge(status: str):
    fg, bg = STATUS_STYLE.get(status, (MUTED, "#EEF2F8"))
    return ("badge", status, fg, bg)


def role_badge(role: str):
    fg, bg = ROLE_STYLE.get(role, (MUTED, "#EEF2F8"))
    return ("badge", ROLES.get(role, role), fg, bg)


def method_badge(method: str):
    fg, bg = METHOD_STYLE.get(method, (MUTED, "#EEF2F8"))
    return ("badge", method, fg, bg)


def reset_font_cache():
    _FONTS.clear()
