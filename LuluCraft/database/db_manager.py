"""Manajer basis data SQLite dengan context manager transaksi aman."""
from __future__ import annotations

import shutil
import sqlite3
from contextlib import contextmanager
from typing import Any, Dict, Iterable, Iterator, List, Optional

from config.theme import Paths


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    nama_lengkap TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    peran TEXT NOT NULL CHECK(peran IN ('admin', 'kasir')),
    aktif INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode TEXT NOT NULL UNIQUE,
    nama TEXT NOT NULL,
    kategori TEXT NOT NULL,
    harga_jual REAL NOT NULL,
    hpp REAL NOT NULL DEFAULT 0,
    stok INTEGER NOT NULL DEFAULT 0,
    stok_minimum INTEGER NOT NULL DEFAULT 3,
    varian TEXT DEFAULT '',
    tipe_stok TEXT NOT NULL DEFAULT 'Ready',
    estimasi_hari INTEGER NOT NULL DEFAULT 1,
    gambar TEXT DEFAULT '',
    badge TEXT DEFAULT '',
    deskripsi TEXT DEFAULT '',
    atribut_khusus TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS materials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode TEXT NOT NULL UNIQUE,
    nama TEXT NOT NULL,
    kategori TEXT NOT NULL,
    stok REAL NOT NULL DEFAULT 0,
    satuan TEXT NOT NULL,
    stok_minimum REAL NOT NULL DEFAULT 5,
    harga_satuan REAL NOT NULL DEFAULT 0,
    supplier TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS material_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    tipe TEXT NOT NULL CHECK(tipe IN ('MASUK', 'KELUAR')),
    jumlah REAL NOT NULL,
    catatan TEXT DEFAULT '',
    tanggal TEXT NOT NULL,
    FOREIGN KEY(material_id) REFERENCES materials(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    telepon TEXT DEFAULT '',
    alamat TEXT DEFAULT '',
    catatan TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nomor_nota TEXT NOT NULL UNIQUE,
    pelanggan_id INTEGER,
    nama_pelanggan TEXT NOT NULL,
    subtotal REAL NOT NULL,
    diskon REAL NOT NULL DEFAULT 0,
    biaya_packing REAL NOT NULL DEFAULT 0,
    grand_total REAL NOT NULL,
    total_hpp REAL NOT NULL DEFAULT 0,
    laba_kotor REAL NOT NULL DEFAULT 0,
    metode_bayar TEXT NOT NULL,
    nominal_bayar REAL NOT NULL DEFAULT 0,
    kembalian REAL NOT NULL DEFAULT 0,
    kasir TEXT DEFAULT '',
    catatan TEXT DEFAULT '',
    tanggal TEXT NOT NULL,
    FOREIGN KEY(pelanggan_id) REFERENCES customers(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS transaction_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    produk_id INTEGER,
    nama_produk TEXT NOT NULL,
    harga_satuan REAL NOT NULL,
    hpp_satuan REAL NOT NULL DEFAULT 0,
    qty INTEGER NOT NULL,
    subtotal REAL NOT NULL,
    catatan TEXT DEFAULT '',
    FOREIGN KEY(transaction_id) REFERENCES transactions(id) ON DELETE CASCADE,
    FOREIGN KEY(produk_id) REFERENCES products(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS custom_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_po TEXT NOT NULL UNIQUE,
    nama_pelanggan TEXT NOT NULL,
    kontak TEXT DEFAULT '',
    nama_produk TEXT NOT NULL,
    kategori TEXT NOT NULL,
    jumlah INTEGER NOT NULL DEFAULT 1,
    detail_custom TEXT DEFAULT '',
    total_harga REAL NOT NULL,
    dp_dibayar REAL NOT NULL DEFAULT 0,
    deadline TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Antrean',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tanggal TEXT NOT NULL,
    kategori TEXT NOT NULL,
    deskripsi TEXT NOT NULL,
    nominal REAL NOT NULL
);
"""


class DatabaseManager:
    """Mengelola koneksi, skema, query terparameter, dan backup SQLite."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        Paths.ensure_dirs()
        self.db_path = db_path or Paths.DB_PATH
        self.initialize()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Membuka koneksi dengan Row factory, foreign key aktif, dan auto commit/rollback."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        """Membuat seluruh tabel bila belum ada."""
        with self.connection() as conn:
            conn.executescript(SCHEMA_SQL)

    def fetch_all(self, query: str, params: Iterable[Any] = ()) -> List[Dict[str, Any]]:
        with self.connection() as conn:
            rows = conn.execute(query, tuple(params)).fetchall()
            return [dict(r) for r in rows]

    def fetch_one(self, query: str, params: Iterable[Any] = ()) -> Optional[Dict[str, Any]]:
        with self.connection() as conn:
            row = conn.execute(query, tuple(params)).fetchone()
            return dict(row) if row else None

    def execute(self, query: str, params: Iterable[Any] = ()) -> int:
        with self.connection() as conn:
            cur = conn.execute(query, tuple(params))
            return int(cur.lastrowid or 0)

    def backup_to(self, target_path: str) -> str:
        """Membuat salinan cadangan aman file database SQLite."""
        shutil.copy2(self.db_path, target_path)
        return target_path
