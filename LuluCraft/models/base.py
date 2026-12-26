"""Kelas induk abstrak (Abstract Base Class) untuk seluruh entitas domain."""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional


class Entitas(ABC):
    """Abstract Base Class untuk semua objek domain LuluCraft.

    Menerapkan prinsip:
    - Abstraction  : memaksa setiap subclass mengimplementasikan validasi() dan to_dict().
    - Encapsulation: melindungi atribut _id dan _created_at melalui property.
    """

    def __init__(self, entity_id: Optional[int] = None, created_at: Optional[str] = None) -> None:
        self._id: Optional[int] = entity_id
        self._created_at: str = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def id(self) -> Optional[int]:
        """ID unik entitas pada basis data."""
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        if value is not None and value < 0:
            raise ValueError("ID entitas tidak boleh bernilai negatif.")
        self._id = value

    @property
    def created_at(self) -> str:
        """Waktu pembuatan entitas."""
        return self._created_at

    @abstractmethod
    def validasi(self) -> None:
        """Memvalidasi konsistensi nilai atribut objek sebelum disimpan."""

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Mengonversi objek menjadi dictionary untuk persistensi atau tampilan."""

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self._id}>"
