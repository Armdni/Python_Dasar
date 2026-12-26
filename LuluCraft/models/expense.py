"""Model Pengeluaran operasional UMKM LuluCraft."""
from __future__ import annotations

from typing import Any, Dict, Optional

from .base import Entitas


class Pengeluaran(Entitas):
    """Pencatatan biaya operasional (bahan, kemasan, listrik, promosi, ongkir)."""

    def __init__(
        self,
        tanggal: str,
        kategori: str,
        deskripsi: str,
        nominal: float,
        expense_id: Optional[int] = None,
    ) -> None:
        super().__init__(entity_id=expense_id, created_at=tanggal)
        self.tanggal = str(tanggal).strip()
        self.kategori = str(kategori or "Operasional").strip()
        self.deskripsi = str(deskripsi).strip()
        self.nominal = float(nominal)
        self.validasi()

    def validasi(self) -> None:
        if not self.deskripsi:
            raise ValueError("Deskripsi pengeluaran wajib diisi.")
        if self.nominal <= 0:
            raise ValueError("Nominal pengeluaran harus lebih dari Rp 0.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "tanggal": self.tanggal,
            "kategori": self.kategori,
            "deskripsi": self.deskripsi,
            "nominal": self.nominal,
        }
