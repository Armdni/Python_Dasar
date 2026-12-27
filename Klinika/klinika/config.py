"""Konfigurasi global aplikasi Klinika: konstanta, palet data master, dan helper format."""
import os
from datetime import date, datetime
from pathlib import Path

APP_NAME = "Klinika"
APP_TAGLINE = "Better Care. Brighter Lives."
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = Path(os.environ.get("KLINIKA_DB", str(DATA_DIR / "klinika.db")))

ROLES = {
    "admin": "Administrator",
    "dokter": "Dokter",
    "perawat": "Perawat",
    "apoteker": "Apoteker",
    "kasir": "Kasir",
}
ROLE_KEYS = {label: key for key, label in ROLES.items()}

POLI_FEES = {
    "Poli Umum": 50000,
    "Poli Gigi": 75000,
    "Poli KIA": 60000,
    "Poli Anak": 60000,
}
POLI_PREFIX = {"Poli Umum": "U", "Poli Gigi": "G", "Poli KIA": "K", "Poli Anak": "A"}

ICD_LIST = [
    ("J00", "Nasofaringitis akut (common cold)"),
    ("J06.9", "Infeksi saluran napas atas akut"),
    ("J45", "Asma"),
    ("K30", "Dispepsia"),
    ("K08.8", "Nyeri gigi / gangguan gigi lainnya"),
    ("I10", "Hipertensi esensial"),
    ("E11", "Diabetes melitus tipe 2"),
    ("M54.5", "Nyeri punggung bawah"),
    ("R50.9", "Demam tidak diketahui penyebabnya"),
    ("A09", "Diare dan gastroenteritis"),
    ("L20.9", "Dermatitis atopik"),
    ("H10.9", "Konjungtivitis"),
]

PAYMENT_METHODS = ["Tunai", "QRIS", "Kartu Debit", "BPJS / Asuransi"]

MEDICINE_CATEGORIES = [
    "Analgesik", "Antibiotik", "Antihistamin", "Saluran Cerna", "Elektrolit",
    "Saluran Napas", "Vitamin", "Kardio-Metabolik", "Alkes",
]
MEDICINE_UNITS = ["Tablet", "Kapsul", "Botol", "Sachet", "Tube", "Strip", "Pcs"]
GENDERS = ["Laki-laki", "Perempuan"]
BLOOD_TYPES = ["-", "A", "B", "AB", "O"]
INSURANCE_TYPES = ["Umum", "BPJS Kesehatan", "Asuransi Swasta"]

DEFAULT_SETTINGS = {
    "clinic_name": "Klinika",
    "clinic_tagline": APP_TAGLINE,
    "clinic_address": "Jl. Sehat Sentosa No. 12, Bandung, Jawa Barat",
    "clinic_phone": "(022) 555-0199",
}

DAY_NAMES = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
DAY_SHORT = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
MONTH_NAMES = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
MONTH_SHORT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def rupiah(value) -> str:
    try:
        return "Rp " + f"{int(round(float(value))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "Rp 0"


def short_rupiah(value) -> str:
    value = float(value or 0)
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f} M".replace(".", ",")
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f} jt".replace(".", ",")
    if value >= 1_000:
        return f"{value / 1_000:.0f} rb"
    return f"{value:.0f}"


def parse_date(text):
    text = (text or "").strip()
    if not text:
        return None
    try:
        return datetime.strptime(text[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def tanggal_indonesia(day: date) -> str:
    return f"{DAY_NAMES[day.weekday()]}, {day.day} {MONTH_NAMES[day.month - 1]} {day.year}"


def tanggal_singkat(iso: str) -> str:
    day = parse_date(iso)
    if day is None:
        return iso or "-"
    return f"{day.day} {MONTH_SHORT[day.month - 1]} {day.year}"


def short_name(name: str, limit: int = 20) -> str:
    name = name or ""
    if len(name) <= limit:
        return name
    return name[: limit - 1].rstrip() + "…"


def parse_int(text) -> int:
    """Mengubah teks angka (mendukung pemisah ribuan '50.000') menjadi int."""
    cleaned = str(text if text is not None else "").strip().replace("Rp", "").replace(" ", "")
    if not cleaned:
        return 0
    if "." in cleaned and "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif cleaned.count(".") >= 1 and len(cleaned.split(".")[-1]) == 3:
        cleaned = cleaned.replace(".", "")
    cleaned = cleaned.replace(",", ".")
    return int(float(cleaned))
