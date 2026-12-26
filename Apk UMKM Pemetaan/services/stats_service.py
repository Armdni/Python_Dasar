"""Layanan agregasi statistik & KPI Dashboard UMKM Kota Pematangsiantar."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from models.umkm import UMKM

_MONTH_NAMES = {
    "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
    "05": "Mei", "06": "Jun", "07": "Jul", "08": "Agu",
    "09": "Sep", "10": "Okt", "11": "Nov", "12": "Des",
}


@dataclass
class DashboardStats:
    """Kumpulan metrik ringkasan dashboard."""

    total_umkm: int = 0
    total_aktif: int = 0
    total_verifikasi: int = 0
    total_nonaktif: int = 0
    total_kecamatan: int = 0
    total_kategori: int = 0
    total_karyawan: int = 0
    total_omzet: float = 0.0
    rata_omzet: float = 0.0
    per_kecamatan: List[Tuple[str, int]] = field(default_factory=list)
    per_kategori: List[Tuple[str, int, str]] = field(default_factory=list)
    per_skala: Dict[str, int] = field(default_factory=dict)
    per_status: Dict[str, int] = field(default_factory=dict)
    tren_bulanan: List[Tuple[str, int]] = field(default_factory=list)
    omzet_per_kecamatan: List[Tuple[str, float]] = field(default_factory=list)


class StatsService:
    """Menghitung metrik KPI dan agregasi data untuk grafik & laporan."""

    @staticmethod
    def compute(items: List[UMKM]) -> DashboardStats:
        stats = DashboardStats()
        if not items:
            return stats

        stats.total_umkm = len(items)
        stats.total_aktif = sum(1 for u in items if u.status == "Aktif")
        stats.total_verifikasi = sum(1 for u in items if u.status == "Perlu Verifikasi")
        stats.total_nonaktif = sum(1 for u in items if u.status == "Tidak Aktif")
        stats.total_kecamatan = len({u.kecamatan_nama for u in items if u.kecamatan_nama})
        stats.total_kategori = len({u.kategori_nama for u in items if u.kategori_nama})
        stats.total_karyawan = sum(u.jumlah_karyawan for u in items)
        stats.total_omzet = sum(u.omzet_bulanan for u in items)
        stats.rata_omzet = stats.total_omzet / stats.total_umkm if stats.total_umkm else 0.0

        # Distribusi per kecamatan
        kec_counter: Counter[str] = Counter()
        omzet_kec: Dict[str, float] = defaultdict(float)
        kat_counter: Counter[str] = Counter()
        kat_colors: Dict[str, str] = {}
        skala_counter: Counter[str] = Counter()
        status_counter: Counter[str] = Counter()
        month_counter: Counter[str] = Counter()

        for u in items:
            kec = u.kecamatan_nama or "Tidak Diketahui"
            kec_counter[kec] += 1
            omzet_kec[kec] += u.omzet_bulanan

            kat = u.kategori_nama or "Lainnya"
            kat_counter[kat] += 1
            kat_colors[kat] = u.kategori_warna or "#0D9488"

            skala_counter[u.skala_usaha] += 1
            status_counter[u.status] += 1

            tgl = (u.tanggal_input or "")[:7]
            if len(tgl) == 7 and tgl[4] == "-":
                month_counter[tgl] += 1

        stats.per_kecamatan = kec_counter.most_common()
        stats.omzet_per_kecamatan = sorted(omzet_kec.items(), key=lambda x: x[1], reverse=True)
        stats.per_kategori = [
            (nama, jumlah, kat_colors.get(nama, "#0D9488"))
            for nama, jumlah in kat_counter.most_common()
        ]
        stats.per_skala = {
            "Mikro": skala_counter.get("Mikro", 0),
            "Kecil": skala_counter.get("Kecil", 0),
            "Menengah": skala_counter.get("Menengah", 0),
        }
        stats.per_status = {
            "Aktif": stats.total_aktif,
            "Perlu Verifikasi": stats.total_verifikasi,
            "Tidak Aktif": stats.total_nonaktif,
        }

        # Tren bulanan (kumulatif/per bulan urut waktu)
        sorted_months = sorted(month_counter.items())
        stats.tren_bulanan = [
            (f"{_MONTH_NAMES.get(m[5:7], m[5:7])} '{m[2:4]}", cnt)
            for m, cnt in sorted_months
        ]
        return stats
