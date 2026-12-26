"""Konfigurasi global Aplikasi Pemetaan UMKM Kota Pematangsiantar."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

# Direktori dasar proyek
BASE_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = BASE_DIR / "data"
ASSETS_DIR: Path = BASE_DIR / "assets"
UPLOADS_DIR: Path = DATA_DIR / "uploads"
EXPORTS_DIR: Path = DATA_DIR / "exports"
BACKUPS_DIR: Path = DATA_DIR / "backups"
DB_PATH: Path = DATA_DIR / "umkm_siantar.db"

for _folder in (DATA_DIR, ASSETS_DIR, UPLOADS_DIR, EXPORTS_DIR, BACKUPS_DIR):
    _folder.mkdir(parents=True, exist_ok=True)

# Identitas Aplikasi
APP_NAME: str = "SI-PETA UMKM Pematangsiantar"
APP_SUBTITLE: str = "Sistem Informasi Geografis & Pemetaan UMKM"
APP_CITY: str = "Kota Pematangsiantar"
APP_PROVINCE: str = "Sumatera Utara"
APP_VERSION: str = "2.0.0"

# Koordinat Default Kota Pematangsiantar (sekitar Jl. Merdeka / pusat kota)
DEFAULT_LAT: float = 2.9595
DEFAULT_LNG: float = 99.0687
DEFAULT_ZOOM: int = 13

# Batas koordinat wajar sekitar Kota Pematangsiantar & sekitarnya (untuk validasi)
LAT_MIN: float = 2.80
LAT_MAX: float = 3.12
LNG_MIN: float = 98.90
LNG_MAX: float = 99.25

# Pilihan Tile Server Peta
TILE_SERVERS: Dict[str, str] = {
    "OpenStreetMap": "https://a.tile.openstreetmap.org/{z}/{x}/{y}.png",
    "Google Peta": "https://mt0.google.com/vt/lyrs=m&hl=id&x={x}&y={y}&z={z}",
    "Google Satelit": "https://mt0.google.com/vt/lyrs=s&hl=id&x={x}&y={y}&z={z}",
    "CartoDB Positron": "https://a.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png",
}

# Skala Usaha & Status
SKALA_USAHA_LIST = ("Mikro", "Kecil", "Menengah")
STATUS_USAHA_LIST = ("Aktif", "Perlu Verifikasi", "Tidak Aktif")

# Palet Warna Modern (Light & Dark Mode)
PALETTE: Dict[str, Dict[str, str]] = {
    "light": {
        "bg": "#F1F5F9",
        "sidebar": "#0F172A",
        "sidebar_hover": "#1E293B",
        "sidebar_active": "#0D9488",
        "sidebar_text": "#CBD5E1",
        "sidebar_text_active": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "border": "#E2E8F0",
        "text": "#0F172A",
        "text_muted": "#64748B",
        "primary": "#0D9488",
        "primary_hover": "#0F766E",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "success": "#10B981",
        "warning": "#F59E0B",
        "danger": "#EF4444",
        "danger_hover": "#DC2626",
        "info": "#0EA5E9",
        "chart_bg": "#FFFFFF",
        "chart_fg": "#0F172A",
        "chart_grid": "#E2E8F0",
        "tree_bg": "#FFFFFF",
        "tree_alt": "#F8FAFC",
        "tree_fg": "#0F172A",
        "tree_sel_bg": "#CCFBF1",
        "tree_sel_fg": "#0F172A",
        "tree_head_bg": "#0F172A",
        "tree_head_fg": "#FFFFFF",
        "map_land": "#E2E8F0",
        "map_road": "#FFFFFF",
        "map_water": "#BAE6FD",
        "map_zone": "#CBD5E1",
    },
    "dark": {
        "bg": "#0B1120",
        "sidebar": "#020617",
        "sidebar_hover": "#1E293B",
        "sidebar_active": "#14B8A6",
        "sidebar_text": "#94A3B8",
        "sidebar_text_active": "#FFFFFF",
        "surface": "#111827",
        "surface_alt": "#1E293B",
        "border": "#1F2937",
        "text": "#F1F5F9",
        "text_muted": "#94A3B8",
        "primary": "#14B8A6",
        "primary_hover": "#0D9488",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "success": "#22C55E",
        "warning": "#FBBF24",
        "danger": "#F87171",
        "danger_hover": "#EF4444",
        "info": "#38BDF8",
        "chart_bg": "#111827",
        "chart_fg": "#F1F5F9",
        "chart_grid": "#1F2937",
        "tree_bg": "#111827",
        "tree_alt": "#172033",
        "tree_fg": "#E2E8F0",
        "tree_sel_bg": "#115E59",
        "tree_sel_fg": "#FFFFFF",
        "tree_head_bg": "#1E293B",
        "tree_head_fg": "#F8FAFC",
        "map_land": "#1E293B",
        "map_road": "#334155",
        "map_water": "#0C4A6E",
        "map_zone": "#0F172A",
    },
}

# Font Family (fallback aman lintas OS)
FONT_FAMILY: str = "Segoe UI"
