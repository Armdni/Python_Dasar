"""Model entitas KategoriUsaha."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from models.base import BaseEntity
from utils.validators import is_valid_hex_color


class KategoriUsaha(BaseEntity):
    """Merepresentasikan kategori/sektor usaha UMKM beserta warna marker peta."""

    def __init__(
        self,
        nama: str,
        warna_marker: str = "#0D9488",
        ikon: str = "store",
        deskripsi: str = "",
        entity_id: Optional[int] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=entity_id, created_at=created_at, updated_at=updated_at)
        self._nama: str = ""
        self._warna_marker: str = "#0D9488"
        self.nama = nama
        self.warna_marker = warna_marker
        self.ikon: str = ikon.strip() or "store"
        self.deskripsi: str = deskripsi.strip()

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, value: str) -> None:
        self._nama = (value or "").strip()

    @property
    def warna_marker(self) -> str:
        return self._warna_marker

    @warna_marker.setter
    def warna_marker(self, value: str) -> None:
        cleaned = (value or "").strip()
        if cleaned and not cleaned.startswith("#"):
            cleaned = f"#{cleaned}"
        self._warna_marker = cleaned.upper() if is_valid_hex_color(cleaned) else "#0D9488"

    def validate(self) -> List[str]:
        errors: List[str] = []
        if len(self._nama) < 2:
            errors.append("Nama kategori minimal 2 karakter.")
        if not is_valid_hex_color(self._warna_marker):
            errors.append("Kode warna marker harus berupa hex valid (contoh: #0D9488).")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "nama": self._nama,
            "warna_marker": self._warna_marker,
            "ikon": self.ikon,
            "deskripsi": self.deskripsi,
            "created_at": self._created_at,
            "updated_at": self._updated_at,
        }

    def display_summary(self) -> str:
        return f"{self._nama} ({self._warna_marker})"

    @classmethod
    def from_row(cls, row: Any) -> "KategoriUsaha":
        return cls(
            entity_id=row["id"],
            nama=row["nama"],
            warna_marker=row["warna_marker"],
            ikon=row["ikon"],
            deskripsi=row["deskripsi"] or "",
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
