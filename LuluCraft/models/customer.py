"""Model Pelanggan untuk CRM ringan UMKM LuluCraft."""
from __future__ import annotations

from typing import Any, Dict, Optional

from .base import Entitas


class Pelanggan(Entitas):
    """Data pelanggan tetap maupun pembeli pesanan custom."""

    def __init__(
        self,
        nama: str,
        telepon: str = "",
        alamat: str = "",
        catatan: str = "",
        pelanggan_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=pelanggan_id, created_at=created_at)
        self._nama = str(nama or "").strip()
        self._telepon = str(telepon or "").strip()
        self._alamat = str(alamat or "").strip()
        self._catatan = str(catatan or "").strip()
        self.validasi()

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def telepon(self) -> str:
        return self._telepon

    @property
    def alamat(self) -> str:
        return self._alamat

    @property
    def catatan(self) -> str:
        return self._catatan

    def validasi(self) -> None:
        if not self._nama:
            raise ValueError("Nama pelanggan wajib diisi.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "nama": self._nama,
            "telepon": self._telepon,
            "alamat": self._alamat,
            "catatan": self._catatan,
            "created_at": self._created_at,
        }
