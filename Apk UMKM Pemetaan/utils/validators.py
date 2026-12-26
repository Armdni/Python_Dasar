"""Fungsi-fungsi validasi input pengguna."""

from __future__ import annotations

import re
from typing import Tuple

import config

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_PHONE_RE = re.compile(r"^[0-9+\-\s()]{8,20}$")


def is_valid_hex_color(value: str) -> bool:
    """Cek apakah string adalah kode warna hex 6 digit yang valid."""
    return bool(_HEX_COLOR_RE.match((value or "").strip()))


def is_valid_phone(value: str) -> bool:
    """Cek format nomor telepon Indonesia."""
    cleaned = (value or "").strip()
    if not cleaned:
        return True
    digits = re.sub(r"\D", "", cleaned)
    return bool(_PHONE_RE.match(cleaned)) and 8 <= len(digits) <= 15


def is_valid_coordinate(lat: float, lng: float, strict_siantar: bool = False) -> bool:
    """Cek apakah koordinat berada pada rentang valid."""
    try:
        lat_f = float(lat)
        lng_f = float(lng)
    except (TypeError, ValueError):
        return False
    if strict_siantar:
        return (
            config.LAT_MIN <= lat_f <= config.LAT_MAX
            and config.LNG_MIN <= lng_f <= config.LNG_MAX
        )
    return -90.0 <= lat_f <= 90.0 and -180.0 <= lng_f <= 180.0


def parse_float(text: str, default: float = 0.0) -> Tuple[bool, float]:
    """Konversi string angka (mendukung titik/koma ribuan Indonesia) menjadi float."""
    cleaned = (text or "").strip().replace("Rp", "").replace("rp", "").strip()
    if not cleaned:
        return True, default
    # Tangani format rupiah seperti 15.000.000 atau desimal 2.9595
    if cleaned.count(".") > 1 and "," not in cleaned:
        cleaned = cleaned.replace(".", "")
    elif "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    try:
        return True, float(cleaned)
    except ValueError:
        return False, default


def parse_int(text: str, default: int = 0) -> Tuple[bool, int]:
    """Konversi string angka bulat menjadi int."""
    cleaned = (text or "").strip().replace(".", "").replace(",", "")
    if not cleaned:
        return True, default
    try:
        return True, int(cleaned)
    except ValueError:
        return False, default


def format_rupiah(value: float, compact: bool = False) -> str:
    """Format nominal ke tampilan Rupiah yang mudah dibaca."""
    amount = float(value or 0.0)
    if compact:
        if amount >= 1_000_000_000:
            return f"Rp {amount / 1_000_000_000:.2f} M"
        if amount >= 1_000_000:
            return f"Rp {amount / 1_000_000:.1f} Jt"
        if amount >= 1_000:
            return f"Rp {amount / 1_000:.0f} Rb"
    return f"Rp {amount:,.0f}".replace(",", ".")
