"""Implementasi Repository Pattern dengan abstraksi BaseRepository (ABC)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Generic, List, Optional, TypeVar

import config
from database.connection import DatabaseManager
from models.activity_log import ActivityLog
from models.base import BaseEntity
from models.kategori import KategoriUsaha
from models.umkm import UMKM
from models.user import User
from models.wilayah import Kecamatan

T = TypeVar("T", bound=BaseEntity)


class BaseRepository(ABC, Generic[T]):
    """Kelas induk abstrak repository untuk menyeragamkan operasi CRUD."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    @abstractmethod
    def get_all(self) -> List[T]:
        """Ambil seluruh entitas."""

    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Ambil satu entitas berdasarkan ID."""

    @abstractmethod
    def create(self, entity: T) -> T:
        """Simpan entitas baru ke database."""

    @abstractmethod
    def update(self, entity: T) -> T:
        """Perbarui entitas yang sudah ada."""

    @abstractmethod
    def delete(self, entity_id: int) -> bool:
        """Hapus entitas berdasarkan ID."""


class KategoriRepository(BaseRepository[KategoriUsaha]):
    """Repository CRUD untuk KategoriUsaha."""

    def get_all(self) -> List[KategoriUsaha]:
        conn = self._db.get_connection()
        rows = conn.execute("SELECT * FROM kategori ORDER BY nama ASC").fetchall()
        return [KategoriUsaha.from_row(r) for r in rows]

    def get_by_id(self, entity_id: int) -> Optional[KategoriUsaha]:
        conn = self._db.get_connection()
        row = conn.execute("SELECT * FROM kategori WHERE id = ?", (entity_id,)).fetchone()
        return KategoriUsaha.from_row(row) if row else None

    def get_by_name(self, nama: str) -> Optional[KategoriUsaha]:
        conn = self._db.get_connection()
        row = conn.execute(
            "SELECT * FROM kategori WHERE LOWER(nama) = LOWER(?)",
            (nama.strip(),),
        ).fetchone()
        return KategoriUsaha.from_row(row) if row else None

    def count_usage(self, kategori_id: int) -> int:
        conn = self._db.get_connection()
        row = conn.execute(
            "SELECT COUNT(*) AS total FROM umkm WHERE kategori_id = ?",
            (kategori_id,),
        ).fetchone()
        return int(row["total"]) if row else 0

    def create(self, entity: KategoriUsaha) -> KategoriUsaha:
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute(
                """
                INSERT INTO kategori (nama, warna_marker, ikon, deskripsi, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    entity.nama,
                    entity.warna_marker,
                    entity.ikon,
                    entity.deskripsi,
                    entity.created_at,
                    entity.updated_at,
                ),
            )
            entity.id = int(cur.lastrowid)
        return entity

    def update(self, entity: KategoriUsaha) -> KategoriUsaha:
        if entity.id is None:
            raise ValueError("ID kategori wajib ada untuk pembaruan.")
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        entity.touch()
        conn = self._db.get_connection()
        with conn:
            conn.execute(
                """
                UPDATE kategori
                SET nama = ?, warna_marker = ?, ikon = ?, deskripsi = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    entity.nama,
                    entity.warna_marker,
                    entity.ikon,
                    entity.deskripsi,
                    entity.updated_at,
                    entity.id,
                ),
            )
        return entity

    def delete(self, entity_id: int) -> bool:
        if self.count_usage(entity_id) > 0:
            raise ValueError("Kategori tidak dapat dihapus karena masih digunakan oleh data UMKM.")
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute("DELETE FROM kategori WHERE id = ?", (entity_id,))
        return cur.rowcount > 0


class WilayahRepository(BaseRepository[Kecamatan]):
    """Repository CRUD untuk Kecamatan."""

    def get_all(self) -> List[Kecamatan]:
        conn = self._db.get_connection()
        rows = conn.execute("SELECT * FROM kecamatan ORDER BY nama ASC").fetchall()
        return [Kecamatan.from_row(r) for r in rows]

    def get_by_id(self, entity_id: int) -> Optional[Kecamatan]:
        conn = self._db.get_connection()
        row = conn.execute("SELECT * FROM kecamatan WHERE id = ?", (entity_id,)).fetchone()
        return Kecamatan.from_row(row) if row else None

    def get_by_name(self, nama: str) -> Optional[Kecamatan]:
        conn = self._db.get_connection()
        row = conn.execute(
            "SELECT * FROM kecamatan WHERE LOWER(nama) = LOWER(?)",
            (nama.strip(),),
        ).fetchone()
        return Kecamatan.from_row(row) if row else None

    def count_usage(self, kecamatan_id: int) -> int:
        conn = self._db.get_connection()
        row = conn.execute(
            "SELECT COUNT(*) AS total FROM umkm WHERE kecamatan_id = ?",
            (kecamatan_id,),
        ).fetchone()
        return int(row["total"]) if row else 0

    def create(self, entity: Kecamatan) -> Kecamatan:
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute(
                """
                INSERT INTO kecamatan (nama, kode_pos, jumlah_kelurahan, center_lat, center_lng, luas_km2, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entity.nama,
                    entity.kode_pos,
                    entity.jumlah_kelurahan,
                    entity.center_lat,
                    entity.center_lng,
                    entity.luas_km2,
                    entity.created_at,
                    entity.updated_at,
                ),
            )
            entity.id = int(cur.lastrowid)
        return entity

    def update(self, entity: Kecamatan) -> Kecamatan:
        if entity.id is None:
            raise ValueError("ID kecamatan wajib ada untuk pembaruan.")
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        entity.touch()
        conn = self._db.get_connection()
        with conn:
            conn.execute(
                """
                UPDATE kecamatan
                SET nama = ?, kode_pos = ?, jumlah_kelurahan = ?, center_lat = ?, center_lng = ?, luas_km2 = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    entity.nama,
                    entity.kode_pos,
                    entity.jumlah_kelurahan,
                    entity.center_lat,
                    entity.center_lng,
                    entity.luas_km2,
                    entity.updated_at,
                    entity.id,
                ),
            )
        return entity

    def delete(self, entity_id: int) -> bool:
        if self.count_usage(entity_id) > 0:
            raise ValueError("Kecamatan tidak dapat dihapus karena masih memiliki data UMKM.")
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute("DELETE FROM kecamatan WHERE id = ?", (entity_id,))
        return cur.rowcount > 0


class UMKMRepository(BaseRepository[UMKM]):
    """Repository CRUD dan query filter multi-kriteria untuk UMKM."""

    _BASE_SELECT = """
        SELECT u.*,
               k.nama AS kategori_nama,
               k.warna_marker AS kategori_warna,
               w.nama AS kecamatan_nama
        FROM umkm u
        JOIN kategori k ON k.id = u.kategori_id
        JOIN kecamatan w ON w.id = u.kecamatan_id
    """

    def get_all(self) -> List[UMKM]:
        return self.search()

    def search(
        self,
        keyword: str = "",
        kategori_id: Optional[int] = None,
        kecamatan_id: Optional[int] = None,
        skala_usaha: Optional[str] = None,
        status: Optional[str] = None,
        kategori_ids: Optional[List[int]] = None,
        order_by: str = "u.id DESC",
        limit: Optional[int] = None,
    ) -> List[UMKM]:
        clauses: List[str] = []
        params: List[object] = []

        if keyword.strip():
            kw = f"%{keyword.strip()}%"
            clauses.append(
                "(u.nama_usaha LIKE ? OR u.nama_pemilik LIKE ? OR u.kode LIKE ? OR u.alamat LIKE ? OR u.kelurahan LIKE ?)"
            )
            params.extend([kw, kw, kw, kw, kw])

        if kategori_id:
            clauses.append("u.kategori_id = ?")
            params.append(int(kategori_id))

        if kategori_ids is not None:
            if len(kategori_ids) == 0:
                return []
            placeholders = ",".join("?" for _ in kategori_ids)
            clauses.append(f"u.kategori_id IN ({placeholders})")
            params.extend(int(i) for i in kategori_ids)

        if kecamatan_id:
            clauses.append("u.kecamatan_id = ?")
            params.append(int(kecamatan_id))

        if skala_usaha and skala_usaha in config.SKALA_USAHA_LIST:
            clauses.append("u.skala_usaha = ?")
            params.append(skala_usaha)

        if status and status in config.STATUS_USAHA_LIST:
            clauses.append("u.status = ?")
            params.append(status)

        allowed_orders = {
            "u.id DESC",
            "u.id ASC",
            "u.nama_usaha ASC",
            "u.omzet_bulanan DESC",
            "u.created_at DESC",
            "u.tanggal_input DESC",
        }
        safe_order = order_by if order_by in allowed_orders else "u.id DESC"

        sql = self._BASE_SELECT
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += f" ORDER BY {safe_order}"
        if limit and limit > 0:
            sql += f" LIMIT {int(limit)}"

        conn = self._db.get_connection()
        rows = conn.execute(sql, params).fetchall()
        return [UMKM.from_row(r) for r in rows]

    def get_by_id(self, entity_id: int) -> Optional[UMKM]:
        conn = self._db.get_connection()
        row = conn.execute(self._BASE_SELECT + " WHERE u.id = ?", (entity_id,)).fetchone()
        return UMKM.from_row(row) if row else None

    def get_by_kode(self, kode: str) -> Optional[UMKM]:
        conn = self._db.get_connection()
        row = conn.execute(
            self._BASE_SELECT + " WHERE UPPER(u.kode) = UPPER(?)",
            (kode.strip(),),
        ).fetchone()
        return UMKM.from_row(row) if row else None

    def generate_next_kode(self) -> str:
        """Hasilkan kode UMKM otomatis berikutnya, contoh: PS-043."""
        conn = self._db.get_connection()
        rows = conn.execute("SELECT kode FROM umkm WHERE kode LIKE 'PS-%'").fetchall()
        max_num = 0
        for r in rows:
            suffix = str(r["kode"]).split("-")[-1]
            if suffix.isdigit():
                max_num = max(max_num, int(suffix))
        return f"PS-{max_num + 1:03d}"

    def create(self, entity: UMKM) -> UMKM:
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute(
                """
                INSERT INTO umkm (
                    kode, nama_usaha, nama_pemilik, kategori_id, kecamatan_id,
                    skala_usaha, alamat, kelurahan, no_hp, jam_operasional,
                    status, latitude, longitude, omzet_bulanan, jumlah_karyawan,
                    tahun_berdiri, nib, deskripsi, foto_path, tanggal_input,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entity.kode,
                    entity.nama_usaha,
                    entity.nama_pemilik,
                    entity.kategori_id,
                    entity.kecamatan_id,
                    entity.skala_usaha,
                    entity.alamat,
                    entity.kelurahan,
                    entity.no_hp,
                    entity.jam_operasional,
                    entity.status,
                    entity.latitude,
                    entity.longitude,
                    entity.omzet_bulanan,
                    entity.jumlah_karyawan,
                    entity.tahun_berdiri,
                    entity.nib,
                    entity.deskripsi,
                    entity.foto_path,
                    entity.tanggal_input,
                    entity.created_at,
                    entity.updated_at,
                ),
            )
            entity.id = int(cur.lastrowid)
        return self.get_by_id(entity.id) or entity

    def update(self, entity: UMKM) -> UMKM:
        if entity.id is None:
            raise ValueError("ID UMKM wajib ada untuk pembaruan.")
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        entity.touch()
        conn = self._db.get_connection()
        with conn:
            conn.execute(
                """
                UPDATE umkm SET
                    kode = ?, nama_usaha = ?, nama_pemilik = ?, kategori_id = ?, kecamatan_id = ?,
                    skala_usaha = ?, alamat = ?, kelurahan = ?, no_hp = ?, jam_operasional = ?,
                    status = ?, latitude = ?, longitude = ?, omzet_bulanan = ?, jumlah_karyawan = ?,
                    tahun_berdiri = ?, nib = ?, deskripsi = ?, foto_path = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    entity.kode,
                    entity.nama_usaha,
                    entity.nama_pemilik,
                    entity.kategori_id,
                    entity.kecamatan_id,
                    entity.skala_usaha,
                    entity.alamat,
                    entity.kelurahan,
                    entity.no_hp,
                    entity.jam_operasional,
                    entity.status,
                    entity.latitude,
                    entity.longitude,
                    entity.omzet_bulanan,
                    entity.jumlah_karyawan,
                    entity.tahun_berdiri,
                    entity.nib,
                    entity.deskripsi,
                    entity.foto_path,
                    entity.updated_at,
                    entity.id,
                ),
            )
        return self.get_by_id(entity.id) or entity

    def delete(self, entity_id: int) -> bool:
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute("DELETE FROM umkm WHERE id = ?", (entity_id,))
        return cur.rowcount > 0

    def count_all(self) -> int:
        conn = self._db.get_connection()
        row = conn.execute("SELECT COUNT(*) AS total FROM umkm").fetchone()
        return int(row["total"]) if row else 0


class UserRepository(BaseRepository[User]):
    """Repository CRUD untuk manajemen pengguna."""

    def get_all(self) -> List[User]:
        conn = self._db.get_connection()
        rows = conn.execute("SELECT * FROM users ORDER BY id ASC").fetchall()
        return [User.from_row(r) for r in rows]

    def get_by_id(self, entity_id: int) -> Optional[User]:
        conn = self._db.get_connection()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (entity_id,)).fetchone()
        return User.from_row(row) if row else None

    def get_by_username(self, username: str) -> Optional[User]:
        conn = self._db.get_connection()
        row = conn.execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?)",
            (username.strip(),),
        ).fetchone()
        return User.from_row(row) if row else None

    def create(self, entity: User) -> User:
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        if not entity.password_hash:
            raise ValueError("Password pengguna wajib diisi.")
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute(
                """
                INSERT INTO users (username, nama_lengkap, role, password_hash, email, aktif, last_login, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entity.username,
                    entity.nama_lengkap,
                    entity.role.value,
                    entity.password_hash,
                    entity.email,
                    1 if entity.aktif else 0,
                    entity.last_login,
                    entity.created_at,
                    entity.updated_at,
                ),
            )
            entity.id = int(cur.lastrowid)
        return entity

    def update(self, entity: User) -> User:
        if entity.id is None:
            raise ValueError("ID pengguna wajib ada.")
        errors = entity.validate()
        if errors:
            raise ValueError("\n".join(errors))
        entity.touch()
        conn = self._db.get_connection()
        with conn:
            conn.execute(
                """
                UPDATE users
                SET username = ?, nama_lengkap = ?, role = ?, password_hash = ?, email = ?, aktif = ?, last_login = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    entity.username,
                    entity.nama_lengkap,
                    entity.role.value,
                    entity.password_hash,
                    entity.email,
                    1 if entity.aktif else 0,
                    entity.last_login,
                    entity.updated_at,
                    entity.id,
                ),
            )
        return entity

    def update_last_login(self, user_id: int) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self._db.get_connection()
        with conn:
            conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_id))

    def delete(self, entity_id: int) -> bool:
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute("DELETE FROM users WHERE id = ?", (entity_id,))
        return cur.rowcount > 0


class ActivityLogRepository(BaseRepository[ActivityLog]):
    """Repository untuk pencatatan & pembacaan audit trail."""

    def get_all(self, limit: int = 300) -> List[ActivityLog]:
        conn = self._db.get_connection()
        rows = conn.execute(
            "SELECT * FROM activity_logs ORDER BY id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
        return [ActivityLog.from_row(r) for r in rows]

    def search(self, keyword: str = "", aksi: str = "", limit: int = 300) -> List[ActivityLog]:
        clauses: List[str] = []
        params: List[object] = []
        if keyword.strip():
            kw = f"%{keyword.strip()}%"
            clauses.append("(username LIKE ? OR modul LIKE ? OR keterangan LIKE ?)")
            params.extend([kw, kw, kw])
        if aksi.strip() and aksi != "Semua":
            clauses.append("aksi = ?")
            params.append(aksi.strip().upper())
        sql = "SELECT * FROM activity_logs"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY id DESC LIMIT ?"
        params.append(int(limit))
        conn = self._db.get_connection()
        rows = conn.execute(sql, params).fetchall()
        return [ActivityLog.from_row(r) for r in rows]

    def get_by_id(self, entity_id: int) -> Optional[ActivityLog]:
        conn = self._db.get_connection()
        row = conn.execute("SELECT * FROM activity_logs WHERE id = ?", (entity_id,)).fetchone()
        return ActivityLog.from_row(row) if row else None

    def create(self, entity: ActivityLog) -> ActivityLog:
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute(
                """
                INSERT INTO activity_logs (username, aksi, modul, keterangan, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (entity.username, entity.aksi, entity.modul, entity.keterangan, entity.created_at),
            )
            entity.id = int(cur.lastrowid)
        return entity

    def update(self, entity: ActivityLog) -> ActivityLog:
        raise NotImplementedError("Log aktivitas bersifat immutable (tidak dapat diubah).")

    def delete(self, entity_id: int) -> bool:
        conn = self._db.get_connection()
        with conn:
            cur = conn.execute("DELETE FROM activity_logs WHERE id = ?", (entity_id,))
        return cur.rowcount > 0

    def clear_all(self) -> None:
        conn = self._db.get_connection()
        with conn:
            conn.execute("DELETE FROM activity_logs")


class SettingsRepository:
    """Repository key-value sederhana untuk menyimpan preferensi aplikasi."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get(self, key: str, default: str = "") -> str:
        conn = self._db.get_connection()
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return str(row["value"]) if row else default

    def set(self, key: str, value: str) -> None:
        conn = self._db.get_connection()
        with conn:
            conn.execute(
                """
                INSERT INTO settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, str(value)),
            )

    def get_all(self) -> Dict[str, str]:
        conn = self._db.get_connection()
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        return {str(r["key"]): str(r["value"]) for r in rows}
