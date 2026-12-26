"""Model entitas ActivityLog untuk audit trail sistem."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from models.base import BaseEntity


class ActivityLog(BaseEntity):
    """Mencatat setiap aktivitas penting pengguna dalam sistem."""

    def __init__(
        self,
        username: str,
        aksi: str,
        modul: str,
        keterangan: str = "",
        entity_id: Optional[int] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=entity_id, created_at=created_at, updated_at=updated_at)
        self.username: str = (username or "system").strip()
        self.aksi: str = (aksi or "INFO").strip().upper()
        self.modul: str = (modul or "Sistem").strip()
        self.keterangan: str = (keterangan or "").strip()

    def validate(self) -> List[str]:
        errors: List[str] = []
        if not self.username:
            errors.append("Username log wajib diisi.")
        if not self.aksi:
            errors.append("Aksi log wajib diisi.")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "username": self.username,
            "aksi": self.aksi,
            "modul": self.modul,
            "keterangan": self.keterangan,
            "created_at": self._created_at,
        }

    def display_summary(self) -> str:
        return f"[{self.aksi}] {self.username} di {self.modul}: {self.keterangan}"

    @classmethod
    def from_row(cls, row: Any) -> "ActivityLog":
        return cls(
            entity_id=row["id"],
            username=row["username"],
            aksi=row["aksi"],
            modul=row["modul"],
            keterangan=row["keterangan"] or "",
            created_at=row["created_at"],
            updated_at=row["created_at"],
        )
