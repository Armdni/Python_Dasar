"""Utilitas umum: format angka, tanggal, ekspor CSV/Excel, dan helper OS."""

from __future__ import annotations

import csv
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from . import config

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN_SINGKAT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
                 "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                 "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def ensure_dirs() -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Format angka & teks
# ---------------------------------------------------------------------------
def format_angka(value: Any) -> str:
    try:
        return f"{int(round(float(value or 0))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "0"


def format_rupiah(value: Any) -> str:
    return "Rp " + format_angka(value)


def format_rupiah_ringkas(value: Any) -> str:
    try:
        v = float(value or 0)
    except (TypeError, ValueError):
        v = 0.0
    if v >= 1_000_000_000:
        return f"Rp {v / 1_000_000_000:.1f}".replace(".", ",").replace(",0", "") + " M"
    if v >= 1_000_000:
        return f"Rp {v / 1_000_000:.1f}".replace(".", ",").replace(",0", "") + " jt"
    if v >= 1_000:
        return f"Rp {v / 1_000:.0f} rb"
    return f"Rp {v:.0f}"


def format_persen(nilai: float, tanda: bool = True) -> str:
    teks = f"{abs(nilai):.1f}".replace(".", ",") + "%"
    if not tanda:
        return teks
    if nilai > 0:
        return "▲ " + teks
    if nilai < 0:
        return "▼ " + teks
    return teks


def truncate(text: str, max_len: int = 36) -> str:
    text = str(text or "")
    if len(text) <= max_len:
        return text
    return text[: max(1, max_len - 1)].rstrip() + "…"


def parse_tanggal(teks: str | None) -> datetime | None:
    if not teks:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(teks)[:19], fmt)
        except ValueError:
            continue
    return None


def tanggal_panjang(dt: datetime | None = None) -> str:
    dt = dt or datetime.now()
    return f"{HARI[dt.weekday()]}, {dt.day} {BULAN_PANJANG[dt.month - 1]} {dt.year}"


def tanggal_ringkas(teks: str | None) -> str:
    dt = parse_tanggal(teks)
    if dt is None:
        return "-"
    return f"{dt.day} {BULAN_SINGKAT[dt.month - 1]} {dt.year}"


def time_ago(teks: str | None) -> str:
    dt = parse_tanggal(teks)
    if dt is None:
        return "-"
    selisih = (datetime.now() - dt).total_seconds()
    if selisih < 60:
        return "Baru saja"
    if selisih < 3600:
        return f"{int(selisih // 60)} menit lalu"
    if selisih < 86400:
        return f"{int(selisih // 3600)} jam lalu"
    if selisih < 172800:
        return "Kemarin"
    if selisih < 7 * 86400:
        return f"{int(selisih // 86400)} hari lalu"
    return f"{dt.day} {BULAN_SINGKAT[dt.month - 1]} {dt.year}"


def greeting(dt: datetime | None = None) -> str:
    dt = dt or datetime.now()
    jam = dt.hour
    if jam < 11:
        return "Selamat pagi"
    if jam < 15:
        return "Selamat siang"
    if jam < 18:
        return "Selamat sore"
    return "Selamat malam"


def to_int(value: Any, default: int = 0) -> int:
    try:
        text = str(value).strip().replace(".", "").replace(",", "")
        return int(text) if text else default
    except (TypeError, ValueError):
        return default


def to_float(value: Any) -> float | None:
    try:
        text = str(value).strip().replace(",", ".")
        return float(text) if text not in ("", "-") else None
    except (TypeError, ValueError):
        return None


def parse_koordinat(value: Any) -> float | None:
    return to_float(value)


def timestamp_nama() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def open_path(path: str | Path) -> bool:
    """Buka file/folder dengan aplikasi default OS (jika memungkinkan)."""
    try:
        target = str(path)
        if sys.platform.startswith("win"):
            os.startfile(target)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", target])
        else:
            subprocess.Popen(["xdg-open", target])
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Ekspor data
# ---------------------------------------------------------------------------
UMKM_HEADERS = [
    "No", "Nama Usaha", "Pemilik", "NIK", "No HP", "Kategori", "Kecamatan",
    "Kelurahan", "Alamat", "Latitude", "Longitude", "Skala", "Status",
    "Tahun Berdiri", "Jumlah Karyawan", "Omzet per Bulan", "Produk Unggulan",
    "Tanggal Data",
]


def umkm_row(u: Any) -> list[Any]:
    return [
        u.nama_usaha, u.pemilik, u.nik, u.no_hp, u.kategori_nama, u.kecamatan_nama,
        u.kelurahan_nama, u.alamat, u.latitude, u.longitude, u.skala, u.status,
        u.tahun_berdiri, u.jumlah_karyawan, u.omzet_bulanan, u.produk_unggulan,
        u.created_at,
    ]


def export_umkm_csv(umkm_list: Iterable[Any], path: str | Path) -> Path:
    dest = Path(path)
    with dest.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow(UMKM_HEADERS)
        for index, umkm in enumerate(umkm_list, start=1):
            writer.writerow([index] + umkm_row(umkm))
    return dest


def _openpyxl_lib() -> Any:
    try:
        import openpyxl  # type: ignore
        return openpyxl
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Library openpyxl belum terpasang. Jalankan: pip install openpyxl"
        ) from exc


def export_laporan_excel(path: str | Path, rekap: dict[str, Any],
                         profile: dict[str, str] | None = None) -> Path:
    """Ekspor laporan lengkap (ringkasan + data UMKM) ke berkas Excel."""
    openpyxl = _openpyxl_lib()
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    profile = profile or {}
    dest = Path(path)
    wb = openpyxl.Workbook()

    teal = "20A2A0"
    navy = "182047"
    soft = "E2F5F3"
    pale = "F4FBFC"

    title_font = Font(name="Calibri", size=16, bold=True, color=navy)
    sub_font = Font(name="Calibri", size=10, color="7A89A6")
    head_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    head_fill = PatternFill("solid", fgColor=teal)
    section_font = Font(name="Calibri", size=12, bold=True, color=navy)
    bold = Font(name="Calibri", size=10, bold=True, color=navy)
    normal = Font(name="Calibri", size=10, color="2B3555")
    thin = Side(style="thin", color="D7E9EC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(horizontal="center", vertical="center")
    left = Alignment(horizontal="left", vertical="center")

    def style_header(ws: Any, row: int, start_col: int, headers: list[str]) -> None:
        for col, text in enumerate(headers, start=start_col):
            cell = ws.cell(row=row, column=col, value=text)
            cell.font = head_font
            cell.fill = head_fill
            cell.alignment = center
            cell.border = border

    def autosize(ws: Any, min_w: int = 10, max_w: int = 42) -> None:
        for column_cells in ws.columns:
            letter = column_cells[0].column_letter
            width = min_w
            for cell in column_cells:
                if cell.value is not None:
                    width = max(width, len(str(cell.value)) + 3)
            ws.column_dimensions[letter].width = min(max_w, width)

    # ------------------------------------------------------------- Ringkasan
    ws = wb.active
    ws.title = "Ringkasan"
    ws.sheet_view.showGridLines = False
    ws["A1"] = "LAPORAN REKAPITULASI UMKM"
    ws["A1"].font = title_font
    ws["A2"] = f"{profile.get('nama_instansi', config.APP_CITY)} — {config.APP_FULL_NAME}"
    ws["A2"].font = sub_font
    ws["A3"] = f"Dicetak: {tanggal_panjang()} · {datetime.now().strftime('%H:%M')}"
    ws["A3"].font = sub_font

    summary = [
        ("Total UMKM", rekap["total"]),
        ("UMKM Aktif", rekap["aktif"]),
        ("Total Omzet / Bulan (Rp)", rekap["omzet"]),
        ("Total Karyawan", rekap["karyawan"]),
    ]
    row = 5
    for label, value in summary:
        ws.cell(row=row, column=1, value=label).font = bold
        cell = ws.cell(row=row, column=2, value=value)
        cell.font = normal
        cell.alignment = left
        if isinstance(value, float):
            cell.number_format = '#,##0'
        ws.cell(row=row, column=1).fill = PatternFill("solid", fgColor=pale)
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Rekap per Kecamatan").font = section_font
    row += 1
    style_header(ws, row, 1, ["Kecamatan", "Total", "Aktif", "Mikro", "Kecil",
                              "Menengah", "Omzet (Rp)", "Karyawan"])
    for item in rekap["rekap_kecamatan"]:
        row += 1
        values = [item["nama"], item["total"], item["aktif"], item["mikro"],
                  item["kecil"], item["menengah"], item["omzet"], item["karyawan"]]
        for col, val in enumerate(values, start=1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.font = normal
            cell.border = border
            cell.alignment = left if col == 1 else center
            if col == 7:
                cell.number_format = '#,##0'

    row += 2
    ws.cell(row=row, column=1, value="Rekap per Kategori").font = section_font
    row += 1
    style_header(ws, row, 1, ["Kategori", "Total", "Aktif", "Omzet (Rp)"])
    for item in rekap["rekap_kategori"]:
        row += 1
        for col, val in enumerate([item["nama"], item["total"], item["aktif"], item["omzet"]], start=1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.font = normal
            cell.border = border
            cell.alignment = left if col == 1 else center
            if col == 4:
                cell.number_format = '#,##0'

    row += 2
    ws.cell(row=row, column=1, value="Rekap per Skala Usaha").font = section_font
    row += 1
    style_header(ws, row, 1, ["Skala", "Jumlah"])
    for nama, jumlah in rekap["rekap_skala"]:
        row += 1
        ws.cell(row=row, column=1, value=nama).font = normal
        cell = ws.cell(row=row, column=2, value=jumlah)
        cell.font = normal
        cell.alignment = center
        ws.cell(row=row, column=1).border = border
        cell.border = border
    autosize(ws)

    # ------------------------------------------------------------- Data UMKM
    ws2 = wb.create_sheet("Data UMKM")
    ws2.sheet_view.showGridLines = False
    ws2["A1"] = "DATA UMKM KOTA PEMATANGSIANTAR"
    ws2["A1"].font = title_font
    ws2["A2"] = f"Total {len(rekap['detail'])} usaha · Dicetak {tanggal_panjang()}"
    ws2["A2"].font = sub_font
    style_header(ws2, 4, 1, UMKM_HEADERS)
    for index, umkm in enumerate(rekap["detail"], start=1):
        excel_row = 4 + index
        values = [index] + umkm_row(umkm)
        for col, val in enumerate(values, start=1):
            cell = ws2.cell(row=excel_row, column=col, value=val)
            cell.font = normal
            cell.border = border
            if col in (10, 11):
                cell.number_format = '0.000000'
            elif col == 16:
                cell.number_format = '#,##0'
            cell.alignment = center if col in (1, 13, 14, 15) else left
    ws2.freeze_panes = "A5"
    ws2.auto_filter.ref = f"A4:{openpyxl.utils.get_column_letter(len(UMKM_HEADERS))}{4 + len(rekap['detail'])}"
    autosize(ws2, min_w=8)
    for col in range(1, len(UMKM_HEADERS) + 1):
        ws2.cell(row=4, column=col).fill = head_fill

    wb.save(dest)
    return dest
