"""Model domain SIPETA (dataclass) — merepresentasikan entitas database."""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any, Optional


def _row_get(row: Any, key: str, default: Any = None) -> Any:
    """Ambil nilai dari sqlite3.Row / dict dengan aman."""
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return default


@dataclass
class User:
    id: int
    username: str
    nama: str
    role: str = "operator"
    aktif: bool = True

    @property
    def role_label(self) -> str:
        return {
            "admin": "Administrator",
            "operator": "Operator Data",
            "pimpinan": "Pimpinan",
        }.get(self.role, self.role.title())

    @property
    def inisial(self) -> str:
        parts = [p for p in self.nama.split() if p]
        if not parts:
            return self.username[:2].upper()
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    @classmethod
    def from_row(cls, row: Any) -> "User":
        return cls(
            id=int(_row_get(row, "id", 0)),
            username=_row_get(row, "username", ""),
            nama=_row_get(row, "nama", ""),
            role=_row_get(row, "role", "operator"),
            aktif=bool(_row_get(row, "aktif", 1)),
        )


@dataclass
class Kecamatan:
    id: int
    nama: str
    latitude: float
    longitude: float
    jumlah_umkm: int = 0

    @classmethod
    def from_row(cls, row: Any) -> "Kecamatan":
        return cls(
            id=int(_row_get(row, "id", 0)),
            nama=_row_get(row, "nama", ""),
            latitude=float(_row_get(row, "latitude", 0) or 0),
            longitude=float(_row_get(row, "longitude", 0) or 0),
            jumlah_umkm=int(_row_get(row, "jumlah_umkm", 0) or 0),
        )


@dataclass
class Kelurahan:
    id: int
    nama: str
    kecamatan_id: int

    @classmethod
    def from_row(cls, row: Any) -> "Kelurahan":
        return cls(
            id=int(_row_get(row, "id", 0)),
            nama=_row_get(row, "nama", ""),
            kecamatan_id=int(_row_get(row, "kecamatan_id", 0)),
        )


@dataclass
class Kategori:
    id: int
    nama: str
    warna: str
    jumlah_umkm: int = 0

    @classmethod
    def from_row(cls, row: Any) -> "Kategori":
        return cls(
            id=int(_row_get(row, "id", 0)),
            nama=_row_get(row, "nama", ""),
            warna=_row_get(row, "warna", "#20A2A0"),
            jumlah_umkm=int(_row_get(row, "jumlah_umkm", 0) or 0),
        )


@dataclass
class Umkm:
    id: Optional[int] = None
    nama_usaha: str = ""
    pemilik: str = ""
    nik: str = ""
    no_hp: str = ""
    kategori_id: Optional[int] = None
    kecamatan_id: Optional[int] = None
    kelurahan_id: Optional[int] = None
    alamat: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    skala: str = "Mikro"
    status: str = "Aktif"
    tahun_berdiri: int = 2020
    jumlah_karyawan: int = 0
    omzet: float = 0.0
    produk_unggulan: str = ""
    deskripsi: str = ""
    # kolom hasil join (read-only untuk tampilan)
    kategori_nama: str = ""
    kategori_warna: str = ""
    kecamatan_nama: str = ""
    kelurahan_nama: str = ""
    created_at: str = ""
    updated_at: str = ""

    @property
    def inisial(self) -> str:
        parts = [p for p in self.nama_usaha.split() if p]
        if not parts:
            return "UM"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[1][0]).upper()

    @property
    def status_aktif(self) -> bool:
        return self.status.lower() == "aktif"

    @property
    def omzet_bulanan(self) -> int:
        return int(round(self.omzet or 0))

    def posisi(self) -> str:
        wilayah = self.kecamatan_nama or "-"
        if self.kelurahan_nama:
            wilayah = f"{self.kelurahan_nama}, {wilayah}"
        return wilayah

    def to_form_dict(self) -> dict[str, Any]:
        return {
            "nama_usaha": self.nama_usaha,
            "pemilik": self.pemilik,
            "nik": self.nik,
            "no_hp": self.no_hp,
            "kategori_id": self.kategori_id,
            "kecamatan_id": self.kecamatan_id,
            "kelurahan_id": self.kelurahan_id,
            "alamat": self.alamat,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "skala": self.skala,
            "status": self.status,
            "tahun_berdiri": self.tahun_berdiri,
            "jumlah_karyawan": self.jumlah_karyawan,
            "omzet": self.omzet,
            "produk_unggulan": self.produk_unggulan,
            "deskripsi": self.deskripsi,
        }

    @classmethod
    def from_row(cls, row: Any) -> "Umkm":
        names = {f.name for f in fields(cls)}
        data = {name: _row_get(row, name) for name in names if name in row.keys()} \
            if hasattr(row, "keys") else {}
        if data.get("id") is not None:
            data["id"] = int(data["id"])
        for int_field in ("kategori_id", "kecamatan_id", "kelurahan_id"):
            if data.get(int_field) is not None:
                data[int_field] = int(data[int_field])
        data["tahun_berdiri"] = int(data.get("tahun_berdiri") or 0)
        data["jumlah_karyawan"] = int(data.get("jumlah_karyawan") or 0)
        data["omzet"] = float(data.get("omzet") or 0)
        data["latitude"] = float(data["latitude"]) if data.get("latitude") is not None else None
        data["longitude"] = float(data["longitude"]) if data.get("longitude") is not None else None
        # kolom nullable string
        for text_field in ("nik", "no_hp", "alamat", "produk_unggulan", "deskripsi",
                           "kategori_nama", "kategori_warna", "kecamatan_nama",
                           "kelurahan_nama", "created_at", "updated_at"):
            if data.get(text_field) is None:
                data[text_field] = ""
        data.pop("jumlah_umkm", None)
        return cls(**data)


@dataclass
class LogAktivitas:
    id: int = 0
    username: str = ""
    aksi: str = ""
    keterangan: str = ""
    waktu: str = ""

    @classmethod
    def from_row(cls, row: Any) -> "LogAktivitas":
        return cls(
            id=int(_row_get(row, "id", 0)),
            username=_row_get(row, "username", "") or "",
            aksi=_row_get(row, "aksi", "") or "",
            keterangan=_row_get(row, "keterangan", "") or "",
            waktu=_row_get(row, "waktu", "") or "",
        )
