"""Model entitas User dan Enum Role untuk manajemen hak akses (RBAC)."""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional, Set

from models.base import BaseEntity


class Role(str, Enum):
    """Peran pengguna dalam sistem."""

    ADMIN = "Admin"
    SURVEYOR = "Surveyor"
    PIMPINAN = "Pimpinan"

    @property
    def badge_color(self) -> str:
        return {
            Role.ADMIN: "#EF4444",
            Role.SURVEYOR: "#0EA5E9",
            Role.PIMPINAN: "#8B5CF6",
        }[self]


# Matriks hak akses berdasarkan Role
ROLE_PERMISSIONS: Dict[Role, Set[str]] = {
    Role.ADMIN: {
        "dashboard:view",
        "umkm:view",
        "umkm:create",
        "umkm:edit",
        "umkm:delete",
        "map:view",
        "master:view",
        "master:edit",
        "report:view",
        "report:export",
        "report:import",
        "users:manage",
        "logs:view",
        "settings:manage",
        "backup:manage",
    },
    Role.SURVEYOR: {
        "dashboard:view",
        "umkm:view",
        "umkm:create",
        "umkm:edit",
        "map:view",
        "master:view",
        "report:view",
        "report:export",
        "report:import",
    },
    Role.PIMPINAN: {
        "dashboard:view",
        "umkm:view",
        "map:view",
        "master:view",
        "report:view",
        "report:export",
        "logs:view",
    },
}


class User(BaseEntity):
    """Entitas pengguna aplikasi dengan enkapsulasi password hash."""

    def __init__(
        self,
        username: str,
        nama_lengkap: str,
        role: Role | str = Role.SURVEYOR,
        password_hash: str = "",
        email: str = "",
        aktif: bool = True,
        last_login: Optional[str] = None,
        entity_id: Optional[int] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=entity_id, created_at=created_at, updated_at=updated_at)
        self._username: str = (username or "").strip().lower()
        self.nama_lengkap: str = (nama_lengkap or "").strip()
        self.role: Role = role if isinstance(role, Role) else Role(role)
        self._password_hash: str = password_hash
        self.email: str = (email or "").strip()
        self.aktif: bool = bool(aktif)
        self.last_login: Optional[str] = last_login

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, value: str) -> None:
        self._username = (value or "").strip().lower()

    @property
    def password_hash(self) -> str:
        """Akses baca saja terhadap password hash."""
        return self._password_hash

    def set_password_hash(self, new_hash: str) -> None:
        if not new_hash:
            raise ValueError("Password hash tidak boleh kosong.")
        self._password_hash = new_hash

    def has_permission(self, permission: str) -> bool:
        """Periksa apakah role pengguna memiliki izin tertentu."""
        return permission in ROLE_PERMISSIONS.get(self.role, set())

    def validate(self) -> List[str]:
        errors: List[str] = []
        if len(self._username) < 3 or " " in self._username:
            errors.append("Username minimal 3 karakter tanpa spasi.")
        if len(self.nama_lengkap) < 2:
            errors.append("Nama lengkap minimal 2 karakter.")
        if self.email and "@" not in self.email:
            errors.append("Format email tidak valid.")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "username": self._username,
            "nama_lengkap": self.nama_lengkap,
            "role": self.role.value,
            "email": self.email,
            "aktif": self.aktif,
            "last_login": self.last_login,
            "created_at": self._created_at,
            "updated_at": self._updated_at,
        }

    def display_summary(self) -> str:
        return f"{self.nama_lengkap} (@{self._username}) - {self.role.value}"

    @classmethod
    def from_row(cls, row: Any) -> "User":
        return cls(
            entity_id=row["id"],
            username=row["username"],
            nama_lengkap=row["nama_lengkap"],
            role=Role(row["role"]),
            password_hash=row["password_hash"],
            email=row["email"] or "",
            aktif=bool(row["aktif"]),
            last_login=row["last_login"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
