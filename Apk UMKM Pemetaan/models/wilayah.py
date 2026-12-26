"""Model entitas Kecamatan di Kota Pematangsiantar."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from models.base import BaseEntity


class Kecamatan(BaseEntity):
    """Merepresentasikan wilayah kecamatan di Kota Pematangsiantar."""

    def __init__(
        self,
        nama: str,
        kode_pos: str = "",
        jumlah_kelurahan: int = 0,
        center_lat: float = 2.9595,
        center_lng: float = 99.0687,
        luas_km2: float = 0.0,
        entity_id: Optional[int] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=entity_id, created_at=created_at, updated_at=updated_at)
        self._nama: str = ""
        self.nama = nama
        self.kode_pos: str = (kode_pos or "").strip()
        self.jumlah_kelurahan: int = max(0, int(jumlah_kelurahan or 0))
        self.center_lat: float = float(center_lat)
        self.center_lng: float = float(center_lng)
        self.luas_km2: float = max(0.0, float(luas_km2 or 0.0))

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, value: str) -> None:
        self._nama = (value or "").strip()

    def validate(self) -> List[str]:
        errors: List[str] = []
        if len(self._nama) < 3:
            errors.append("Nama kecamatan minimal 3 karakter.")
        if not (-90.0 <= self.center_lat <= 90.0):
            errors.append("Latitude pusat kecamatan tidak valid.")
        if not (-180.0 <= self.center_lng <= 180.0):
            errors.append("Longitude pusat kecamatan tidak valid.")
        if self.jumlah_kelurahan < 0:
            errors.append("Jumlah kelurahan tidak boleh negatif.")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "nama": self._nama,
            "kode_pos": self.kode_pos,
            "jumlah_kelurahan": self.jumlah_kelurahan,
            "center_lat": self.center_lat,
            "center_lng": self.center_lng,
            "luas_km2": self.luas_km2,
            "created_at": self._created_at,
            "updated_at": self._updated_at,
        }

    def display_summary(self) -> str:
        return f"Kec. {self._nama} ({self.kode_pos})"

    @classmethod
    def from_row(cls, row: Any) -> "Kecamatan":
        return cls(
            entity_id=row["id"],
            nama=row["nama"],
            kode_pos=row["kode_pos"] or "",
            jumlah_kelurahan=row["jumlah_kelurahan"] or 0,
            center_lat=row["center_lat"],
            center_lng=row["center_lng"],
            luas_km2=row["luas_km2"] or 0.0,
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
