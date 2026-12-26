"""Fungsi utilitas pemformatan mata uang, tanggal Indonesia, dan validasi input."""
from __future__ import annotations

from datetime import datetime, date
from typing import Optional

BULAN_ID = [
    "",
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
]

BULAN_ID_FULL = [
    "",
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


def format_rupiah(value: float | int, with_prefix: bool = True) -> str:
    """Memformat angka ke format Rupiah Indonesia (contoh: Rp 45.000)."""
    try:
        num = round(float(value))
    except (TypeError, ValueError):
        num = 0
    neg = num < 0
    formatted = f"{abs(num):,}".replace(",", ".")
    prefix = "Rp " if with_prefix else ""
    return f"-{prefix}{formatted}" if neg else f"{prefix}{formatted}"


def parse_float(text: str | float | int, field_name: str = "Angka", allow_zero: bool = True) -> float:
    """Mengubah string input (mendukung pemisah titik/koma) menjadi float tervalidasi."""
    if isinstance(text, (int, float)):
        val = float(text)
    else:
        cleaned = str(text).strip().replace("Rp", "").replace("rp", "").replace(" ", "")
        # Tangani format lokal '45.000' vs '45000.5'
        if "," in cleaned and "." in cleaned:
            cleaned = cleaned.replace(".", "").replace(",", ".")
        elif cleaned.count(".") > 1:
            cleaned = cleaned.replace(".", "")
        elif "," in cleaned:
            cleaned = cleaned.replace(",", ".")
        if not cleaned:
            raise ValueError(f"{field_name} tidak boleh kosong.")
        try:
            val = float(cleaned)
        except ValueError as exc:
            raise ValueError(f"{field_name} harus berupa angka yang valid.") from exc

    if val < 0:
        raise ValueError(f"{field_name} tidak boleh bernilai negatif.")
    if not allow_zero and val == 0:
        raise ValueError(f"{field_name} harus lebih dari 0.")
    return val


def parse_int(text: str | int, field_name: str = "Jumlah", allow_zero: bool = True) -> int:
    """Mengubah string input menjadi bilangan bulat tervalidasi."""
    val = parse_float(text, field_name=field_name, allow_zero=allow_zero)
    return int(round(val))


def validate_non_empty(text: str, field_name: str) -> str:
    """Memastikan string input tidak kosong."""
    cleaned = str(text or "").strip()
    if not cleaned:
        raise ValueError(f"{field_name} wajib diisi.")
    return cleaned


def _to_date(value: str | date | datetime) -> Optional[date]:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raw = str(value or "").strip()
    if not raw:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw[:19], fmt).date()
        except ValueError:
            continue
    return None


def format_tanggal_id(value: str | date | datetime) -> str:
    """Contoh: 26 Desember 2026."""
    d = _to_date(value)
    if not d:
        return str(value or "-")
    return f"{d.day} {BULAN_ID_FULL[d.month]} {d.year}"


def short_date_id(value: str | date | datetime) -> str:
    """Contoh: 26 Des 2026."""
    d = _to_date(value)
    if not d:
        return str(value or "-")
    return f"{d.day} {BULAN_ID[d.month]} {d.year}"


def days_until(value: str | date | datetime) -> Optional[int]:
    """Menghitung selisih hari dari hari ini ke tanggal target."""
    d = _to_date(value)
    if not d:
        return None
    return (d - date.today()).days
