"""Layanan analitik dan metrik KPI untuk Dashboard serta Laporan Laba Rugi."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Tuple

from database.db_manager import DatabaseManager


class AnalyticsService:
    """Menyediakan agregasi data penjualan, laba bersih, kategori, dan peringatan stok."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def dashboard_summary(self) -> Dict[str, Any]:
        month_prefix = datetime.now().strftime("%Y-%m")
        today_prefix = datetime.now().strftime("%Y-%m-%d")

        sales_month = self._db.fetch_one(
            "SELECT COALESCE(SUM(grand_total), 0) AS omzet, COALESCE(SUM(laba_kotor), 0) AS laba, COUNT(*) AS jml "
            "FROM transactions WHERE substr(tanggal, 1, 7) = ?",
            (month_prefix,),
        ) or {"omzet": 0, "laba": 0, "jml": 0}

        sales_today = self._db.fetch_one(
            "SELECT COALESCE(SUM(grand_total), 0) AS omzet, COUNT(*) AS jml "
            "FROM transactions WHERE substr(tanggal, 1, 10) = ?",
            (today_prefix,),
        ) or {"omzet": 0, "jml": 0}

        exp_month = self._db.fetch_one(
            "SELECT COALESCE(SUM(nominal), 0) AS total FROM expenses WHERE substr(tanggal, 1, 7) = ?",
            (month_prefix,),
        ) or {"total": 0}

        po_active = self._db.fetch_one(
            "SELECT COUNT(*) AS cnt, COALESCE(SUM(total_harga - dp_dibayar), 0) AS piutang "
            "FROM custom_orders WHERE status != 'Selesai'"
        ) or {"cnt": 0, "piutang": 0}

        asset_prod = self._db.fetch_one(
            "SELECT COALESCE(SUM(stok * hpp), 0) AS total FROM products"
        ) or {"total": 0}

        asset_mat = self._db.fetch_one(
            "SELECT COALESCE(SUM(stok * harga_satuan), 0) AS total FROM materials"
        ) or {"total": 0}

        best = self._db.fetch_one(
            """SELECT nama_produk, SUM(qty) AS terjual
               FROM transaction_items
               GROUP BY nama_produk ORDER BY terjual DESC LIMIT 1"""
        )

        low_products = self._db.fetch_all(
            "SELECT kode, nama, stok, stok_minimum FROM products WHERE stok <= stok_minimum ORDER BY stok ASC"
        )
        low_materials = self._db.fetch_all(
            "SELECT kode, nama, stok, stok_minimum, satuan FROM materials WHERE stok <= stok_minimum ORDER BY stok ASC"
        )
        urgent_pos = self._db.fetch_all(
            "SELECT kode_po, nama_pelanggan, nama_produk, deadline, status, (total_harga - dp_dibayar) AS sisa "
            "FROM custom_orders WHERE status != 'Selesai' ORDER BY deadline ASC LIMIT 5"
        )

        laba_bersih = float(sales_month["laba"]) - float(exp_month["total"])
        return {
            "omzet_bulan": float(sales_month["omzet"]),
            "jumlah_tx_bulan": int(sales_month["jml"]),
            "omzet_hari": float(sales_today["omzet"]),
            "jumlah_tx_hari": int(sales_today["jml"]),
            "laba_kotor_bulan": float(sales_month["laba"]),
            "pengeluaran_bulan": float(exp_month["total"]),
            "laba_bersih_bulan": laba_bersih,
            "po_aktif": int(po_active["cnt"]),
            "po_piutang": float(po_active["piutang"]),
            "nilai_aset": float(asset_prod["total"]) + float(asset_mat["total"]),
            "best_seller": best["nama_produk"] if best else "-",
            "best_seller_qty": int(best["terjual"]) if best else 0,
            "low_products": low_products,
            "low_materials": low_materials,
            "urgent_pos": urgent_pos,
        }

    def sales_trend(self, days: int = 14) -> List[Tuple[str, float]]:
        """Mengembalikan tren omzet harian dalam N hari terakhir."""
        today = datetime.now().date()
        start = today - timedelta(days=days - 1)
        rows = self._db.fetch_all(
            """SELECT substr(tanggal, 1, 10) AS tgl, SUM(grand_total) AS total
               FROM transactions
               WHERE substr(tanggal, 1, 10) >= ?
               GROUP BY substr(tanggal, 1, 10)""",
            (start.strftime("%Y-%m-%d"),),
        )
        by_day = {r["tgl"]: float(r["total"]) for r in rows}
        series: List[Tuple[str, float]] = []
        for i in range(days):
            d = start + timedelta(days=i)
            key = d.strftime("%Y-%m-%d")
            series.append((d.strftime("%d/%m"), by_day.get(key, 0.0)))
        return series

    def category_breakdown(self) -> List[Tuple[str, float]]:
        """Mengembalikan proporsi pendapatan penjualan berdasarkan kategori produk."""
        rows = self._db.fetch_all(
            """SELECT COALESCE(p.kategori, 'Lainnya') AS kategori, SUM(ti.subtotal) AS total
               FROM transaction_items ti
               LEFT JOIN products p ON p.id = ti.produk_id
               GROUP BY COALESCE(p.kategori, 'Lainnya')
               ORDER BY total DESC"""
        )
        return [(r["kategori"], float(r["total"])) for r in rows if float(r["total"]) > 0]

    def profit_loss_report(self, start_date: str = "", end_date: str = "") -> Dict[str, float]:
        tx_clauses, exp_clauses = [], []
        tx_params, exp_params = [], []
        if start_date:
            tx_clauses.append("substr(tanggal, 1, 10) >= ?")
            tx_params.append(start_date)
            exp_clauses.append("tanggal >= ?")
            exp_params.append(start_date)
        if end_date:
            tx_clauses.append("substr(tanggal, 1, 10) <= ?")
            tx_params.append(end_date)
            exp_clauses.append("tanggal <= ?")
            exp_params.append(end_date)
        tx_where = f"WHERE {' AND '.join(tx_clauses)}" if tx_clauses else ""
        exp_where = f"WHERE {' AND '.join(exp_clauses)}" if exp_clauses else ""

        tx = self._db.fetch_one(
            f"""SELECT COUNT(*) AS cnt,
                       COALESCE(SUM(subtotal), 0) AS subtotal,
                       COALESCE(SUM(diskon), 0) AS diskon,
                       COALESCE(SUM(biaya_packing), 0) AS packing,
                       COALESCE(SUM(grand_total), 0) AS omzet,
                       COALESCE(SUM(total_hpp), 0) AS hpp,
                       COALESCE(SUM(laba_kotor), 0) AS laba_kotor
                FROM transactions {tx_where}""",
            tx_params,
        ) or {}
        exp = self._db.fetch_one(
            f"SELECT COALESCE(SUM(nominal), 0) AS total FROM expenses {exp_where}",
            exp_params,
        ) or {"total": 0}
        po_dp = self._db.fetch_one(
            "SELECT COALESCE(SUM(dp_dibayar), 0) AS dp_masuk FROM custom_orders"
        ) or {"dp_masuk": 0}

        omzet = float(tx.get("omzet", 0))
        laba_kotor = float(tx.get("laba_kotor", 0))
        pengeluaran = float(exp.get("total", 0))
        return {
            "jumlah_transaksi": float(tx.get("cnt", 0)),
            "subtotal": float(tx.get("subtotal", 0)),
            "diskon": float(tx.get("diskon", 0)),
            "packing": float(tx.get("packing", 0)),
            "omzet": omzet,
            "hpp": float(tx.get("hpp", 0)),
            "laba_kotor": laba_kotor,
            "pengeluaran": pengeluaran,
            "laba_bersih": laba_kotor - pengeluaran,
            "dp_po_masuk": float(po_dp.get("dp_masuk", 0)),
        }

    def top_products(self, limit: int = 8) -> List[Dict[str, Any]]:
        return self._db.fetch_all(
            """SELECT nama_produk, SUM(qty) AS qty, SUM(subtotal) AS omzet
               FROM transaction_items
               GROUP BY nama_produk ORDER BY qty DESC LIMIT ?""",
            (limit,),
        )
