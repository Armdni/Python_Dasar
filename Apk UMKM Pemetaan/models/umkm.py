"""Model entitas UMKM (Usaha Mikro, Kecil, dan Menengah)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import config
from models.base import BaseEntity
from utils.validators import is_valid_coordinate, is_valid_phone


class UMKM(BaseEntity):
    """Entitas utama pelaku UMKM yang dipetakan di Kota Pematangsiantar."""

    def __init__(
        self,
        kode: str,
        nama_usaha: str,
        nama_pemilik: str,
        kategori_id: int,
        kecamatan_id: int,
        skala_usaha: str = "Mikro",
        alamat: str = "",
        kelurahan: str = "",
        no_hp: str = "",
        jam_operasional: str = "08:00 - 21:00",
        status: str = "Aktif",
        latitude: float = config.DEFAULT_LAT,
        longitude: float = config.DEFAULT_LNG,
        omzet_bulanan: float = 0.0,
        jumlah_karyawan: int = 1,
        tahun_berdiri: int = 2020,
        nib: str = "",
        deskripsi: str = "",
        foto_path: str = "",
        tanggal_input: str = "",
        kategori_nama: str = "",
        kategori_warna: str = "#0D9488",
        kecamatan_nama: str = "",
        entity_id: Optional[int] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=entity_id, created_at=created_at, updated_at=updated_at)
        self.kode: str = (kode or "").strip().upper()
        self._nama_usaha: str = (nama_usaha or "").strip()
        self._nama_pemilik: str = (nama_pemilik or "").strip()
        self.kategori_id: int = int(kategori_id)
        self.kecamatan_id: int = int(kecamatan_id)
        self.skala_usaha: str = skala_usaha if skala_usaha in config.SKALA_USAHA_LIST else "Mikro"
        self.alamat: str = (alamat or "").strip()
        self.kelurahan: str = (kelurahan or "").strip()
        self.no_hp: str = (no_hp or "").strip()
        self.jam_operasional: str = (jam_operasional or "08:00 - 21:00").strip()
        self.status: str = status if status in config.STATUS_USAHA_LIST else "Aktif"
        self._latitude: float = float(latitude)
        self._longitude: float = float(longitude)
        self._omzet_bulanan: float = max(0.0, float(omzet_bulanan or 0.0))
        self._jumlah_karyawan: int = max(0, int(jumlah_karyawan or 0))
        self.tahun_berdiri: int = int(tahun_berdiri or 2020)
        self.nib: str = (nib or "").strip()
        self.deskripsi: str = (deskripsi or "").strip()
        self.foto_path: str = (foto_path or "").strip()
        self.tanggal_input: str = tanggal_input or self._created_at[:10]

        # Atribut hasil JOIN untuk kemudahan tampilan UI
        self.kategori_nama: str = kategori_nama
        self.kategori_warna: str = kategori_warna or "#0D9488"
        self.kecamatan_nama: str = kecamatan_nama

    @property
    def nama_usaha(self) -> str:
        return self._nama_usaha

    @nama_usaha.setter
    def nama_usaha(self, value: str) -> None:
        self._nama_usaha = (value or "").strip()

    @property
    def nama_pemilik(self) -> str:
        return self._nama_pemilik

    @nama_pemilik.setter
    def nama_pemilik(self, value: str) -> None:
        self._nama_pemilik = (value or "").strip()

    @property
    def latitude(self) -> float:
        return self._latitude

    @latitude.setter
    def latitude(self, value: float) -> None:
        self._latitude = float(value)

    @property
    def longitude(self) -> float:
        return self._longitude

    @longitude.setter
    def longitude(self, value: float) -> None:
        self._longitude = float(value)

    @property
    def omzet_bulanan(self) -> float:
        return self._omzet_bulanan

    @omzet_bulanan.setter
    def omzet_bulanan(self, value: float) -> None:
        self._omzet_bulanan = max(0.0, float(value))

    @property
    def jumlah_karyawan(self) -> int:
        return self._jumlah_karyawan

    @jumlah_karyawan.setter
    def jumlah_karyawan(self, value: int) -> None:
        self._jumlah_karyawan = max(0, int(value))

    @property
    def koordinat_text(self) -> str:
        return f"{self._latitude:.6f}, {self._longitude:.6f}"

    @property
    def omzet_formatted(self) -> str:
        return f"Rp {self._omzet_bulanan:,.0f}".replace(",", ".")

    def validate(self) -> List[str]:
        errors: List[str] = []
        if not self.kode:
            errors.append("Kode UMKM wajib diisi.")
        if len(self._nama_usaha) < 2:
            errors.append("Nama usaha minimal 2 karakter.")
        if len(self._nama_pemilik) < 2:
            errors.append("Nama pemilik minimal 2 karakter.")
        if self.kategori_id <= 0:
            errors.append("Kategori usaha wajib dipilih.")
        if self.kecamatan_id <= 0:
            errors.append("Kecamatan wajib dipilih.")
        if len(self.alamat) < 5:
            errors.append("Alamat usaha minimal 5 karakter.")
        if self.no_hp and not is_valid_phone(self.no_hp):
            errors.append("Format nomor HP/WA tidak valid (contoh: 0812-3456-7890).")
        if not is_valid_coordinate(self._latitude, self._longitude, strict_siantar=False):
            errors.append("Koordinat latitude/longitude di luar rentang bumi yang valid.")
        if self._omzet_bulanan < 0:
            errors.append("Omzet bulanan tidak boleh negatif.")
        if self._jumlah_karyawan < 0:
            errors.append("Jumlah karyawan tidak boleh negatif.")
        if not (1950 <= self.tahun_berdiri <= 2030):
            errors.append("Tahun berdiri harus antara 1950 hingga 2030.")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "kode": self.kode,
            "nama_usaha": self._nama_usaha,
            "nama_pemilik": self._nama_pemilik,
            "kategori_id": self.kategori_id,
            "kategori_nama": self.kategori_nama,
            "kategori_warna": self.kategori_warna,
            "kecamatan_id": self.kecamatan_id,
            "kecamatan_nama": self.kecamatan_nama,
            "skala_usaha": self.skala_usaha,
            "alamat": self.alamat,
            "kelurahan": self.kelurahan,
            "no_hp": self.no_hp,
            "jam_operasional": self.jam_operasional,
            "status": self.status,
            "latitude": self._latitude,
            "longitude": self._longitude,
            "omzet_bulanan": self._omzet_bulanan,
            "jumlah_karyawan": self._jumlah_karyawan,
            "tahun_berdiri": self.tahun_berdiri,
            "nib": self.nib,
            "deskripsi": self.deskripsi,
            "foto_path": self.foto_path,
            "tanggal_input": self.tanggal_input,
            "created_at": self._created_at,
            "updated_at": self._updated_at,
        }

    def display_summary(self) -> str:
        return f"[{self.kode}] {self._nama_usaha} - {self.kecamatan_nama or 'Pematangsiantar'}"

    @classmethod
    def from_row(cls, row: Any) -> "UMKM":
        keys = row.keys() if hasattr(row, "keys") else ()
        return cls(
            entity_id=row["id"],
            kode=row["kode"],
            nama_usaha=row["nama_usaha"],
            nama_pemilik=row["nama_pemilik"],
            kategori_id=row["kategori_id"],
            kecamatan_id=row["kecamatan_id"],
            skala_usaha=row["skala_usaha"],
            alamat=row["alamat"] or "",
            kelurahan=row["kelurahan"] or "",
            no_hp=row["no_hp"] or "",
            jam_operasional=row["jam_operasional"] or "08:00 - 21:00",
            status=row["status"],
            latitude=row["latitude"],
            longitude=row["longitude"],
            omzet_bulanan=row["omzet_bulanan"] or 0.0,
            jumlah_karyawan=row["jumlah_karyawan"] or 1,
            tahun_berdiri=row["tahun_berdiri"] or 2020,
            nib=row["nib"] or "",
            deskripsi=row["deskripsi"] or "",
            foto_path=row["foto_path"] or "",
            tanggal_input=row["tanggal_input"] or "",
            kategori_nama=row["kategori_nama"] if "kategori_nama" in keys else "",
            kategori_warna=row["kategori_warna"] if "kategori_warna" in keys else "#0D9488",
            kecamatan_nama=row["kecamatan_nama"] if "kecamatan_nama" in keys else "",
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
