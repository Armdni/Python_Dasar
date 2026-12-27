"""DatabaseManager — koneksi SQLite, skema tabel, dan data awal SIPETA."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

from . import config, seed
from .security import hash_password

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    nama TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'operator',
    aktif INTEGER NOT NULL DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS kecamatan (
    id INTEGER PRIMARY KEY,
    nama TEXT NOT NULL UNIQUE,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS kelurahan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    kecamatan_id INTEGER NOT NULL REFERENCES kecamatan(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS kategori (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT UNIQUE NOT NULL,
    warna TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS umkm (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_usaha TEXT NOT NULL,
    pemilik TEXT NOT NULL,
    nik TEXT DEFAULT '',
    no_hp TEXT DEFAULT '',
    kategori_id INTEGER REFERENCES kategori(id) ON DELETE SET NULL,
    kecamatan_id INTEGER REFERENCES kecamatan(id) ON DELETE SET NULL,
    kelurahan_id INTEGER REFERENCES kelurahan(id) ON DELETE SET NULL,
    alamat TEXT DEFAULT '',
    latitude REAL,
    longitude REAL,
    skala TEXT NOT NULL DEFAULT 'Mikro',
    status TEXT NOT NULL DEFAULT 'Aktif',
    tahun_berdiri INTEGER DEFAULT 0,
    jumlah_karyawan INTEGER DEFAULT 0,
    omzet REAL DEFAULT 0,
    produk_unggulan TEXT DEFAULT '',
    deskripsi TEXT DEFAULT '',
    created_at TEXT DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS log_aktivitas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT DEFAULT 'Sistem',
    aksi TEXT NOT NULL,
    keterangan TEXT DEFAULT '',
    waktu TEXT DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS pengaturan (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE INDEX IF NOT EXISTS idx_umkm_kecamatan ON umkm(kecamatan_id);
CREATE INDEX IF NOT EXISTS idx_umkm_kategori ON umkm(kategori_id);
CREATE INDEX IF NOT EXISTS idx_umkm_nama ON umkm(nama_usaha);
CREATE INDEX IF NOT EXISTS idx_kelurahan_kecamatan ON kelurahan(kecamatan_id);
"""


class DatabaseManager:
    """Mengelola koneksi tunggal SQLite untuk seluruh aplikasi."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path else config.DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    # ------------------------------------------------------------------ setup
    def _initialize(self) -> None:
        self.conn.executescript(SCHEMA)
        if self._count("users") == 0:
            self._seed_users()
        if self._count("kecamatan") == 0:
            self._seed_wilayah()
        if self._count("kategori") == 0:
            self._seed_kategori()
        if self._count("umkm") == 0:
            self._seed_umkm()
        if self._count("pengaturan") == 0:
            self._seed_pengaturan()
        if self._count("log_aktivitas") == 0:
            self._seed_log()
        self.conn.commit()

    def _count(self, table: str) -> int:
        row = self.conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()
        return int(row["n"]) if row else 0

    def _seed_users(self) -> None:
        for username, nama, role, password in seed.DEMO_USERS:
            self.conn.execute(
                "INSERT INTO users (username, nama, password_hash, role, aktif) VALUES (?, ?, ?, ?, 1)",
                (username, nama, hash_password(password), role),
            )

    def _seed_wilayah(self) -> None:
        for kec_id, nama, lat, lon in seed.KECAMATAN:
            self.conn.execute(
                "INSERT INTO kecamatan (id, nama, latitude, longitude) VALUES (?, ?, ?, ?)",
                (kec_id, nama, lat, lon),
            )
            for kelurahan in seed.KELURAHAN[nama]:
                self.conn.execute(
                    "INSERT INTO kelurahan (nama, kecamatan_id) VALUES (?, ?)",
                    (kelurahan, kec_id),
                )

    def _seed_kategori(self) -> None:
        for nama, warna in seed.KATEGORI:
            self.conn.execute("INSERT INTO kategori (nama, warna) VALUES (?, ?)", (nama, warna))

    def _seed_umkm(self) -> None:
        kecamatan_rows = self.query("SELECT id, nama, latitude, longitude FROM kecamatan ORDER BY id")
        kelurahan_rows = self.query("SELECT id, nama, kecamatan_id FROM kelurahan ORDER BY id")
        kategori_rows = self.query("SELECT id, nama, warna FROM kategori ORDER BY id")
        records = seed.build_seed_umkm(kecamatan_rows, kelurahan_rows, kategori_rows)
        columns = [
            "nama_usaha", "pemilik", "nik", "no_hp", "kategori_id", "kecamatan_id",
            "kelurahan_id", "alamat", "latitude", "longitude", "skala", "status",
            "tahun_berdiri", "jumlah_karyawan", "omzet", "produk_unggulan",
            "deskripsi", "created_at", "updated_at",
        ]
        placeholders = ", ".join("?" for _ in columns)
        sql = f"INSERT INTO umkm ({', '.join(columns)}) VALUES ({placeholders})"
        self.conn.executemany(sql, [tuple(rec[col] for col in columns) for rec in records])

    def _seed_pengaturan(self) -> None:
        for key, value in seed.PENGATURAN_AWAL.items():
            self.conn.execute(
                "INSERT OR REPLACE INTO pengaturan (key, value) VALUES (?, ?)", (key, value)
            )

    def _seed_log(self) -> None:
        now = datetime.now()
        entries = [
            ("Sistem", "Inisialisasi", "Memuat data contoh UMKM Kota Pematangsiantar",
             now - timedelta(days=2, hours=3)),
            ("operator", "Menambah UMKM", "Menambahkan data UMKM contoh Kecamatan Siantar Barat",
             now - timedelta(days=1, hours=2)),
            ("admin", "Login", "Masuk ke aplikasi SIPETA",
             now - timedelta(hours=5, minutes=20)),
            ("operator", "Memperbarui UMKM", "Memperbarui koordinat lokasi usaha",
             now - timedelta(hours=2, minutes=10)),
        ]
        for username, aksi, keterangan, waktu in entries:
            self.conn.execute(
                "INSERT INTO log_aktivitas (username, aksi, keterangan, waktu) VALUES (?, ?, ?, ?)",
                (username, aksi, keterangan, waktu.strftime("%Y-%m-%d %H:%M:%S")),
            )

    # ---------------------------------------------------------------- helpers
    def query(self, sql: str, params: Iterable[Any] = ()) -> list[sqlite3.Row]:
        return self.conn.execute(sql, tuple(params)).fetchall()

    def query_one(self, sql: str, params: Iterable[Any] = ()) -> sqlite3.Row | None:
        return self.conn.execute(sql, tuple(params)).fetchone()

    def scalar(self, sql: str, params: Iterable[Any] = ()) -> Any:
        row = self.conn.execute(sql, tuple(params)).fetchone()
        return row[0] if row is not None else None

    def execute(self, sql: str, params: Iterable[Any] = ()) -> int:
        cursor = self.conn.execute(sql, tuple(params))
        self.conn.commit()
        return int(cursor.lastrowid or 0)

    def executemany(self, sql: str, seq: Iterable[Iterable[Any]]) -> None:
        self.conn.executemany(sql, [tuple(item) for item in seq])
        self.conn.commit()

    def backup_to(self, destination: str | Path) -> Path:
        """Salin database ke lokasi lain menggunakan SQLite backup API."""
        dest_path = Path(destination)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_conn = sqlite3.connect(str(dest_path))
        try:
            self.conn.backup(dest_conn)
        finally:
            dest_conn.close()
        return dest_path

    def close(self) -> None:
        try:
            self.conn.close()
        except sqlite3.Error:
            pass
