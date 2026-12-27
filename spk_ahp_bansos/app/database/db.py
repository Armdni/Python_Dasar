"""Lapisan database SQLite (Data Access Layer)."""

import json
import sqlite3

from app.config import SPESIFIKASI_KRITERIA


class Database:
    """Mengelola koneksi dan operasi dasar SQLite aplikasi."""

    def __init__(self, path):
        self._path = str(path)
        self._conn = sqlite3.connect(self._path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._buat_tabel()
        self._seed_kriteria()

    # ------------------------------------------------------------- skema
    def _buat_tabel(self):
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS kriteria (
                    key        TEXT PRIMARY KEY,
                    nama       TEXT NOT NULL,
                    tipe       TEXT NOT NULL DEFAULT 'Benefit',
                    bobot      REAL NOT NULL DEFAULT 0.1,
                    deskripsi  TEXT NOT NULL DEFAULT '',
                    urutan     INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS alternatif (
                    id    INTEGER PRIMARY KEY AUTOINCREMENT,
                    nik   TEXT NOT NULL UNIQUE,
                    nama  TEXT NOT NULL,
                    data  TEXT NOT NULL DEFAULT '{}'
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pengaturan (
                    key    TEXT PRIMARY KEY,
                    value  TEXT NOT NULL
                )
                """
            )

    def _seed_kriteria(self):
        jumlah = len(SPESIFIKASI_KRITERIA)
        bobot_awal = round(1.0 / jumlah, 4)
        with self._conn:
            for urutan, spek in enumerate(SPESIFIKASI_KRITERIA):
                self._conn.execute(
                    "INSERT OR IGNORE INTO kriteria (key, nama, tipe, bobot, deskripsi, urutan)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    (spek["key"], spek["nama"], spek["tipe"], bobot_awal,
                     spek["deskripsi"], urutan),
                )

    # ---------------------------------------------------------- kriteria
    def ambil_kriteria(self) -> list:
        baris = self._conn.execute("SELECT * FROM kriteria ORDER BY urutan").fetchall()
        return [dict(r) for r in baris]

    def simpan_kriteria(self, kriteria):
        with self._conn:
            self._conn.execute(
                "UPDATE kriteria SET nama = ?, tipe = ?, bobot = ?, deskripsi = ? WHERE key = ?",
                (kriteria.nama, kriteria.tipe, kriteria.bobot, kriteria.deskripsi, kriteria.key),
            )

    def simpan_semua_bobot(self, bobot: dict):
        with self._conn:
            for key, nilai in bobot.items():
                self._conn.execute("UPDATE kriteria SET bobot = ? WHERE key = ?", (float(nilai), key))

    # --------------------------------------------------------- alternatif
    def ambil_alternatif(self) -> list:
        baris = self._conn.execute("SELECT * FROM alternatif ORDER BY id").fetchall()
        hasil = []
        for r in baris:
            try:
                data = json.loads(r["data"])
            except (json.JSONDecodeError, TypeError):
                data = {}
            hasil.append({"id": r["id"], "nik": r["nik"], "nama": r["nama"], "data": data})
        return hasil

    def tambah_alternatif(self, nik: str, nama: str, data: dict) -> int:
        with self._conn:
            kursor = self._conn.execute(
                "INSERT INTO alternatif (nik, nama, data) VALUES (?, ?, ?)",
                (nik, nama, json.dumps(data, ensure_ascii=False)),
            )
            return int(kursor.lastrowid)

    def ubah_alternatif(self, id_alt: int, nik: str, nama: str, data: dict):
        with self._conn:
            self._conn.execute(
                "UPDATE alternatif SET nik = ?, nama = ?, data = ? WHERE id = ?",
                (nik, nama, json.dumps(data, ensure_ascii=False), id_alt),
            )

    def hapus_alternatif(self, id_alt: int):
        with self._conn:
            self._conn.execute("DELETE FROM alternatif WHERE id = ?", (id_alt,))

    def hapus_semua_alternatif(self):
        with self._conn:
            self._conn.execute("DELETE FROM alternatif")

    def nik_sudah_ada(self, nik: str, abaikan_id: int | None = None) -> bool:
        if abaikan_id is None:
            baris = self._conn.execute("SELECT 1 FROM alternatif WHERE nik = ?", (nik,)).fetchone()
        else:
            baris = self._conn.execute(
                "SELECT 1 FROM alternatif WHERE nik = ? AND id <> ?", (nik, abaikan_id)
            ).fetchone()
        return baris is not None

    # --------------------------------------------------------- pengaturan
    def ambil_pengaturan(self, key: str, default=None):
        baris = self._conn.execute("SELECT value FROM pengaturan WHERE key = ?", (key,)).fetchone()
        return baris["value"] if baris else default

    def simpan_pengaturan(self, key: str, value: str):
        with self._conn:
            self._conn.execute(
                "INSERT INTO pengaturan (key, value) VALUES (?, ?)"
                " ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, str(value)),
            )

    def hapus_pengaturan(self, key: str):
        with self._conn:
            self._conn.execute("DELETE FROM pengaturan WHERE key = ?", (key,))

    # -------------------------------------------------------------- utilitas
    def tutup(self):
        try:
            self._conn.close()
        except sqlite3.Error:
            pass

    def lokasi(self) -> str:
        return self._path
