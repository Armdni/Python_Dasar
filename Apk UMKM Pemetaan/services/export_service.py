"""Layanan ekspor laporan (Polymorphism melalui kelas abstrak BaseExporter).

Mendukung:
- CSV (.csv)
- Excel (.xlsx) dengan styling modern & sheet ringkasan
- PDF (.pdf) resmi lengkap dengan statistik
- Peta Interaktif HTML (Leaflet.js — tidak membutuhkan instalasi folium)
"""

from __future__ import annotations

import csv
import html
import json
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import List

import config
from models.umkm import UMKM
from services.stats_service import StatsService
from utils.validators import format_rupiah


class BaseExporter(ABC):
    """Kelas induk abstrak semua exporter laporan."""

    @property
    @abstractmethod
    def format_name(self) -> str:
        """Nama format ekspor."""

    @abstractmethod
    def export(self, items: List[UMKM], output_path: str | Path, title: str = "") -> Path:
        """Ekspor daftar UMKM ke file tujuan."""


class CSVExporter(BaseExporter):
    """Ekspor data UMKM ke format CSV UTF-8 BOM (ramah Microsoft Excel)."""

    @property
    def format_name(self) -> str:
        return "CSV"

    def export(self, items: List[UMKM], output_path: str | Path, title: str = "") -> Path:
        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        headers = [
            "Kode", "Nama Usaha", "Nama Pemilik", "Kategori", "Kecamatan",
            "Kelurahan", "Skala Usaha", "Status", "Alamat", "No HP",
            "Jam Operasional", "Latitude", "Longitude", "Omzet Bulanan",
            "Jumlah Karyawan", "Tahun Berdiri", "NIB", "Tanggal Input", "Deskripsi",
        ]
        with dest.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for u in items:
                writer.writerow([
                    u.kode, u.nama_usaha, u.nama_pemilik, u.kategori_nama,
                    u.kecamatan_nama, u.kelurahan, u.skala_usaha, u.status,
                    u.alamat, u.no_hp, u.jam_operasional, f"{u.latitude:.6f}",
                    f"{u.longitude:.6f}", f"{u.omzet_bulanan:.0f}",
                    u.jumlah_karyawan, u.tahun_berdiri, u.nib,
                    u.tanggal_input, u.deskripsi,
                ])
        return dest


class ExcelExporter(BaseExporter):
    """Ekspor data UMKM ke workbook Excel (.xlsx) dengan 2 sheet terformat."""

    @property
    def format_name(self) -> str:
        return "Excel (.xlsx)"

    def export(self, items: List[UMKM], output_path: str | Path, title: str = "") -> Path:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter

        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)

        wb = Workbook()
        ws = wb.active
        ws.title = "Data UMKM"

        title_text = title or f"DATA PEMETAAN UMKM {config.APP_CITY.upper()}"
        ws.merge_cells("A1:P1")
        ws["A1"] = title_text
        ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
        ws["A1"].fill = PatternFill("solid", fgColor="0F172A")
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30

        ws.merge_cells("A2:P2")
        ws["A2"] = f"Diekspor pada: {datetime.now().strftime('%d-%m-%Y %H:%M')} | Total Data: {len(items)} UMKM"
        ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="334155")
        ws["A2"].fill = PatternFill("solid", fgColor="E2E8F0")
        ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[2].height = 20

        headers = [
            "No", "Kode", "Nama Usaha", "Pemilik", "Kategori", "Kecamatan",
            "Kelurahan", "Skala", "Status", "Alamat", "No HP", "Latitude",
            "Longitude", "Omzet/Bulan (Rp)", "Karyawan", "Tahun Berdiri",
        ]
        thin = Side(border_style="thin", color="CBD5E1")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        head_fill = PatternFill("solid", fgColor="0D9488")
        alt_fill = PatternFill("solid", fgColor="F8FAFC")

        for col_idx, h in enumerate(headers, start=1):
            cell = ws.cell(row=4, column=col_idx, value=h)
            cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
            cell.fill = head_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
        ws.row_dimensions[4].height = 24

        for idx, u in enumerate(items, start=1):
            r = 4 + idx
            row_vals = [
                idx, u.kode, u.nama_usaha, u.nama_pemilik, u.kategori_nama,
                u.kecamatan_nama, u.kelurahan, u.skala_usaha, u.status,
                u.alamat, u.no_hp, round(u.latitude, 6), round(u.longitude, 6),
                u.omzet_bulanan, u.jumlah_karyawan, u.tahun_berdiri,
            ]
            for c_idx, val in enumerate(row_vals, start=1):
                cell = ws.cell(row=r, column=c_idx, value=val)
                cell.font = Font(name="Calibri", size=10)
                cell.border = border
                if idx % 2 == 0:
                    cell.fill = alt_fill
                if c_idx == 14:
                    cell.number_format = '#,##0'
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                elif c_idx in (1, 2, 8, 9, 15, 16):
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                else:
                    cell.alignment = Alignment(vertical="center")

        # Auto width
        widths = [5, 10, 28, 22, 20, 18, 16, 11, 16, 28, 16, 12, 12, 18, 10, 12]
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A5"

        # Sheet Ringkasan Statistik
        stats = StatsService.compute(items)
        ws2 = wb.create_sheet(title="Ringkasan Statistik")
        ws2.merge_cells("A1:C1")
        ws2["A1"] = f"RINGKASAN STATISTIK UMKM - {config.APP_CITY.upper()}"
        ws2["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
        ws2["A1"].fill = PatternFill("solid", fgColor="0F172A")
        ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws2.row_dimensions[1].height = 28

        kpi_rows = [
            ("Total UMKM", stats.total_umkm),
            ("UMKM Aktif", stats.total_aktif),
            ("Perlu Verifikasi", stats.total_verifikasi),
            ("Tidak Aktif", stats.total_nonaktif),
            ("Kecamatan Tercakup", stats.total_kecamatan),
            ("Total Tenaga Kerja", stats.total_karyawan),
            ("Total Estimasi Omzet/Bulan", format_rupiah(stats.total_omzet)),
            ("Rata-rata Omzet/UMKM", format_rupiah(stats.rata_omzet)),
        ]
        for i, (label, val) in enumerate(kpi_rows, start=3):
            c1 = ws2.cell(row=i, column=1, value=label)
            c2 = ws2.cell(row=i, column=2, value=val)
            c1.font = Font(bold=True)
            c1.border = border
            c2.border = border

        row_ptr = len(kpi_rows) + 5
        ws2.cell(row=row_ptr, column=1, value="Kecamatan").font = Font(bold=True, color="FFFFFF")
        ws2.cell(row=row_ptr, column=1).fill = head_fill
        ws2.cell(row=row_ptr, column=2, value="Jumlah UMKM").font = Font(bold=True, color="FFFFFF")
        ws2.cell(row=row_ptr, column=2).fill = head_fill
        for kec, jml in stats.per_kecamatan:
            row_ptr += 1
            ws2.cell(row=row_ptr, column=1, value=kec).border = border
            ws2.cell(row=row_ptr, column=2, value=jml).border = border

        row_ptr += 2
        ws2.cell(row=row_ptr, column=1, value="Kategori Usaha").font = Font(bold=True, color="FFFFFF")
        ws2.cell(row=row_ptr, column=1).fill = head_fill
        ws2.cell(row=row_ptr, column=2, value="Jumlah UMKM").font = Font(bold=True, color="FFFFFF")
        ws2.cell(row=row_ptr, column=2).fill = head_fill
        for kat, jml, _ in stats.per_kategori:
            row_ptr += 1
            ws2.cell(row=row_ptr, column=1, value=kat).border = border
            ws2.cell(row=row_ptr, column=2, value=jml).border = border

        ws2.column_dimensions["A"].width = 30
        ws2.column_dimensions["B"].width = 24
        wb.save(dest)
        return dest


class PDFExporter(BaseExporter):
    """Ekspor laporan resmi PDF landscape menggunakan ReportLab."""

    @property
    def format_name(self) -> str:
        return "PDF (.pdf)"

    def export(self, items: List[UMKM], output_path: str | Path, title: str = "") -> Path:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )

        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        stats = StatsService.compute(items)

        doc = SimpleDocTemplate(
            str(dest),
            pagesize=landscape(A4),
            rightMargin=1.2 * cm,
            leftMargin=1.2 * cm,
            topMargin=1.2 * cm,
            bottomMargin=1.2 * cm,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "TitleStyle", parent=styles["Heading1"], fontSize=16, textColor=colors.HexColor("#0F172A"), spaceAfter=4
        )
        sub_style = ParagraphStyle(
            "SubStyle", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#475569"), spaceAfter=10
        )
        section_style = ParagraphStyle(
            "SectionStyle", parent=styles["Heading2"], fontSize=11, textColor=colors.HexColor("#0D9488"), spaceBefore=8, spaceAfter=4
        )
        cell_style = ParagraphStyle(
            "CellStyle", parent=styles["Normal"], fontSize=7.5, leading=9.5
        )

        story = [
            Paragraph(title or f"LAPORAN PEMETAAN UMKM {config.APP_CITY.upper()}", title_style),
            Paragraph(
                f"{config.APP_SUBTITLE} • {config.APP_PROVINCE} • Dicetak {datetime.now().strftime('%d-%m-%Y %H:%M')}",
                sub_style,
            ),
        ]

        # Tabel KPI ringkasan
        kpi_data = [
            ["Total UMKM", "Aktif", "Verifikasi", "Kecamatan", "Tenaga Kerja", "Total Omzet/Bulan"],
            [
                str(stats.total_umkm),
                str(stats.total_aktif),
                str(stats.total_verifikasi),
                str(stats.total_kecamatan),
                f"{stats.total_karyawan} orang",
                format_rupiah(stats.total_omzet, compact=True),
            ],
        ]
        kpi_table = Table(kpi_data, colWidths=[3.8 * cm, 3.2 * cm, 3.2 * cm, 3.4 * cm, 4.0 * cm, 5.2 * cm])
        kpi_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 10.5),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )
        story.append(kpi_table)
        story.append(Spacer(1, 10))
        story.append(Paragraph("Daftar Lengkap Data UMKM", section_style))

        data_rows = [[
            "No", "Kode", "Nama Usaha", "Pemilik", "Kategori", "Kecamatan",
            "Skala", "Status", "Koordinat", "Omzet/Bln", "Kary.",
        ]]
        for idx, u in enumerate(items, start=1):
            data_rows.append([
                str(idx),
                u.kode,
                Paragraph(html.escape(u.nama_usaha), cell_style),
                Paragraph(html.escape(u.nama_pemilik), cell_style),
                Paragraph(html.escape(u.kategori_nama), cell_style),
                Paragraph(html.escape(u.kecamatan_nama), cell_style),
                u.skala_usaha,
                u.status,
                f"{u.latitude:.4f},\n{u.longitude:.4f}",
                format_rupiah(u.omzet_bulanan, compact=True),
                str(u.jumlah_karyawan),
            ])

        table = Table(
            data_rows,
            colWidths=[0.9 * cm, 1.8 * cm, 5.1 * cm, 3.6 * cm, 3.4 * cm, 3.1 * cm, 1.6 * cm, 2.3 * cm, 2.2 * cm, 2.1 * cm, 1.1 * cm],
            repeatRows=1,
        )
        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D9488")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8),
                ("FONTSIZE", (0, 1), (-1, -1), 7.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("ALIGN", (0, 0), (1, -1), "CENTER"),
                ("ALIGN", (6, 0), (7, -1), "CENTER"),
                ("ALIGN", (10, 0), (10, -1), "CENTER"),
                ("ALIGN", (9, 1), (9, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ])
        )
        story.append(table)
        doc.build(story)
        return dest


class LeafletHTMLExporter(BaseExporter):
    """Ekspor peta web interaktif berbasis Leaflet.js (siap dibuka di browser)."""

    @property
    def format_name(self) -> str:
        return "Peta Web HTML"

    def export(self, items: List[UMKM], output_path: str | Path, title: str = "") -> Path:
        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            [
                {
                    "kode": u.kode,
                    "nama": u.nama_usaha,
                    "pemilik": u.nama_pemilik,
                    "kategori": u.kategori_nama,
                    "warna": u.kategori_warna,
                    "kecamatan": u.kecamatan_nama,
                    "alamat": u.alamat,
                    "skala": u.skala_usaha,
                    "status": u.status,
                    "lat": u.latitude,
                    "lng": u.longitude,
                    "omzet": format_rupiah(u.omzet_bulanan),
                    "karyawan": u.jumlah_karyawan,
                    "hp": u.no_hp,
                }
                for u in items
            ],
            ensure_ascii=False,
        )
        page_title = html.escape(title or f"Peta Interaktif UMKM - {config.APP_CITY}")
        html_doc = f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{page_title}</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <style>
    html, body {{ margin: 0; padding: 0; height: 100%; font-family: 'Segoe UI', system-ui, sans-serif; }}
    #map {{ width: 100%; height: 100%; }}
    .topbar {{
      position: fixed; top: 14px; left: 56px; z-index: 1000;
      background: rgba(15,23,42,0.92); color: #fff; padding: 10px 16px;
      border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.22);
      backdrop-filter: blur(8px);
    }}
    .topbar h1 {{ margin: 0; font-size: 15px; font-weight: 700; }}
    .topbar p {{ margin: 2px 0 0; font-size: 11px; color: #94a3b8; }}
    .popup-card h3 {{ margin: 0 0 4px; font-size: 14px; color: #0f172a; }}
    .popup-badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; color: #fff; font-size: 10px; font-weight: 600; margin-bottom: 6px; }}
    .popup-row {{ font-size: 12px; color: #334155; margin: 2px 0; }}
    .popup-btn {{ display: inline-block; margin-top: 6px; background: #0d9488; color: #fff; padding: 5px 10px; border-radius: 6px; text-decoration: none; font-size: 11px; }}
  </style>
</head>
<body>
  <div class="topbar">
    <h1>{page_title}</h1>
    <p>{len(items)} titik UMKM • {config.APP_CITY}, {config.APP_PROVINCE}</p>
  </div>
  <div id="map"></div>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const data = {payload};
    const map = L.map('map').setView([{config.DEFAULT_LAT}, {config.DEFAULT_LNG}], {config.DEFAULT_ZOOM});
    L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
      attribution: '&copy; OpenStreetMap contributors'
    }}).addTo(map);
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
    data.forEach(item => {{
      const marker = L.circleMarker([item.lat, item.lng], {{
        radius: 9, fillColor: item.warna || '#0D9488', color: '#ffffff',
        weight: 2, opacity: 1, fillOpacity: 0.92
      }}).addTo(map);
      marker.bindPopup(`
        <div class="popup-card">
          <h3>${{esc(item.nama)}}</h3>
          <span class="popup-badge" style="background:${{esc(item.warna)}}">${{esc(item.kategori)}}</span>
          <div class="popup-row"><b>Kode:</b> ${{esc(item.kode)}} (${{esc(item.skala)}})</div>
          <div class="popup-row"><b>Pemilik:</b> ${{esc(item.pemilik)}}</div>
          <div class="popup-row"><b>Wilayah:</b> Kec. ${{esc(item.kecamatan)}}</div>
          <div class="popup-row"><b>Alamat:</b> ${{esc(item.alamat)}}</div>
          <div class="popup-row"><b>Omzet:</b> ${{esc(item.omzet)}} • ${{esc(item.karyawan)}} karyawan</div>
          <a class="popup-btn" target="_blank" href="https://www.google.com/maps/dir/?api=1&destination=${{item.lat}},${{item.lng}}">Petunjuk Arah</a>
        </div>
      `);
    }});
  </script>
</body>
</html>
"""
        dest.write_text(html_doc, encoding="utf-8")
        return dest
