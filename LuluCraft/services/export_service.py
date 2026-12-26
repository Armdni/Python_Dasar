"""Layanan ekspor struk belanja dan laporan keuangan (CSV & PDF)."""
from __future__ import annotations

import csv
import os
from datetime import datetime
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config.theme import Paths
from utils.formatters import format_rupiah, format_tanggal_id


TERRACOTTA_RL = colors.HexColor("#9C5230")
OLIVE_RL = colors.HexColor("#5B6145")
CREAM_RL = colors.HexColor("#F7F3EC")
ESPRESSO_RL = colors.HexColor("#2D241E")
BORDER_RL = colors.HexColor("#DDD2C2")


class ExportService:
    """Menghasilkan file struk PDF/TXT dan laporan penjualan CSV/PDF."""

    @staticmethod
    def export_receipt_pdf(tx: Dict[str, Any], settings: Dict[str, str], target_path: str | None = None) -> str:
        Paths.ensure_dirs()
        nota = tx.get("nomor_nota", "NOTA")
        path = target_path or os.path.join(Paths.EXPORTS_DIR, f"Struk_{nota}.pdf")

        # Ukuran struk portrait estetik (95mm lebar)
        doc = SimpleDocTemplate(
            path,
            pagesize=(110 * mm, 210 * mm),
            leftMargin=8 * mm,
            rightMargin=8 * mm,
            topMargin=8 * mm,
            bottomMargin=8 * mm,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "LuluTitle", parent=styles["Title"], fontName="Times-Bold",
            fontSize=15, textColor=ESPRESSO_RL, alignment=1, spaceAfter=2,
        )
        sub_style = ParagraphStyle(
            "LuluSub", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.5, textColor=TERRACOTTA_RL, alignment=1, spaceAfter=6,
        )
        body_style = ParagraphStyle(
            "LuluBody", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.8, textColor=ESPRESSO_RL, leading=10,
        )
        center_muted = ParagraphStyle(
            "LuluMuted", parent=styles["Normal"], fontName="Helvetica-Oblique",
            fontSize=7.2, textColor=colors.HexColor("#6E5E52"), alignment=1,
        )

        story: List[Any] = []
        if os.path.exists(Paths.LOGO_PDF):
            logo = RLImage(Paths.LOGO_PDF, width=20 * mm, height=20 * mm)
            logo.hAlign = "CENTER"
            story.append(logo)
            story.append(Spacer(1, 3))

        story.append(Paragraph(settings.get("store_name", "LuluCraft"), title_style))
        story.append(Paragraph(settings.get("store_tagline", "HANDMADE • HEARTMADE"), sub_style))
        story.append(Paragraph(
            f"{settings.get('store_address', '')}<br/>Telp: {settings.get('store_phone', '')} • {settings.get('store_instagram', '')}",
            center_muted,
        ))
        story.append(Spacer(1, 6))

        meta = [
            ["No. Nota", nota],
            ["Tanggal", str(tx.get("tanggal", ""))[:16]],
            ["Pelanggan", tx.get("nama_pelanggan", "Pelanggan Umum")],
            ["Kasir", tx.get("kasir", "-")],
            ["Bayar", tx.get("metode_bayar", "Tunai")],
        ]
        meta_tbl = Table(meta, colWidths=[24 * mm, 68 * mm])
        meta_tbl.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#6E5E52")),
            ("TEXTCOLOR", (1, 0), (1, -1), ESPRESSO_RL),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
            ("LINEBELOW", (0, -1), (-1, -1), 0.7, BORDER_RL),
        ]))
        story.append(meta_tbl)
        story.append(Spacer(1, 6))

        rows = [["Produk", "Qty", "Subtotal"]]
        for item in tx.get("items", []):
            rows.append([
                Paragraph(f"{item['nama_produk']}<br/><font size='6.5' color='#7A6A5C'>{format_rupiah(item['harga_satuan'])}</font>", body_style),
                str(item["qty"]),
                format_rupiah(item["subtotal"]),
            ])

        item_tbl = Table(rows, colWidths=[54 * mm, 12 * mm, 26 * mm])
        item_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), CREAM_RL),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
            ("ALIGN", (2, 0), (2, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LINEBELOW", (0, 0), (-1, 0), 0.7, TERRACOTTA_RL),
            ("LINEBELOW", (0, -1), (-1, -1), 0.7, BORDER_RL),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(item_tbl)
        story.append(Spacer(1, 5))

        totals = [
            ["Subtotal", format_rupiah(tx.get("subtotal", 0))],
            ["Diskon", f"-{format_rupiah(tx.get('diskon', 0))}"],
            ["Biaya Packing", format_rupiah(tx.get("biaya_packing", 0))],
            ["TOTAL", format_rupiah(tx.get("grand_total", 0))],
            ["Dibayar", format_rupiah(tx.get("nominal_bayar", 0))],
            ["Kembalian", format_rupiah(tx.get("kembalian", 0))],
        ]
        tot_tbl = Table(totals, colWidths=[56 * mm, 36 * mm])
        tot_tbl.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.8),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
            ("FONTSIZE", (0, 3), (-1, 3), 9.2),
            ("TEXTCOLOR", (0, 3), (-1, 3), TERRACOTTA_RL),
            ("LINEABOVE", (0, 3), (-1, 3), 0.6, BORDER_RL),
            ("LINEBELOW", (0, 3), (-1, 3), 0.6, BORDER_RL),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ]))
        story.append(tot_tbl)
        story.append(Spacer(1, 10))
        story.append(Paragraph("Terima kasih telah mendukung karya tangan lokal.<br/>Semoga membawa kehangatan di setiap ruang Anda.", center_muted))

        doc.build(story)
        return path

    @staticmethod
    def export_sales_csv(transactions: List[Dict[str, Any]], target_path: str | None = None) -> str:
        Paths.ensure_dirs()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = target_path or os.path.join(Paths.EXPORTS_DIR, f"Laporan_Penjualan_LuluCraft_{stamp}.csv")
        headers = [
            "No Nota", "Tanggal", "Pelanggan", "Metode Bayar",
            "Subtotal", "Diskon", "Packing", "Grand Total", "Total HPP", "Laba Kotor", "Kasir",
        ]
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for t in transactions:
                writer.writerow([
                    t["nomor_nota"], t["tanggal"], t["nama_pelanggan"], t["metode_bayar"],
                    t["subtotal"], t["diskon"], t["biaya_packing"], t["grand_total"],
                    t["total_hpp"], t["laba_kotor"], t["kasir"],
                ])
        return path

    @staticmethod
    def export_report_pdf(
        transactions: List[Dict[str, Any]],
        summary: Dict[str, float],
        settings: Dict[str, str],
        period_label: str = "Semua Periode",
        target_path: str | None = None,
    ) -> str:
        Paths.ensure_dirs()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = target_path or os.path.join(Paths.EXPORTS_DIR, f"Laporan_Keuangan_LuluCraft_{stamp}.pdf")

        doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm, bottomMargin=14 * mm)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("RT", parent=styles["Title"], fontName="Times-Bold", fontSize=18, textColor=ESPRESSO_RL, alignment=0)
        sub_style = ParagraphStyle("RS", parent=styles["Normal"], fontName="Helvetica", fontSize=9, textColor=colors.HexColor("#6E5E52"))
        sec_style = ParagraphStyle("RSec", parent=styles["Heading2"], fontName="Times-Bold", fontSize=12, textColor=OLIVE_RL, spaceBefore=12, spaceAfter=6)

        story: List[Any] = []
        hdr_cells: List[Any] = []
        if os.path.exists(Paths.LOGO_PDF):
            hdr_cells.append(RLImage(Paths.LOGO_PDF, width=22 * mm, height=22 * mm))
        else:
            hdr_cells.append("")
        hdr_cells.append(Paragraph(
            f"<b>{settings.get('store_name', 'LuluCraft')} — Laporan Keuangan</b><br/>"
            f"<font size='9' color='#9C5230'>{settings.get('store_tagline', 'HANDMADE • HEARTMADE')}</font><br/>"
            f"<font size='8.5' color='#6E5E52'>Periode: {period_label}  •  Dicetak: {format_tanggal_id(datetime.now())}</font>",
            title_style,
        ))
        hdr = Table([hdr_cells], colWidths=[26 * mm, 150 * mm])
        hdr.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LINEBELOW", (0, 0), (-1, 0), 1.2, TERRACOTTA_RL),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ]))
        story.append(hdr)
        story.append(Spacer(1, 10))

        story.append(Paragraph("Ringkasan Laba Rugi", sec_style))
        sum_rows = [
            ["Indikator", "Nilai"],
            ["Jumlah Transaksi", f"{int(summary.get('jumlah_transaksi', 0))} transaksi"],
            ["Total Omzet Penjualan", format_rupiah(summary.get("omzet", 0))],
            ["Total HPP Produk Terjual", format_rupiah(summary.get("hpp", 0))],
            ["Laba Kotor", format_rupiah(summary.get("laba_kotor", 0))],
            ["Biaya Operasional & Lainnya", format_rupiah(summary.get("pengeluaran", 0))],
            ["LABA BERSIH", format_rupiah(summary.get("laba_bersih", 0))],
            ["Total DP Pesanan Custom (PO) Masuk", format_rupiah(summary.get("dp_po_masuk", 0))],
        ]
        sum_tbl = Table(sum_rows, colWidths=[116 * mm, 60 * mm])
        sum_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), OLIVE_RL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("BACKGROUND", (0, 6), (-1, 6), CREAM_RL),
            ("FONTNAME", (0, 6), (-1, 6), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 6), (-1, 6), TERRACOTTA_RL),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_RL),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(sum_tbl)
        story.append(Spacer(1, 10))

        story.append(Paragraph("Rincian Transaksi", sec_style))
        tx_rows = [["No. Nota", "Tanggal", "Pelanggan", "Metode", "Total", "Laba"]]
        for t in transactions[:60]:
            tx_rows.append([
                t["nomor_nota"],
                str(t["tanggal"])[:10],
                str(t["nama_pelanggan"])[:22],
                t["metode_bayar"],
                format_rupiah(t["grand_total"]),
                format_rupiah(t["laba_kotor"]),
            ])
        if len(tx_rows) == 1:
            tx_rows.append(["-", "-", "Belum ada transaksi", "-", "-", "-"])

        tx_tbl = Table(tx_rows, colWidths=[34 * mm, 24 * mm, 44 * mm, 20 * mm, 27 * mm, 27 * mm])
        tx_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), TERRACOTTA_RL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ALIGN", (4, 0), (-1, -1), "RIGHT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CREAM_RL]),
            ("GRID", (0, 0), (-1, -1), 0.4, BORDER_RL),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(tx_tbl)
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"{settings.get('store_address', '')}  •  {settings.get('store_phone', '')}", sub_style))
        doc.build(story)
        return path
