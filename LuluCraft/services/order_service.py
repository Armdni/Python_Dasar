"""Layanan transaksi kasir (POS) dan manajemen pesanan custom / Pre-Order (PO)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from database.db_manager import DatabaseManager
from models.order import ItemTransaksi, PesananCustom, STATUS_PO_LIST, Transaksi


class OrderService:
    """Mengelola checkout POS atomik dan alur produksi Pesanan Custom."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    # ================= TRANSAKSI KASIR (POS) =================
    def generate_nomor_nota(self) -> str:
        today = datetime.now().strftime("%Y%m%d")
        row = self._db.fetch_one(
            "SELECT COUNT(*) AS cnt FROM transactions WHERE nomor_nota LIKE ?",
            (f"LC-{today}-%",),
        )
        seq = int(row["cnt"] if row else 0) + 1
        return f"LC-{today}-{seq:03d}"

    def checkout_pos(self, transaksi: Transaksi) -> Transaksi:
        """Menyimpan transaksi dan memotong stok produk secara atomik (rollback bila gagal)."""
        transaksi.validasi()
        d = transaksi.to_dict()
        with self._db.connection() as conn:
            # 1. Validasi & kurangi stok setiap item
            for item in transaksi.items:
                row = conn.execute(
                    "SELECT id, nama, stok FROM products WHERE id = ?",
                    (item.produk_id,),
                ).fetchone()
                if not row:
                    raise ValueError(f"Produk '{item.nama_produk}' tidak ditemukan.")
                if int(row["stok"]) < item.qty:
                    raise ValueError(
                        f"Stok '{row['nama']}' tidak cukup (tersisa {row['stok']}, diminta {item.qty})."
                    )
                conn.execute(
                    "UPDATE products SET stok = stok - ? WHERE id = ?",
                    (item.qty, item.produk_id),
                )

            # 2. Simpan header transaksi
            cur = conn.execute(
                """INSERT INTO transactions
                   (nomor_nota, pelanggan_id, nama_pelanggan, subtotal, diskon, biaya_packing,
                    grand_total, total_hpp, laba_kotor, metode_bayar, nominal_bayar, kembalian,
                    kasir, catatan, tanggal)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    d["nomor_nota"], d["pelanggan_id"], d["nama_pelanggan"],
                    d["subtotal"], d["diskon"], d["biaya_packing"],
                    d["grand_total"], d["total_hpp"], d["laba_kotor"],
                    d["metode_bayar"], d["nominal_bayar"], d["kembalian"],
                    d["kasir"], d["catatan"], d["tanggal"],
                ),
            )
            tx_id = int(cur.lastrowid or 0)
            transaksi.id = tx_id

            # 3. Simpan detail item
            for item in transaksi.items:
                conn.execute(
                    """INSERT INTO transaction_items
                       (transaction_id, produk_id, nama_produk, harga_satuan, hpp_satuan, qty, subtotal, catatan)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        tx_id, item.produk_id, item.nama_produk,
                        item.harga_satuan, item.hpp_satuan, item.qty,
                        item.subtotal, item.catatan,
                    ),
                )
        return transaksi

    def list_transactions(self, start_date: str = "", end_date: str = "", limit: int = 200) -> List[Dict[str, Any]]:
        clauses: List[str] = []
        params: List[Any] = []
        if start_date:
            clauses.append("substr(tanggal, 1, 10) >= ?")
            params.append(start_date)
        if end_date:
            clauses.append("substr(tanggal, 1, 10) <= ?")
            params.append(end_date)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(int(limit))
        return self._db.fetch_all(
            f"SELECT * FROM transactions {where} ORDER BY tanggal DESC, id DESC LIMIT ?",
            params,
        )

    def get_transaction_detail(self, tx_id: int) -> Optional[Dict[str, Any]]:
        header = self._db.fetch_one("SELECT * FROM transactions WHERE id = ?", (tx_id,))
        if not header:
            return None
        items = self._db.fetch_all("SELECT * FROM transaction_items WHERE transaction_id = ?", (tx_id,))
        header["items"] = items
        return header

    # ================= PESANAN CUSTOM / PRE-ORDER (PO) =================
    def generate_kode_po(self) -> str:
        year = datetime.now().strftime("%Y")
        row = self._db.fetch_one(
            "SELECT COUNT(*) AS cnt FROM custom_orders WHERE kode_po LIKE ?",
            (f"PO-{year}-%",),
        )
        seq = int(row["cnt"] if row else 0) + 1
        return f"PO-{year}-{seq:03d}"

    def list_custom_orders(self, status_filter: str = "Semua", search: str = "") -> List[PesananCustom]:
        clauses: List[str] = []
        params: List[Any] = []
        if status_filter and status_filter != "Semua":
            if status_filter == "Aktif":
                clauses.append("status != 'Selesai'")
            else:
                clauses.append("status = ?")
                params.append(status_filter)
        if search.strip():
            like = f"%{search.strip()}%"
            clauses.append("(kode_po LIKE ? OR nama_pelanggan LIKE ? OR nama_produk LIKE ? OR detail_custom LIKE ?)")
            params.extend([like, like, like, like])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._db.fetch_all(
            f"SELECT * FROM custom_orders {where} ORDER BY (status = 'Selesai') ASC, deadline ASC, id DESC",
            params,
        )
        return [self._row_to_po(r) for r in rows]

    @staticmethod
    def _row_to_po(r: Dict[str, Any]) -> PesananCustom:
        return PesananCustom(
            kode_po=r["kode_po"],
            nama_pelanggan=r["nama_pelanggan"],
            kontak=r["kontak"],
            nama_produk=r["nama_produk"],
            kategori=r["kategori"],
            jumlah=r["jumlah"],
            detail_custom=r["detail_custom"],
            total_harga=r["total_harga"],
            dp_dibayar=r["dp_dibayar"],
            deadline=r["deadline"],
            status=r["status"],
            po_id=r["id"],
            created_at=r["created_at"],
        )

    def create_custom_order(self, po: PesananCustom) -> PesananCustom:
        po.validasi()
        d = po.to_dict()
        pid = self._db.execute(
            """INSERT INTO custom_orders
               (kode_po, nama_pelanggan, kontak, nama_produk, kategori, jumlah, detail_custom,
                total_harga, dp_dibayar, deadline, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                d["kode_po"], d["nama_pelanggan"], d["kontak"], d["nama_produk"],
                d["kategori"], d["jumlah"], d["detail_custom"], d["total_harga"],
                d["dp_dibayar"], d["deadline"], d["status"], d["created_at"],
            ),
        )
        po.id = pid
        return po

    def update_po_status(self, po_id: int, new_status: str) -> None:
        if new_status not in STATUS_PO_LIST:
            raise ValueError(f"Status '{new_status}' tidak valid.")
        self._db.execute("UPDATE custom_orders SET status = ? WHERE id = ?", (new_status, int(po_id)))

    def pay_po(self, po_id: int, nominal: float) -> PesananCustom:
        row = self._db.fetch_one("SELECT * FROM custom_orders WHERE id = ?", (int(po_id),))
        if not row:
            raise ValueError("Pesanan custom tidak ditemukan.")
        po = self._row_to_po(row)
        po.tambah_pembayaran(float(nominal))
        self._db.execute(
            "UPDATE custom_orders SET dp_dibayar = ? WHERE id = ?",
            (po.dp_dibayar, int(po_id)),
        )
        return po

    def delete_custom_order(self, po_id: int) -> None:
        self._db.execute("DELETE FROM custom_orders WHERE id = ?", (int(po_id),))
