"""Layanan impor data massal dari file CSV beserta pembuatan template."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from database.repositories import KategoriRepository, UMKMRepository, WilayahRepository
from models.umkm import UMKM
from utils.validators import parse_float, parse_int


@dataclass
class ImportResult:
    """Hasil eksekusi impor massal CSV."""

    inserted: int = 0
    skipped: int = 0
    errors: List[str] = field(default_factory=list)


class ImportService:
    """Menangani validasi dan impor batch CSV ke SQLite."""

    TEMPLATE_HEADERS = [
        "kode", "nama_usaha", "nama_pemilik", "kategori", "kecamatan",
        "kelurahan", "skala_usaha", "status", "alamat", "no_hp",
        "jam_operasional", "latitude", "longitude", "omzet_bulanan",
        "jumlah_karyawan", "tahun_berdiri", "nib", "deskripsi",
    ]

    def __init__(
        self,
        umkm_repo: UMKMRepository,
        kategori_repo: KategoriRepository,
        wilayah_repo: WilayahRepository,
    ) -> None:
        self._umkm_repo = umkm_repo
        self._kategori_repo = kategori_repo
        self._wilayah_repo = wilayah_repo

    @classmethod
    def write_template(cls, output_path: str | Path) -> Path:
        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(cls.TEMPLATE_HEADERS)
            writer.writerow([
                "PS-901", "Contoh Kedai Kopi Baru", "Andi Simarmata", "Kopi & Kafe",
                "Siantar Barat", "Dwikora", "Mikro", "Aktif", "Jl. Merdeka No. 99",
                "0812-0000-9901", "08:00 - 22:00", "2.960500", "99.063200",
                "12000000", "3", "2024", "9120009901", "Contoh data siap impor.",
            ])
        return dest

    def import_csv(self, file_path: str | Path) -> ImportResult:
        src = Path(file_path)
        result = ImportResult()
        if not src.exists():
            result.errors.append(f"File tidak ditemukan: {src}")
            return result

        kat_lookup = {k.nama.lower(): k.id for k in self._kategori_repo.get_all() if k.id is not None}
        kec_lookup = {w.nama.lower(): w.id for w in self._wilayah_repo.get_all() if w.id is not None}

        with src.open("r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row_num, raw in enumerate(reader, start=2):
                row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
                try:
                    kode = row.get("kode") or self._umkm_repo.generate_next_kode()
                    if self._umkm_repo.get_by_kode(kode):
                        result.skipped += 1
                        result.errors.append(f"Baris {row_num}: Kode '{kode}' sudah ada (dilewati).")
                        continue

                    kat_name = row.get("kategori", "").lower()
                    kec_name = row.get("kecamatan", "").lower()
                    if kat_name not in kat_lookup:
                        result.skipped += 1
                        result.errors.append(f"Baris {row_num}: Kategori '{row.get('kategori')}' tidak ditemukan.")
                        continue
                    if kec_name not in kec_lookup:
                        result.skipped += 1
                        result.errors.append(f"Baris {row_num}: Kecamatan '{row.get('kecamatan')}' tidak ditemukan.")
                        continue

                    ok_lat, lat = parse_float(row.get("latitude", ""), 2.9595)
                    ok_lng, lng = parse_float(row.get("longitude", ""), 99.0687)
                    ok_omzet, omzet = parse_float(row.get("omzet_bulanan", ""), 0.0)
                    ok_kar, kar = parse_int(row.get("jumlah_karyawan", ""), 1)
                    ok_thn, thn = parse_int(row.get("tahun_berdiri", ""), 2020)
                    if not (ok_lat and ok_lng and ok_omzet and ok_kar and ok_thn):
                        result.skipped += 1
                        result.errors.append(f"Baris {row_num}: Format angka koordinat/omzet/karyawan tidak valid.")
                        continue

                    entity = UMKM(
                        kode=kode,
                        nama_usaha=row.get("nama_usaha", ""),
                        nama_pemilik=row.get("nama_pemilik", ""),
                        kategori_id=kat_lookup[kat_name],
                        kecamatan_id=kec_lookup[kec_name],
                        kelurahan=row.get("kelurahan", ""),
                        skala_usaha=row.get("skala_usaha", "Mikro"),
                        status=row.get("status", "Aktif"),
                        alamat=row.get("alamat", ""),
                        no_hp=row.get("no_hp", ""),
                        jam_operasional=row.get("jam_operasional", "08:00 - 21:00"),
                        latitude=lat,
                        longitude=lng,
                        omzet_bulanan=omzet,
                        jumlah_karyawan=kar,
                        tahun_berdiri=thn,
                        nib=row.get("nib", ""),
                        deskripsi=row.get("deskripsi", ""),
                    )
                    self._umkm_repo.create(entity)
                    result.inserted += 1
                except Exception as exc:
                    result.skipped += 1
                    result.errors.append(f"Baris {row_num}: {exc}")
        return result
