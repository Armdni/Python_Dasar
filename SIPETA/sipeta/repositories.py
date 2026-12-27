"""Repository layer — seluruh query SQL terisolasi di kelas-kelas ini."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import Any, Optional

from .database import DatabaseManager
from .models import (Kategori, Kecamatan, Kelurahan, LogAktivitas, Umkm, User)

UMKM_SELECT = """
SELECT u.*, k.nama AS kategori_nama, k.warna AS kategori_warna,
       kc.nama AS kecamatan_nama, kl.nama AS kelurahan_nama
FROM umkm u
LEFT JOIN kategori k ON k.id = u.kategori_id
LEFT JOIN kecamatan kc ON kc.id = u.kecamatan_id
LEFT JOIN kelurahan kl ON kl.id = u.kelurahan_id
"""

UMKM_COLUMNS = [
    "nama_usaha", "pemilik", "nik", "no_hp", "kategori_id", "kecamatan_id",
    "kelurahan_id", "alamat", "latitude", "longitude", "skala", "status",
    "tahun_berdiri", "jumlah_karyawan", "omzet", "produk_unggulan", "deskripsi",
]


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class UserRepository:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def get_auth_row(self, username: str) -> Optional[sqlite3.Row]:
        return self.db.query_one("SELECT * FROM users WHERE username = ?", (username,))

    def get_by_id(self, user_id: int) -> Optional[sqlite3.Row]:
        return self.db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))

    def list_all(self) -> list[User]:
        rows = self.db.query("SELECT * FROM users ORDER BY id")
        return [User.from_row(r) for r in rows]

    def username_exists(self, username: str) -> bool:
        return self.db.query_one("SELECT 1 FROM users WHERE username = ?", (username,)) is not None

    def create(self, username: str, nama: str, role: str, password_hash: str) -> int:
        return self.db.execute(
            "INSERT INTO users (username, nama, password_hash, role, aktif, created_at) "
            "VALUES (?, ?, ?, ?, 1, ?)",
            (username, nama, password_hash, role, _now()),
        )

    def update_password(self, user_id: int, password_hash: str) -> None:
        self.db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))

    def set_active(self, user_id: int, aktif: bool) -> None:
        self.db.execute("UPDATE users SET aktif = ? WHERE id = ?", (1 if aktif else 0, user_id))

    def delete(self, user_id: int) -> None:
        self.db.execute("DELETE FROM users WHERE id = ?", (user_id,))

    def count_active_admins(self) -> int:
        return int(self.db.scalar(
            "SELECT COUNT(*) FROM users WHERE role = 'admin' AND aktif = 1"
        ) or 0)


class WilayahRepository:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def list_kecamatan(self) -> list[Kecamatan]:
        rows = self.db.query(
            "SELECT kc.*, (SELECT COUNT(*) FROM umkm u WHERE u.kecamatan_id = kc.id) AS jumlah_umkm "
            "FROM kecamatan kc ORDER BY kc.id"
        )
        return [Kecamatan.from_row(r) for r in rows]

    def get_kecamatan(self, kecamatan_id: int) -> Optional[Kecamatan]:
        row = self.db.query_one("SELECT * FROM kecamatan WHERE id = ?", (kecamatan_id,))
        return Kecamatan.from_row(row) if row else None

    def list_kelurahan(self, kecamatan_id: Optional[int] = None) -> list[Kelurahan]:
        if kecamatan_id:
            rows = self.db.query(
                "SELECT * FROM kelurahan WHERE kecamatan_id = ? ORDER BY nama", (kecamatan_id,)
            )
        else:
            rows = self.db.query("SELECT * FROM kelurahan ORDER BY nama")
        return [Kelurahan.from_row(r) for r in rows]

    def get_kelurahan(self, kelurahan_id: int) -> Optional[Kelurahan]:
        row = self.db.query_one("SELECT * FROM kelurahan WHERE id = ?", (kelurahan_id,))
        return Kelurahan.from_row(row) if row else None

    def count_kelurahan(self) -> int:
        return int(self.db.scalar("SELECT COUNT(*) FROM kelurahan") or 0)


class KategoriRepository:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def list_all(self, with_count: bool = False) -> list[Kategori]:
        if with_count:
            rows = self.db.query(
                "SELECT k.*, (SELECT COUNT(*) FROM umkm u WHERE u.kategori_id = k.id) AS jumlah_umkm "
                "FROM kategori k ORDER BY k.id"
            )
        else:
            rows = self.db.query("SELECT * FROM kategori ORDER BY id")
        return [Kategori.from_row(r) for r in rows]

    def get(self, kategori_id: int) -> Optional[Kategori]:
        row = self.db.query_one("SELECT * FROM kategori WHERE id = ?", (kategori_id,))
        return Kategori.from_row(row) if row else None


class UmkmRepository:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    # ------------------------------------------------------------ filter util
    @staticmethod
    def _build_where(filters: Optional[dict] = None) -> tuple[str, list[Any]]:
        filters = filters or {}
        clauses: list[str] = []
        params: list[Any] = []
        search = str(filters.get("search") or "").strip()
        if search:
            like = f"%{search}%"
            clauses.append(
                "(u.nama_usaha LIKE ? OR u.pemilik LIKE ? OR u.alamat LIKE ? OR u.produk_unggulan LIKE ?)"
            )
            params.extend([like, like, like, like])
        for key, column in (("kecamatan_id", "u.kecamatan_id"),
                            ("kategori_id", "u.kategori_id"),
                            ("skala", "u.skala"),
                            ("status", "u.status")):
            value = filters.get(key)
            if value:
                clauses.append(f"{column} = ?")
                params.append(int(value) if key.endswith("_id") else value)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        return where, params

    # -------------------------------------------------------------------- CRUD
    def list(self, filters: Optional[dict] = None, order: str = "nama",
             limit: Optional[int] = None, offset: int = 0) -> list[Umkm]:
        where, params = self._build_where(filters)
        order_sql = {
            "nama": "u.nama_usaha COLLATE NOCASE ASC, u.id ASC",
            "terbaru": "datetime(u.created_at) DESC, u.id DESC",
            "omzet": "u.omzet DESC, u.nama_usaha COLLATE NOCASE ASC",
            "kecamatan": "kc.nama COLLATE NOCASE ASC, u.nama_usaha COLLATE NOCASE ASC",
        }.get(order, "u.nama_usaha COLLATE NOCASE ASC")
        sql = f"{UMKM_SELECT}{where} ORDER BY {order_sql}"
        query_params = list(params)
        if limit is not None:
            sql += " LIMIT ? OFFSET ?"
            query_params.extend([int(limit), int(offset)])
        rows = self.db.query(sql, query_params)
        return [Umkm.from_row(r) for r in rows]

    def count(self, filters: Optional[dict] = None) -> int:
        where, params = self._build_where(filters)
        return int(self.db.scalar(f"SELECT COUNT(*) FROM umkm u{where}", params) or 0)

    def get(self, umkm_id: int) -> Optional[Umkm]:
        row = self.db.query_one(f"{UMKM_SELECT} WHERE u.id = ?", (umkm_id,))
        return Umkm.from_row(row) if row else None

    def create(self, data: dict[str, Any]) -> int:
        now = _now()
        columns = UMKM_COLUMNS + ["created_at", "updated_at"]
        values = [data.get(col) for col in UMKM_COLUMNS] + [data.get("created_at", now), now]
        placeholders = ", ".join("?" for _ in columns)
        return self.db.execute(
            f"INSERT INTO umkm ({', '.join(columns)}) VALUES ({placeholders})", values
        )

    def update(self, umkm_id: int, data: dict[str, Any]) -> None:
        assignments = ", ".join(f"{col} = ?" for col in UMKM_COLUMNS)
        values = [data.get(col) for col in UMKM_COLUMNS] + [_now(), int(umkm_id)]
        self.db.execute(f"UPDATE umkm SET {assignments}, updated_at = ? WHERE id = ?", values)

    def delete(self, umkm_id: int) -> None:
        self.db.execute("DELETE FROM umkm WHERE id = ?", (umkm_id,))

    # -------------------------------------------------------------- statistik
    def ringkas(self, filters: Optional[dict] = None) -> dict[str, Any]:
        where, params = self._build_where(filters)
        row = self.db.query_one(
            "SELECT COUNT(*) AS total, "
            "COALESCE(SUM(CASE WHEN u.status = 'Aktif' THEN 1 ELSE 0 END), 0) AS aktif, "
            "COALESCE(SUM(u.omzet), 0) AS omzet, "
            "COALESCE(SUM(u.jumlah_karyawan), 0) AS karyawan "
            f"FROM umkm u{where}",
            params,
        )
        return {
            "total": int(row["total"] or 0),
            "aktif": int(row["aktif"] or 0),
            "omzet": float(row["omzet"] or 0),
            "karyawan": int(row["karyawan"] or 0),
        }

    def count_tahun(self, tahun: int, filters: Optional[dict] = None) -> int:
        where, params = self._build_where(filters)
        extra = "date(u.created_at) >= ? AND date(u.created_at) <= ?"
        sql = "SELECT COUNT(*) FROM umkm u"
        if where:
            sql += f"{where} AND {extra}"
        else:
            sql += f" WHERE {extra}"
        params = params + [f"{tahun}-01-01", f"{tahun}-12-31"]
        return int(self.db.scalar(sql, params) or 0)

    def per_kecamatan(self) -> list[dict[str, Any]]:
        rows = self.db.query(
            "SELECT kc.id, kc.nama, COUNT(u.id) AS jumlah "
            "FROM kecamatan kc LEFT JOIN umkm u ON u.kecamatan_id = kc.id "
            "GROUP BY kc.id ORDER BY kc.id"
        )
        return [{"id": int(r["id"]), "nama": r["nama"], "jumlah": int(r["jumlah"])} for r in rows]

    def per_kategori(self, filters: Optional[dict] = None) -> list[dict[str, Any]]:
        where, params = self._build_where(filters)
        join_extra = ""
        if where:
            join_extra = " AND " + where.replace(" WHERE ", "").replace("u.", "u.")
        rows = self.db.query(
            "SELECT k.id, k.nama, k.warna, COUNT(u.id) AS jumlah "
            "FROM kategori k LEFT JOIN umkm u ON u.kategori_id = k.id"
            f"{join_extra} GROUP BY k.id ORDER BY jumlah DESC, k.nama",
            params,
        )
        return [
            {"id": int(r["id"]), "nama": r["nama"], "warna": r["warna"],
             "jumlah": int(r["jumlah"])}
            for r in rows
        ]

    def per_skala(self, filters: Optional[dict] = None) -> dict[str, int]:
        where, params = self._build_where(filters)
        rows = self.db.query(
            f"SELECT u.skala, COUNT(*) AS n FROM umkm u{where} GROUP BY u.skala", params
        )
        result = {"Mikro": 0, "Kecil": 0, "Menengah": 0}
        for row in rows:
            if row["skala"] in result:
                result[row["skala"]] = int(row["n"])
        return result

    def per_status(self, filters: Optional[dict] = None) -> dict[str, int]:
        where, params = self._build_where(filters)
        rows = self.db.query(
            f"SELECT u.status, COUNT(*) AS n FROM umkm u{where} GROUP BY u.status", params
        )
        result = {"Aktif": 0, "Nonaktif": 0}
        for row in rows:
            if row["status"] in result:
                result[row["status"]] = int(row["n"])
        return result

    def tren_tahunan(self, filters: Optional[dict] = None) -> dict[int, int]:
        where, params = self._build_where(filters)
        rows = self.db.query(
            "SELECT CAST(strftime('%Y', u.created_at) AS INTEGER) AS tahun, COUNT(*) AS n "
            f"FROM umkm u{where} GROUP BY tahun",
            params,
        )
        return {int(r["tahun"]): int(r["n"]) for r in rows if r["tahun"] is not None}

    def tren_bulanan(self, jumlah_bulan: int = 8, filters: Optional[dict] = None) -> list[int]:
        today = date.today()
        months: list[tuple[int, int]] = []
        for i in range(jumlah_bulan - 1, -1, -1):
            total = today.year * 12 + (today.month - 1) - i
            months.append((total // 12, total % 12 + 1))
        start = f"{months[0][0]}-{months[0][1]:02d}-01"
        where, params = self._build_where(filters)
        condition = "date(u.created_at) >= ?"
        sql = ("SELECT strftime('%Y-%m', u.created_at) AS ym, COUNT(*) AS n FROM umkm u")
        if where:
            sql += f"{where} AND {condition} GROUP BY ym"
        else:
            sql += f" WHERE {condition} GROUP BY ym"
        rows = self.db.query(sql, params + [start])
        counts = {r["ym"]: int(r["n"]) for r in rows}
        return [counts.get(f"{y}-{m:02d}", 0) for y, m in months]

    def rekap_per_kecamatan(self, kecamatan_id: Optional[int] = None,
                            kategori_id: Optional[int] = None) -> list[dict[str, Any]]:
        join_extra = ""
        join_params: list[Any] = []
        if kategori_id:
            join_extra += " AND u.kategori_id = ?"
            join_params.append(int(kategori_id))
        sql = (
            "SELECT kc.id, kc.nama, COUNT(u.id) AS total, "
            "COALESCE(SUM(CASE WHEN u.status = 'Aktif' THEN 1 ELSE 0 END), 0) AS aktif, "
            "COALESCE(SUM(CASE WHEN u.skala = 'Mikro' THEN 1 ELSE 0 END), 0) AS mikro, "
            "COALESCE(SUM(CASE WHEN u.skala = 'Kecil' THEN 1 ELSE 0 END), 0) AS kecil, "
            "COALESCE(SUM(CASE WHEN u.skala = 'Menengah' THEN 1 ELSE 0 END), 0) AS menengah, "
            "COALESCE(SUM(u.omzet), 0) AS omzet, "
            "COALESCE(SUM(u.jumlah_karyawan), 0) AS karyawan "
            "FROM kecamatan kc LEFT JOIN umkm u ON u.kecamatan_id = kc.id"
            f"{join_extra}"
        )
        params = list(join_params)
        if kecamatan_id:
            sql += " WHERE kc.id = ?"
            params.append(int(kecamatan_id))
        sql += " GROUP BY kc.id ORDER BY kc.id"
        rows = self.db.query(sql, params)
        return [
            {
                "id": int(r["id"]), "nama": r["nama"], "total": int(r["total"]),
                "aktif": int(r["aktif"]), "mikro": int(r["mikro"]),
                "kecil": int(r["kecil"]), "menengah": int(r["menengah"]),
                "omzet": float(r["omzet"]), "karyawan": int(r["karyawan"]),
            }
            for r in rows
        ]

    def rekap_per_kategori(self, kecamatan_id: Optional[int] = None) -> list[dict[str, Any]]:
        join_extra = ""
        params: list[Any] = []
        if kecamatan_id:
            join_extra = " AND u.kecamatan_id = ?"
            params.append(int(kecamatan_id))
        rows = self.db.query(
            "SELECT k.id, k.nama, k.warna, COUNT(u.id) AS total, "
            "COALESCE(SUM(CASE WHEN u.status = 'Aktif' THEN 1 ELSE 0 END), 0) AS aktif, "
            "COALESCE(SUM(u.omzet), 0) AS omzet "
            "FROM kategori k LEFT JOIN umkm u ON u.kategori_id = k.id"
            f"{join_extra} GROUP BY k.id ORDER BY total DESC, k.nama",
            params,
        )
        return [
            {"id": int(r["id"]), "nama": r["nama"], "warna": r["warna"],
             "total": int(r["total"]), "aktif": int(r["aktif"]),
             "omzet": float(r["omzet"])}
            for r in rows
        ]


class LogRepository:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def add(self, username: str, aksi: str, keterangan: str = "",
            user_id: Optional[int] = None) -> None:
        self.db.execute(
            "INSERT INTO log_aktivitas (user_id, username, aksi, keterangan, waktu) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, username or "Sistem", aksi, keterangan, _now()),
        )

    def recent(self, limit: int = 6) -> list[LogAktivitas]:
        rows = self.db.query(
            "SELECT * FROM log_aktivitas ORDER BY datetime(waktu) DESC, id DESC LIMIT ?",
            (int(limit),),
        )
        return [LogAktivitas.from_row(r) for r in rows]

    def count(self) -> int:
        return int(self.db.scalar("SELECT COUNT(*) FROM log_aktivitas") or 0)


class PengaturanRepository:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def get_all(self) -> dict[str, str]:
        rows = self.db.query("SELECT key, value FROM pengaturan")
        return {str(r["key"]): str(r["value"] or "") for r in rows}

    def get(self, key: str, default: str = "") -> str:
        row = self.db.query_one("SELECT value FROM pengaturan WHERE key = ?", (key,))
        return str(row["value"]) if row and row["value"] is not None else default

    def set(self, key: str, value: str) -> None:
        self.db.execute(
            "INSERT INTO pengaturan (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )

    def set_many(self, values: dict[str, str]) -> None:
        for key, value in values.items():
            self.set(key, value)
