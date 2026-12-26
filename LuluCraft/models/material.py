"""Model BahanBaku untuk inventaris produksi kerajinan tangan."""
from __future__ import annotations

from typing import Any, Dict, Optional

from .base import Entitas


class BahanBaku(Entitas):
    """Representasi bahan mentah (benang rajut, soy wax, bunga kering, ring, pita, dll.)."""

    def __init__(
        self,
        kode: str,
        nama: str,
        kategori: str,
        stok: float,
        satuan: str,
        stok_minimum: float = 5.0,
        harga_satuan: float = 0.0,
        supplier: str = "",
        bahan_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=bahan_id, created_at=created_at)
        self._kode = str(kode).strip().upper()
        self._nama = str(nama).strip()
        self._kategori = str(kategori).strip()
        self._stok = float(stok)
        self._satuan = str(satuan).strip()
        self._stok_minimum = float(stok_minimum)
        self._harga_satuan = float(harga_satuan)
        self._supplier = str(supplier or "").strip()
        self.validasi()

    @property
    def kode(self) -> str:
        return self._kode

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def kategori(self) -> str:
        return self._kategori

    @property
    def stok(self) -> float:
        return self._stok

    @stok.setter
    def stok(self, value: float) -> None:
        val = float(value)
        if val < 0:
            raise ValueError("Stok bahan baku tidak boleh negatif.")
        self._stok = val

    @property
    def satuan(self) -> str:
        return self._satuan

    @property
    def stok_minimum(self) -> float:
        return self._stok_minimum

    @property
    def harga_satuan(self) -> float:
        return self._harga_satuan

    @property
    def supplier(self) -> str:
        return self._supplier

    @property
    def nilai_aset(self) -> float:
        return self._stok * self._harga_satuan

    @property
    def is_kritis(self) -> bool:
        return self._stok <= self._stok_minimum

    def validasi(self) -> None:
        if not self._kode or not self._nama:
            raise ValueError("Kode dan nama bahan baku wajib diisi.")
        if self._stok < 0:
            raise ValueError("Stok bahan baku tidak boleh negatif.")
        if self._harga_satuan < 0:
            raise ValueError("Harga satuan tidak boleh negatif.")
        if not self._satuan:
            raise ValueError("Satuan bahan baku wajib diisi.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "kode": self._kode,
            "nama": self._nama,
            "kategori": self._kategori,
            "stok": self._stok,
            "satuan": self._satuan,
            "stok_minimum": self._stok_minimum,
            "harga_satuan": self._harga_satuan,
            "supplier": self._supplier,
            "created_at": self._created_at,
        }
