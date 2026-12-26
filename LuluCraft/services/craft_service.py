"""Layanan CRUD produk kerajinan, bahan baku, pelanggan, pengeluaran, dan pengaturan."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from database.db_manager import DatabaseManager
from models.customer import Pelanggan
from models.expense import Pengeluaran
from models.material import BahanBaku
from models.product import ProdukKerajinan, buat_produk_dari_dict


class CraftService:
    """Service terpadu untuk manajemen katalog, inventaris bahan, CRM, dan toko."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    # ================= PRODUK KERAJINAN =================
    def list_products(self, kategori: str = "Semua", search: str = "") -> List[ProdukKerajinan]:
        clauses: List[str] = []
        params: List[Any] = []
        if kategori and kategori != "Semua":
            clauses.append("kategori = ?")
            params.append(kategori)
        if search.strip():
            like = f"%{search.strip()}%"
            clauses.append("(nama LIKE ? OR kode LIKE ? OR varian LIKE ? OR deskripsi LIKE ?)")
            params.extend([like, like, like, like])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._db.fetch_all(f"SELECT * FROM products {where} ORDER BY id ASC", params)
        return [buat_produk_dari_dict(r) for r in rows]

    def get_product(self, product_id: int) -> Optional[ProdukKerajinan]:
        row = self._db.fetch_one("SELECT * FROM products WHERE id = ?", (product_id,))
        return buat_produk_dari_dict(row) if row else None

    def save_product(self, produk: ProdukKerajinan) -> ProdukKerajinan:
        produk.validasi()
        d = produk.to_dict()
        if produk.id:
            self._db.execute(
                """UPDATE products SET
                   kode=?, nama=?, kategori=?, harga_jual=?, hpp=?, stok=?, stok_minimum=?,
                   varian=?, tipe_stok=?, estimasi_hari=?, gambar=?, badge=?, deskripsi=?, atribut_khusus=?
                   WHERE id=?""",
                (
                    d["kode"], d["nama"], d["kategori"], d["harga_jual"], d["hpp"],
                    d["stok"], d["stok_minimum"], d["varian"], d["tipe_stok"],
                    d["estimasi_hari"], d["gambar"], d["badge"], d["deskripsi"],
                    d["atribut_khusus"], produk.id,
                ),
            )
            return produk

        if self._db.fetch_one("SELECT id FROM products WHERE kode = ?", (d["kode"],)):
            raise ValueError(f"Kode produk '{d['kode']}' sudah digunakan.")
        pid = self._db.execute(
            """INSERT INTO products
               (kode, nama, kategori, harga_jual, hpp, stok, stok_minimum, varian,
                tipe_stok, estimasi_hari, gambar, badge, deskripsi, atribut_khusus, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                d["kode"], d["nama"], d["kategori"], d["harga_jual"], d["hpp"],
                d["stok"], d["stok_minimum"], d["varian"], d["tipe_stok"],
                d["estimasi_hari"], d["gambar"], d["badge"], d["deskripsi"],
                d["atribut_khusus"], d["created_at"],
            ),
        )
        produk.id = pid
        return produk

    def update_product_pricing(self, product_id: int, hpp: float, harga_jual: float) -> None:
        if hpp < 0 or harga_jual <= 0:
            raise ValueError("HPP tidak boleh negatif dan harga jual harus > 0.")
        self._db.execute(
            "UPDATE products SET hpp = ?, harga_jual = ? WHERE id = ?",
            (float(hpp), float(harga_jual), int(product_id)),
        )

    def delete_product(self, product_id: int) -> None:
        self._db.execute("DELETE FROM products WHERE id = ?", (int(product_id),))

    # ================= BAHAN BAKU =================
    def list_materials(self, search: str = "", only_kritis: bool = False) -> List[BahanBaku]:
        clauses: List[str] = []
        params: List[Any] = []
        if search.strip():
            like = f"%{search.strip()}%"
            clauses.append("(nama LIKE ? OR kode LIKE ? OR kategori LIKE ? OR supplier LIKE ?)")
            params.extend([like, like, like, like])
        if only_kritis:
            clauses.append("stok <= stok_minimum")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._db.fetch_all(f"SELECT * FROM materials {where} ORDER BY (stok <= stok_minimum) DESC, nama ASC", params)
        return [
            BahanBaku(
                kode=r["kode"], nama=r["nama"], kategori=r["kategori"],
                stok=r["stok"], satuan=r["satuan"], stok_minimum=r["stok_minimum"],
                harga_satuan=r["harga_satuan"], supplier=r["supplier"],
                bahan_id=r["id"], created_at=r["created_at"],
            )
            for r in rows
        ]

    def save_material(self, bahan: BahanBaku) -> BahanBaku:
        bahan.validasi()
        d = bahan.to_dict()
        if bahan.id:
            self._db.execute(
                """UPDATE materials SET kode=?, nama=?, kategori=?, stok=?, satuan=?,
                   stok_minimum=?, harga_satuan=?, supplier=? WHERE id=?""",
                (
                    d["kode"], d["nama"], d["kategori"], d["stok"], d["satuan"],
                    d["stok_minimum"], d["harga_satuan"], d["supplier"], bahan.id,
                ),
            )
            return bahan
        if self._db.fetch_one("SELECT id FROM materials WHERE kode = ?", (d["kode"],)):
            raise ValueError(f"Kode bahan '{d['kode']}' sudah digunakan.")
        bid = self._db.execute(
            """INSERT INTO materials (kode, nama, kategori, stok, satuan, stok_minimum, harga_satuan, supplier, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                d["kode"], d["nama"], d["kategori"], d["stok"], d["satuan"],
                d["stok_minimum"], d["harga_satuan"], d["supplier"], d["created_at"],
            ),
        )
        bahan.id = bid
        return bahan

    def adjust_material_stock(self, material_id: int, tipe: str, jumlah: float, catatan: str = "") -> None:
        if tipe not in ("MASUK", "KELUAR"):
            raise ValueError("Tipe mutasi stok harus MASUK atau KELUAR.")
        if jumlah <= 0:
            raise ValueError("Jumlah mutasi harus lebih dari 0.")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._db.connection() as conn:
            row = conn.execute("SELECT stok, nama FROM materials WHERE id = ?", (material_id,)).fetchone()
            if not row:
                raise ValueError("Bahan baku tidak ditemukan.")
            current = float(row["stok"])
            new_stok = current + jumlah if tipe == "MASUK" else current - jumlah
            if new_stok < 0:
                raise ValueError(f"Stok '{row['nama']}' tidak mencukupi (tersisa {current:g}).")
            conn.execute("UPDATE materials SET stok = ? WHERE id = ?", (round(new_stok, 2), material_id))
            conn.execute(
                "INSERT INTO material_logs (material_id, tipe, jumlah, catatan, tanggal) VALUES (?, ?, ?, ?, ?)",
                (material_id, tipe, float(jumlah), catatan.strip(), now),
            )

    def recent_material_logs(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self._db.fetch_all(
            """SELECT l.*, m.nama AS nama_bahan, m.satuan
               FROM material_logs l
               JOIN materials m ON m.id = l.material_id
               ORDER BY l.id DESC LIMIT ?""",
            (limit,),
        )

    def delete_material(self, material_id: int) -> None:
        self._db.execute("DELETE FROM materials WHERE id = ?", (int(material_id),))

    # ================= PELANGGAN =================
    def list_customers(self, search: str = "") -> List[Pelanggan]:
        if search.strip():
            like = f"%{search.strip()}%"
            rows = self._db.fetch_all(
                "SELECT * FROM customers WHERE nama LIKE ? OR telepon LIKE ? OR alamat LIKE ? ORDER BY nama ASC",
                (like, like, like),
            )
        else:
            rows = self._db.fetch_all("SELECT * FROM customers ORDER BY nama ASC")
        return [
            Pelanggan(
                nama=r["nama"], telepon=r["telepon"], alamat=r["alamat"],
                catatan=r["catatan"], pelanggan_id=r["id"], created_at=r["created_at"],
            )
            for r in rows
        ]

    def save_customer(self, cust: Pelanggan) -> Pelanggan:
        cust.validasi()
        d = cust.to_dict()
        if cust.id:
            self._db.execute(
                "UPDATE customers SET nama=?, telepon=?, alamat=?, catatan=? WHERE id=?",
                (d["nama"], d["telepon"], d["alamat"], d["catatan"], cust.id),
            )
            return cust
        cid = self._db.execute(
            "INSERT INTO customers (nama, telepon, alamat, catatan, created_at) VALUES (?, ?, ?, ?, ?)",
            (d["nama"], d["telepon"], d["alamat"], d["catatan"], d["created_at"]),
        )
        cust.id = cid
        return cust

    def delete_customer(self, customer_id: int) -> None:
        self._db.execute("DELETE FROM customers WHERE id = ?", (int(customer_id),))

    # ================= PENGELUARAN =================
    def list_expenses(self, start_date: str = "", end_date: str = "") -> List[Pengeluaran]:
        clauses: List[str] = []
        params: List[Any] = []
        if start_date:
            clauses.append("tanggal >= ?")
            params.append(start_date)
        if end_date:
            clauses.append("tanggal <= ?")
            params.append(end_date)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._db.fetch_all(f"SELECT * FROM expenses {where} ORDER BY tanggal DESC, id DESC", params)
        return [
            Pengeluaran(
                tanggal=r["tanggal"], kategori=r["kategori"],
                deskripsi=r["deskripsi"], nominal=r["nominal"], expense_id=r["id"],
            )
            for r in rows
        ]

    def add_expense(self, exp: Pengeluaran) -> Pengeluaran:
        exp.validasi()
        eid = self._db.execute(
            "INSERT INTO expenses (tanggal, kategori, deskripsi, nominal) VALUES (?, ?, ?, ?)",
            (exp.tanggal, exp.kategori, exp.deskripsi, exp.nominal),
        )
        exp.id = eid
        return exp

    def delete_expense(self, expense_id: int) -> None:
        self._db.execute("DELETE FROM expenses WHERE id = ?", (int(expense_id),))

    # ================= PENGATURAN TOKO =================
    def get_settings(self) -> Dict[str, str]:
        rows = self._db.fetch_all("SELECT key, value FROM settings")
        return {r["key"]: r["value"] for r in rows}

    def update_settings(self, data: Dict[str, str]) -> None:
        with self._db.connection() as conn:
            for k, v in data.items():
                conn.execute(
                    "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                    (str(k), str(v)),
                )
