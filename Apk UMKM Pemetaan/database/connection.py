"""Manajer koneksi SQLite (Singleton Pattern) beserta skema tabel relasional."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

import config


class DatabaseManager:
    """Mengelola koneksi SQLite terpusat dengan dukungan foreign key & transaksi aman."""

    _instance: Optional["DatabaseManager"] = None

    def __init__(self, db_path: Optional[Path | str] = None) -> None:
        self._db_path: Path = Path(db_path) if db_path else config.DB_PATH
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: Optional[sqlite3.Connection] = None
        self.initialize_schema()

    @classmethod
    def get_instance(cls, db_path: Optional[Path | str] = None) -> "DatabaseManager":
        """Ambil instance tunggal DatabaseManager untuk database aplikasi utama."""
        if cls._instance is None or (db_path and Path(db_path) != cls._instance._db_path):
            cls._instance = cls(db_path=db_path)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        if cls._instance is not None:
            cls._instance.close()
            cls._instance = None

    @property
    def db_path(self) -> Path:
        return self._db_path

    def get_connection(self) -> sqlite3.Connection:
        if self._conn is None:
            conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA journal_mode = WAL;")
            self._conn = conn
        return self._conn

    def close(self) -> None:
        if self._conn is not None:
            try:
                self._conn.close()
            finally:
                self._conn = None

    def reconnect(self) -> None:
        """Tutup koneksi lama lalu buka kembali (berguna setelah Restore DB)."""
        self.close()
        self.get_connection()
        self.initialize_schema()

    def initialize_schema(self) -> None:
        """Buat tabel relasional jika belum tersedia."""
        conn = self.get_connection()
        with conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS kategori (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT NOT NULL UNIQUE,
                    warna_marker TEXT NOT NULL DEFAULT '#0D9488',
                    ikon TEXT NOT NULL DEFAULT 'store',
                    deskripsi TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS kecamatan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT NOT NULL UNIQUE,
                    kode_pos TEXT DEFAULT '',
                    jumlah_kelurahan INTEGER NOT NULL DEFAULT 0,
                    center_lat REAL NOT NULL,
                    center_lng REAL NOT NULL,
                    luas_km2 REAL NOT NULL DEFAULT 0.0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS umkm (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kode TEXT NOT NULL UNIQUE,
                    nama_usaha TEXT NOT NULL,
                    nama_pemilik TEXT NOT NULL,
                    kategori_id INTEGER NOT NULL,
                    kecamatan_id INTEGER NOT NULL,
                    skala_usaha TEXT NOT NULL DEFAULT 'Mikro',
                    alamat TEXT NOT NULL,
                    kelurahan TEXT DEFAULT '',
                    no_hp TEXT DEFAULT '',
                    jam_operasional TEXT DEFAULT '08:00 - 21:00',
                    status TEXT NOT NULL DEFAULT 'Aktif',
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    omzet_bulanan REAL NOT NULL DEFAULT 0.0,
                    jumlah_karyawan INTEGER NOT NULL DEFAULT 1,
                    tahun_berdiri INTEGER NOT NULL DEFAULT 2020,
                    nib TEXT DEFAULT '',
                    deskripsi TEXT DEFAULT '',
                    foto_path TEXT DEFAULT '',
                    tanggal_input TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (kategori_id) REFERENCES kategori(id) ON DELETE RESTRICT,
                    FOREIGN KEY (kecamatan_id) REFERENCES kecamatan(id) ON DELETE RESTRICT
                );

                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    nama_lengkap TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'Surveyor',
                    password_hash TEXT NOT NULL,
                    email TEXT DEFAULT '',
                    aktif INTEGER NOT NULL DEFAULT 1,
                    last_login TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS activity_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    aksi TEXT NOT NULL,
                    modul TEXT NOT NULL,
                    keterangan TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_umkm_kategori ON umkm(kategori_id);
                CREATE INDEX IF NOT EXISTS idx_umkm_kecamatan ON umkm(kecamatan_id);
                CREATE INDEX IF NOT EXISTS idx_umkm_status ON umkm(status);
                CREATE INDEX IF NOT EXISTS idx_umkm_nama ON umkm(nama_usaha);
                CREATE INDEX IF NOT EXISTS idx_logs_created ON activity_logs(created_at);
                """
            )
