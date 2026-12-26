"""Hierarki model ProdukKerajinan dengan Inheritance, Polymorphism, & Composition.

Subkelas mewakili ragam kerajinan LuluCraft:
- ProdukRajut        : Boneka rajut, Topi rajut, Tas rajut, Selimut rajut/perca
- ProdukAromaterapi  : Lilin aromaterapi
- ProdukDekorasi     : Bunga kecil kering
- ProdukAksesori     : Gantungan kunci, Pembatas buku, Gelang
- PaketHampers       : Bundling / Gift Box (komposisi objek produk lain)
"""
from __future__ import annotations

from abc import abstractmethod
from typing import Any, Dict, List, Optional

from .base import Entitas

KATEGORI_LIST = ["Rajut", "Aromaterapi", "Dekorasi", "Aksesori", "Hampers"]


class ProdukKerajinan(Entitas):
    """Kelas induk abstrak untuk semua produk kerajinan tangan LuluCraft."""

    def __init__(
        self,
        kode: str,
        nama: str,
        kategori: str,
        harga_jual: float,
        hpp: float,
        stok: int,
        stok_minimum: int = 3,
        varian: str = "",
        tipe_stok: str = "Ready",
        estimasi_hari: int = 1,
        gambar: str = "",
        badge: str = "",
        deskripsi: str = "",
        atribut_khusus: str = "",
        produk_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=produk_id, created_at=created_at)
        self._kode = ""
        self._nama = ""
        self._kategori = kategori
        self._harga_jual = 0.0
        self._hpp = 0.0
        self._stok = 0
        self._stok_minimum = 3
        self._estimasi_hari = 1

        self.kode = kode
        self.nama = nama
        self.harga_jual = harga_jual
        self.hpp = hpp
        self.stok = stok
        self.stok_minimum = stok_minimum
        self.estimasi_hari = estimasi_hari
        self._varian = str(varian or "").strip()
        self._tipe_stok = tipe_stok if tipe_stok in ("Ready", "PO") else "Ready"
        self._gambar = str(gambar or "").strip()
        self._badge = str(badge or "").strip().upper()
        self._deskripsi = str(deskripsi or "").strip()
        self._atribut_khusus = str(atribut_khusus or "").strip()

    # === ENCAPSULATION: Properties dengan validasi ketat ===
    @property
    def kode(self) -> str:
        return self._kode

    @kode.setter
    def kode(self, value: str) -> None:
        cleaned = str(value or "").strip().upper()
        if not cleaned:
            raise ValueError("Kode produk wajib diisi.")
        self._kode = cleaned

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, value: str) -> None:
        cleaned = str(value or "").strip()
        if not cleaned:
            raise ValueError("Nama produk wajib diisi.")
        self._nama = cleaned

    @property
    def kategori(self) -> str:
        return self._kategori

    @property
    def harga_jual(self) -> float:
        return self._harga_jual

    @harga_jual.setter
    def harga_jual(self, value: float) -> None:
        val = float(value)
        if val <= 0:
            raise ValueError("Harga jual harus lebih dari Rp 0.")
        self._harga_jual = val

    @property
    def hpp(self) -> float:
        return self._hpp

    @hpp.setter
    def hpp(self, value: float) -> None:
        val = float(value)
        if val < 0:
            raise ValueError("HPP tidak boleh bernilai negatif.")
        self._hpp = val

    @property
    def stok(self) -> int:
        return self._stok

    @stok.setter
    def stok(self, value: int) -> None:
        val = int(value)
        if val < 0:
            raise ValueError("Stok tidak boleh kurang dari 0.")
        self._stok = val

    @property
    def stok_minimum(self) -> int:
        return self._stok_minimum

    @stok_minimum.setter
    def stok_minimum(self, value: int) -> None:
        val = int(value)
        if val < 0:
            raise ValueError("Stok minimum tidak boleh negatif.")
        self._stok_minimum = val

    @property
    def estimasi_hari(self) -> int:
        return self._estimasi_hari

    @estimasi_hari.setter
    def estimasi_hari(self, value: int) -> None:
        val = int(value)
        if val < 0:
            raise ValueError("Estimasi hari pengerjaan tidak boleh negatif.")
        self._estimasi_hari = val

    @property
    def varian(self) -> str:
        return self._varian

    @property
    def tipe_stok(self) -> str:
        return self._tipe_stok

    @property
    def gambar(self) -> str:
        return self._gambar

    @property
    def badge(self) -> str:
        return self._badge

    @property
    def deskripsi(self) -> str:
        return self._deskripsi

    @property
    def atribut_khusus(self) -> str:
        return self._atribut_khusus

    # === Calculated helpers ===
    @property
    def laba_per_unit(self) -> float:
        return self._harga_jual - self._hpp

    @property
    def margin_persen(self) -> float:
        if self._harga_jual <= 0:
            return 0.0
        return (self.laba_per_unit / self._harga_jual) * 100.0

    @property
    def is_stok_menipis(self) -> bool:
        return self._stok <= self._stok_minimum

    def kurangi_stok(self, qty: int) -> None:
        """Mengurangi stok secara aman dengan pengecekan ketersediaan."""
        if qty <= 0:
            raise ValueError("Jumlah pengurangan stok harus > 0.")
        if qty > self._stok:
            raise ValueError(f"Stok '{self._nama}' tidak mencukupi (tersisa {self._stok}).")
        self._stok -= qty

    def tambah_stok(self, qty: int) -> None:
        if qty <= 0:
            raise ValueError("Jumlah penambahan stok harus > 0.")
        self._stok += qty

    # === POLYMORPHISM: Metode yang di-override tiap subclass ===
    @abstractmethod
    def info_spesifikasi(self) -> str:
        """Ringkasan spesifikasi unik sesuai jenis kerajinan."""

    @abstractmethod
    def tarif_tenaga_kerja_jam(self) -> float:
        """Standar upah pengerjaan per jam untuk referensi kalkulator HPP."""

    def hitung_rekomendasi_harga(self, target_margin_persen: float = 40.0) -> float:
        """Menghitung harga jual ideal berdasarkan HPP dan target margin."""
        if target_margin_persen >= 100 or target_margin_persen < 0:
            raise ValueError("Target margin harus antara 0% dan 99%.")
        if self._hpp <= 0:
            return self._harga_jual
        harga = self._hpp / (1.0 - target_margin_persen / 100.0)
        return round(harga / 500) * 500  # pembulatan rapi ke Rp 500 terdekat

    def validasi(self) -> None:
        if not self._kode or not self._nama:
            raise ValueError("Kode dan nama produk wajib diisi.")
        if self._harga_jual <= 0:
            raise ValueError("Harga jual harus lebih dari 0.")
        if self._hpp < 0 or self._stok < 0:
            raise ValueError("HPP dan stok tidak boleh negatif.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "kode": self._kode,
            "nama": self._nama,
            "kategori": self._kategori,
            "harga_jual": self._harga_jual,
            "hpp": self._hpp,
            "stok": self._stok,
            "stok_minimum": self._stok_minimum,
            "varian": self._varian,
            "tipe_stok": self._tipe_stok,
            "estimasi_hari": self._estimasi_hari,
            "gambar": self._gambar,
            "badge": self._badge,
            "deskripsi": self._deskripsi,
            "atribut_khusus": self._atribut_khusus,
            "created_at": self._created_at,
        }


class ProdukRajut(ProdukKerajinan):
    """Produk rajutan / perca tangan (boneka, topi, tas, selimut)."""

    def __init__(self, **kwargs: Any) -> None:
        kwargs["kategori"] = "Rajut"
        super().__init__(**kwargs)

    def info_spesifikasi(self) -> str:
        detail = self._atribut_khusus or "Benang Milk Cotton"
        return f"Rajut • {detail} • Est. {self._estimasi_hari} hari"

    def tarif_tenaga_kerja_jam(self) -> float:
        return 20000.0


class ProdukAromaterapi(ProdukKerajinan):
    """Produk lilin aromaterapi berbahan soy wax dan essential oil."""

    def __init__(self, **kwargs: Any) -> None:
        kwargs["kategori"] = "Aromaterapi"
        super().__init__(**kwargs)

    def info_spesifikasi(self) -> str:
        aroma = self._atribut_khusus or "Lavender & Vanilla Soy Wax"
        return f"Aromaterapi • {aroma} • Burn time ±30 jam"

    def tarif_tenaga_kerja_jam(self) -> float:
        return 18000.0


class ProdukDekorasi(ProdukKerajinan):
    """Produk dekorasi floral kering dan estetika rumah."""

    def __init__(self, **kwargs: Any) -> None:
        kwargs["kategori"] = "Dekorasi"
        super().__init__(**kwargs)

    def info_spesifikasi(self) -> str:
        komposisi = self._atribut_khusus or "Lagurus, Daisy & Eucalyptus Kering"
        return f"Dekorasi • {komposisi}"

    def tarif_tenaga_kerja_jam(self) -> float:
        return 15000.0


class ProdukAksesori(ProdukKerajinan):
    """Aksesori kecil handmade (gantungan kunci, pembatas buku, gelang)."""

    def __init__(self, **kwargs: Any) -> None:
        kwargs["kategori"] = "Aksesori"
        super().__init__(**kwargs)

    def info_spesifikasi(self) -> str:
        bahan = self._atribut_khusus or "Tali Katun & Manik Kayu"
        return f"Aksesori • {bahan}"

    def tarif_tenaga_kerja_jam(self) -> float:
        return 14000.0


class PaketHampers(ProdukKerajinan):
    """Bundling gift box yang menunjukkan Composition dari produk lain."""

    def __init__(self, komponen: Optional[List[str]] = None, **kwargs: Any) -> None:
        kwargs["kategori"] = "Hampers"
        super().__init__(**kwargs)
        self._komponen: List[str] = komponen or []

    @property
    def komponen(self) -> List[str]:
        return list(self._komponen)

    def info_spesifikasi(self) -> str:
        if self._komponen:
            return "Isi Paket: " + ", ".join(self._komponen)
        isi = self._atribut_khusus or "Box Kraft + Pita Linen + Kartu Ucapan"
        return f"Hampers • {isi}"

    def tarif_tenaga_kerja_jam(self) -> float:
        return 16000.0


def buat_produk_dari_dict(row: Dict[str, Any]) -> ProdukKerajinan:
    """Factory method yang memetakan kategori DB menjadi subclass OOP yang tepat."""
    kategori = str(row.get("kategori", "Aksesori")).strip()
    kwargs: Dict[str, Any] = {
        "kode": row["kode"],
        "nama": row["nama"],
        "harga_jual": float(row["harga_jual"]),
        "hpp": float(row.get("hpp", 0)),
        "stok": int(row.get("stok", 0)),
        "stok_minimum": int(row.get("stok_minimum", 3)),
        "varian": row.get("varian", ""),
        "tipe_stok": row.get("tipe_stok", "Ready"),
        "estimasi_hari": int(row.get("estimasi_hari", 1)),
        "gambar": row.get("gambar", ""),
        "badge": row.get("badge", ""),
        "deskripsi": row.get("deskripsi", ""),
        "atribut_khusus": row.get("atribut_khusus", ""),
        "produk_id": row.get("id"),
        "created_at": row.get("created_at"),
    }
    if kategori == "Rajut":
        return ProdukRajut(**kwargs)
    if kategori == "Aromaterapi":
        return ProdukAromaterapi(**kwargs)
    if kategori == "Dekorasi":
        return ProdukDekorasi(**kwargs)
    if kategori == "Hampers":
        raw_isi = str(row.get("atribut_khusus", ""))
        komponen = [s.strip() for s in raw_isi.split(",") if s.strip()] if raw_isi else []
        return PaketHampers(komponen=komponen, **kwargs)
    return ProdukAksesori(**kwargs)
