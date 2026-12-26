"""Kelas abstrak dasar (Abstraction) untuk seluruh entitas domain."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional


class BaseEntity(ABC):
    """Kelas induk abstrak untuk semua entitas database.

    Menegakkan prinsip OOP:
    - Abstraction: mewajibkan subclass mengimplementasikan to_dict(), validate(), display_summary().
    - Encapsulation: menyimpan ID dan timestamp sebagai atribut terlindungi dengan property.
    - Polymorphism: setiap subclass dapat diperlakukan seragam sebagai BaseEntity.
    """

    def __init__(
        self,
        entity_id: Optional[int] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ) -> None:
        self._id: Optional[int] = entity_id
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._created_at: str = created_at or now
        self._updated_at: str = updated_at or now

    @property
    def id(self) -> Optional[int]:
        """ID unik entitas pada database."""
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        if value is not None and value < 0:
            raise ValueError("ID entitas tidak boleh bernilai negatif.")
        self._id = value

    @property
    def created_at(self) -> str:
        return self._created_at

    @property
    def updated_at(self) -> str:
        return self._updated_at

    def touch(self) -> None:
        """Perbarui stempel waktu pembaruan terakhir."""
        self._updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @abstractmethod
    def validate(self) -> List[str]:
        """Kembalikan daftar pesan error validasi (kosong jika valid)."""

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Serialisasi entitas ke dictionary."""

    @abstractmethod
    def display_summary(self) -> str:
        """Representasi teks singkat untuk UI/log."""

    def is_valid(self) -> bool:
        """Cek apakah seluruh aturan validasi terpenuhi."""
        return len(self.validate()) == 0

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self._id} summary={self.display_summary()!r}>"
