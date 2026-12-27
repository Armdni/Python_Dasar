"""Konfigurasi global aplikasi SIPETA."""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "sipeta.db"
LOGO_PATH = ASSETS_DIR / "logo.png"

APP_NAME = "SIPETA"
APP_FULL_NAME = "SIPETA — Sistem Pemetaan dan Pendataan UMKM"
APP_CITY = "Kota Pematangsiantar"
APP_VERSION = "1.0.0"

# Batas wilayah peta (lat_min, lat_max, lon_min, lon_max) — Kota Pematangsiantar
MAP_BOUNDS = (2.922, 2.996, 99.030, 99.108)
CENTER_LAT = 2.961
CENTER_LON = 99.068

# Batas validasi koordinat input (sedikit lebih longgar dari peta)
VALID_LAT = (2.90, 3.02)
VALID_LON = (99.00, 99.13)

SKALA_USAHA = ("Mikro", "Kecil", "Menengah")
STATUS_USAHA = ("Aktif", "Nonaktif")
ROLE_PILIHAN = ("admin", "operator", "pimpinan")

TOTAL_KECAMATAN = 8
TOTAL_KELURAHAN = 53
