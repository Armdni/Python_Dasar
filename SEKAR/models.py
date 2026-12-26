"""Model domain SIPBANSOS: entitas pengguna dan calon penerima bantuan."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: Optional[int]
    username: str
    full_name: str
    role: str = "Petugas"


@dataclass
class Warga:
    nik: str
    nama: str
    umur: int
    pekerjaan: str
    status_perkawinan: str
    pendapatan: float
    desil: int
    kondisi_rumah: str
    jumlah_tanggungan: int
    pendidikan: str
    aset: str
    disabilitas: str
    skor_akhir: float = 0.0
    status: str = "Belum dihitung"

    def to_dict(self):
        return {
            "nik": self.nik, "nama": self.nama, "umur": self.umur,
            "pekerjaan": self.pekerjaan,
            "status_perkawinan": self.status_perkawinan,
            "pendapatan": self.pendapatan, "desil": self.desil,
            "kondisi_rumah": self.kondisi_rumah,
            "jumlah_tanggungan": self.jumlah_tanggungan,
            "pendidikan": self.pendidikan, "aset": self.aset,
            "disabilitas": self.disabilitas,
            "skor_akhir": self.skor_akhir, "status": self.status
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            nik=str(data["nik"]), nama=str(data["nama"]),
            umur=int(data["umur"]), pekerjaan=str(data["pekerjaan"]),
            status_perkawinan=str(data["status_perkawinan"]),
            pendapatan=float(data["pendapatan"]), desil=int(data["desil"]),
            kondisi_rumah=str(data["kondisi_rumah"]),
            jumlah_tanggungan=int(data["jumlah_tanggungan"]),
            pendidikan=str(data["pendidikan"]), aset=str(data["aset"]),
            disabilitas=str(data["disabilitas"]),
            skor_akhir=float(data.get("skor_akhir", 0.0)),
            status=str(data.get("status", "Belum dihitung"))
        )
