"""Tema tampilan: font dan format angka ala Indonesia."""

import customtkinter as ctk

from app.config import FONT_KELUARGA, WARNA


def font(size: int = 13, weight: str = "normal"):
    """Membuat objek CTkFont yang konsisten di seluruh aplikasi."""
    return ctk.CTkFont(family=FONT_KELUARGA, size=size, weight=weight)


def fmt(nilai: float, desimal: int = 3) -> str:
    """Format angka desimal dengan koma (contoh: 0,042)."""
    return f"{nilai:.{desimal}f}".replace(".", ",")


def rupiah(nilai) -> str:
    """Format rupiah tanpa desimal (contoh: Rp 1.250.000)."""
    try:
        return "Rp " + f"{int(nilai):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "-"


def warna_tipe(tipe: str):
    """Kembalikan pasangan (teks, latar) untuk lencana tipe Benefit/Cost."""
    if tipe == "Benefit":
        return WARNA["hijau_teks"], WARNA["hijau_muda"]
    return WARNA["oranye_teks"], WARNA["oranye_muda"]


def warna_peringkat(peringkat: int):
    """Pasangan (latar, teks) untuk lencana peringkat 1, 2, 3, dan seterusnya."""
    if peringkat == 1:
        return "#FDF1D9", "#B07816"
    if peringkat == 2:
        return "#EAF0F6", "#6B7C8F"
    if peringkat == 3:
        return "#FBEDE3", "#B26B3A"
    return WARNA["latar_bar"], WARNA["teks_lembut"]
