"""Kontrak dasar semua metode SPK (Abstraction)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class BarisRanking:
    peringkat: int
    alternatif: object
    skor: float
    persentase: float
    skor_kriteria: dict = field(default_factory=dict)
    layak: bool = False


@dataclass
class HasilSPK:
    nama_metode: str
    bobot: dict
    ranking: list
    lambda_max: float | None = None
    ci: float = 0.0
    cr: float = 0.0
    konsisten: bool = True
    jumlah_layak: int = 0


class BaseSPK(ABC):
    """Antarmuka umum metode pengambilan keputusan (abstract base class)."""

    nama_metode: str = ""

    @abstractmethod
    def hitung(self, kriteria: list, alternatif: list, kuota: int = 0) -> HasilSPK:
        """Menghitung perangkingan alternatif berdasarkan kriteria berbobot."""
        raise NotImplementedError

    @abstractmethod
    def uji_konsistensi(self, matriks: list) -> dict:
        """Menguji konsistensi matriks perbandingan berpasangan."""
        raise NotImplementedError
