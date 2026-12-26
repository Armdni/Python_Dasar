"""Model Pengguna dengan penerapan Abstraction, Inheritance, dan Polymorphism."""
from __future__ import annotations

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from .base import Entitas


class Pengguna(Entitas):
    """Kelas induk abstrak untuk seluruh akun pengguna LuluCraft."""

    def __init__(
        self,
        username: str,
        nama_lengkap: str,
        password_hash: str,
        peran: str,
        aktif: bool = True,
        user_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=user_id, created_at=created_at)
        self._username = ""
        self._nama_lengkap = ""
        self._password_hash = password_hash
        self._peran = peran
        self._aktif = bool(aktif)
        self.username = username
        self.nama_lengkap = nama_lengkap

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, value: str) -> None:
        cleaned = str(value or "").strip().lower()
        if len(cleaned) < 3:
            raise ValueError("Username minimal terdiri dari 3 karakter.")
        if " " in cleaned:
            raise ValueError("Username tidak boleh mengandung spasi.")
        self._username = cleaned

    @property
    def nama_lengkap(self) -> str:
        return self._nama_lengkap

    @nama_lengkap.setter
    def nama_lengkap(self, value: str) -> None:
        cleaned = str(value or "").strip()
        if not cleaned:
            raise ValueError("Nama lengkap wajib diisi.")
        self._nama_lengkap = cleaned

    @property
    def password_hash(self) -> str:
        return self._password_hash

    @password_hash.setter
    def password_hash(self, value: str) -> None:
        if not value:
            raise ValueError("Password hash tidak boleh kosong.")
        self._password_hash = value

    @property
    def peran(self) -> str:
        return self._peran

    @property
    def aktif(self) -> bool:
        return self._aktif

    @aktif.setter
    def aktif(self, value: bool) -> None:
        self._aktif = bool(value)

    @abstractmethod
    def hak_akses(self) -> List[str]:
        """Daftar nama menu/halaman yang boleh diakses peran ini (Polymorphism)."""

    @abstractmethod
    def boleh_kelola_sistem(self) -> bool:
        """Menentukan apakah peran boleh mengelola user, hapus data, atau pengaturan toko."""

    def label_peran(self) -> str:
        return "Pemilik / Admin" if self._peran == "admin" else "Kasir / Staf"

    def validasi(self) -> None:
        if not self._username or len(self._username) < 3:
            raise ValueError("Username tidak valid.")
        if not self._nama_lengkap:
            raise ValueError("Nama lengkap tidak valid.")
        if not self._password_hash:
            raise ValueError("Password belum diatur.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "username": self._username,
            "nama_lengkap": self._nama_lengkap,
            "password_hash": self._password_hash,
            "peran": self._peran,
            "aktif": 1 if self._aktif else 0,
            "created_at": self._created_at,
        }


class Admin(Pengguna):
    """Peran Pemilik/Admin dengan akses penuh terhadap seluruh modul LuluCraft."""

    def __init__(
        self,
        username: str,
        nama_lengkap: str,
        password_hash: str,
        aktif: bool = True,
        user_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(username, nama_lengkap, password_hash, "admin", aktif, user_id, created_at)

    def hak_akses(self) -> List[str]:
        return [
            "dashboard", "catalog", "pos", "custom_orders",
            "inventory", "hpp", "customers", "reports", "settings",
        ]

    def boleh_kelola_sistem(self) -> bool:
        return True


class Kasir(Pengguna):
    """Peran Kasir/Staf fokus pada penjualan, pesanan custom, katalog, dan pelanggan."""

    def __init__(
        self,
        username: str,
        nama_lengkap: str,
        password_hash: str,
        aktif: bool = True,
        user_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(username, nama_lengkap, password_hash, "kasir", aktif, user_id, created_at)

    def hak_akses(self) -> List[str]:
        return ["dashboard", "catalog", "pos", "custom_orders", "inventory", "customers"]

    def boleh_kelola_sistem(self) -> bool:
        return False


def buat_pengguna(row: Dict[str, Any]) -> Pengguna:
    """Factory method yang menginstansiasi subclass Pengguna sesuai peran."""
    peran = str(row.get("peran", "kasir")).lower()
    cls = Admin if peran == "admin" else Kasir
    return cls(
        username=row["username"],
        nama_lengkap=row["nama_lengkap"],
        password_hash=row["password_hash"],
        aktif=bool(row.get("aktif", 1)),
        user_id=row.get("id"),
        created_at=row.get("created_at"),
    )
