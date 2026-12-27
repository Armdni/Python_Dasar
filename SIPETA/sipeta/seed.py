"""Data referensi wilayah & generator data contoh UMKM Kota Pematangsiantar."""

from __future__ import annotations

import random
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

# ---------------------------------------------------------------------------
# Master wilayah: 8 kecamatan, 53 kelurahan (referensi Permendagri)
# ---------------------------------------------------------------------------
KECAMATAN = [
    (1, "Siantar Barat", 2.9558, 99.0585),
    (2, "Siantar Timur", 2.9575, 99.0778),
    (3, "Siantar Selatan", 2.9452, 99.0692),
    (4, "Siantar Utara", 2.9685, 99.0640),
    (5, "Siantar Marihat", 2.9375, 99.0772),
    (6, "Siantar Marimbun", 2.9742, 99.0722),
    (7, "Siantar Martoba", 2.9348, 99.0588),
    (8, "Siantar Sitalasari", 2.9790, 99.0892),
]

KELURAHAN = {
    "Siantar Barat": ["Banjar", "Bantan", "Dwikora", "Proklamasi", "Simarito",
                      "Sipinggol-pinggol", "Teladan", "Timbang Galung"],
    "Siantar Timur": ["Asuhan", "Merdeka", "Kebun Sayur", "Pahlawan", "Pardomuan",
                      "Siopat Suhu", "Tomuan"],
    "Siantar Selatan": ["Aek Nauli", "Karo", "Kristen", "Martimbang", "Simalungun", "Toba"],
    "Siantar Utara": ["Bane", "Baru", "Kahean", "Martoba", "Melayu",
                      "Sigulang-gulang", "Sukadame"],
    "Siantar Marihat": ["Baringin Pancur Nauli", "Mekar Nauli", "Pardamean",
                        "Parhorasan Nauli", "Sukamaju", "Sukamakmur", "Sukaraja"],
    "Siantar Marimbun": ["Marihat Jaya", "Nagahuta", "Nagahuta Timur",
                         "Pematang Marihat", "Simarimbun", "Tong Marimbun"],
    "Siantar Martoba": ["Nagapita", "Nagapitu", "Pondok Sayur", "Sumber Jaya",
                        "Tambun Nabolon", "Tanjung Pinggir", "Tanjung Tongah"],
    "Siantar Sitalasari": ["Bah Kapul", "Bah Sorma", "Bukit Sofa", "Gurilla", "Setia Negara"],
}

KATEGORI = [
    ("Kuliner", "#F2994A"),
    ("Fashion", "#E56B9F"),
    ("Kerajinan", "#8B7CF6"),
    ("Jasa", "#4C9FF0"),
    ("Perdagangan", "#20A2A0"),
    ("Pertanian", "#4FB477"),
    ("Kesehatan", "#E8616D"),
]

DEMO_USERS = [
    ("admin", "Admin SIPETA", "admin", "admin123"),
    ("operator", "Operator Pendataan", "operator", "operator123"),
    ("pimpinan", "Kepala Dinas", "pimpinan", "pimpinan123"),
]

PENGATURAN_AWAL = {
    "nama_instansi": "Dinas Koperasi, Usaha Kecil dan Menengah Kota Pematangsiantar",
    "alamat_instansi": "Kota Pematangsiantar, Sumatera Utara",
    "kepala_dinas": "Kepala Dinas Koperasi dan UKM",
    "tema": "Cerah",
}

# ---------------------------------------------------------------------------
# Bahan nama usaha per kategori
# ---------------------------------------------------------------------------
_NAME_BANK: dict[str, dict[str, list[str]]] = {
    "Kuliner": {
        "prefix": ["Kedai Kopi", "Warung Makan", "Rumah Makan", "Toko Kue", "Bakery",
                   "Mie Ayam", "Kedai Bakso", "Katering", "Jus Segar", "Gorengan"],
        "suffix": ["Siantar", "Horas", "Sidamanik", "Toba", "Bolon", "Keluarga", "Rasa",
                   "Dapur", "Simalungun", "Andaliman", "Marihat", "Pasar", "Bunda",
                   "Bintang", "Melati"],
        "produk": ["Kopi Sidamanik", "Bolu Siantar", "Sate Siantar", "Mie Sop",
                   "Sambal Andaliman", "Kue Bolu", "Bakso Sapi", "Jus Buah Segar"],
    },
    "Fashion": {
        "prefix": ["Butik", "Konveksi", "Toko Busana", "Aksesoris", "Batik Siantar",
                   "Rajut", "Sulam"],
        "suffix": ["Siantar", "Horas", "Modern", "Melati", "Kartini", "Bintang",
                   "Permata", "Indah", "Mewah", "Toba", "Cantik"],
        "produk": ["Kemeja Batik Siantar", "Konveksi Seragam", "Hijab", "Gaun Pesta",
                   "Pakaian Anak", "Kain Ulos"],
    },
    "Kerajinan": {
        "prefix": ["Kerajinan", "Ukiran", "Anyaman", "Souvenir", "Kriya"],
        "suffix": ["Simalungun", "Toba", "Horas", "Siantar", "Tangan", "Bambu", "Kayu",
                   "Etnik", "Kreatif", "Nusantara"],
        "produk": ["Ukiran Kayu", "Anyaman Bambu", "Souvenir Khas Siantar", "Tas Etnik",
                   "Hiasan Dinding"],
    },
    "Jasa": {
        "prefix": ["Servis Elektronik", "Laundry", "Bengkel", "Percetakan", "Fotokopi",
                   "Rental Komputer", "Jasa Kebersihan", "Ekspedisi"],
        "suffix": ["Siantar", "Horas", "Jaya", "Maju", "Lancar", "Bersih", "Cepat",
                   "Mandiri", "Prima", "Sejahtera", "Andalan"],
        "produk": ["Servis AC & Elektronik", "Laundry Kiloan", "Servis Motor",
                   "Cetak Digital", "Rental Laptop", "Ekspedisi Lokal"],
    },
    "Perdagangan": {
        "prefix": ["Toko Kelontong", "Toko Sembako", "Agen", "Toko Bangunan",
                   "Toko Pakaian", "Minimarket", "Toko Pupuk", "Toko Mainan"],
        "suffix": ["Siantar", "Murah", "Jaya", "Makmur", "Rezeki", "Keluarga", "Baru",
                   "Lancar", "Berkah", "Abadi", "Mandiri"],
        "produk": ["Sembako", "Bahan Bangunan", "Pupuk & Bibit", "Pakaian",
                   "Kebutuhan Harian", "Mainan Anak"],
    },
    "Pertanian": {
        "prefix": ["Kebun", "Usaha Tani", "Pembibitan", "Toko Pertanian", "Peternakan"],
        "suffix": ["Sidamanik", "Toba", "Horas", "Marihat", "Subur", "Hijau", "Makmur",
                   "Siantar", "Sejahtera", "Lestari"],
        "produk": ["Kopi Robusta", "Bibit Tanaman", "Buah Segar", "Telur Ayam",
                   "Pupuk Organik", "Sayuran Hidroponik"],
    },
    "Kesehatan": {
        "prefix": ["Apotek", "Klinik", "Praktik Bidan", "Salon", "Spa",
                   "Klinik Kecantikan", "Toko Obat"],
        "suffix": ["Siantar", "Sehat", "Cantik", "Ayu", "Medika", "Farma", "Prima",
                   "Harmoni", "Horas", "Bunda", "Glow"],
        "produk": ["Obat & Vitamin", "Pemeriksaan Umum", "Perawatan Wajah", "Terapi Spa",
                   "Alat Kesehatan", "Konsultasi Gizi"],
    },
}

_CATEGORY_WEIGHTS = {
    "Kuliner": 24, "Perdagangan": 20, "Jasa": 16, "Fashion": 12,
    "Kerajinan": 10, "Pertanian": 9, "Kesehatan": 9,
}

_KECAMATAN_BOBOT = [16, 14, 10, 12, 11, 9, 12, 12]  # total 96 UMKM

_PEMILIK = [
    "Budi Santoso", "Rina Simanjuntak", "Andi Siregar", "Marlina Turnip",
    "Dedi Situmeang", "Evi Sinaga", "Joko Purba", "Sari Damanik",
    "Tigor Hutapea", "Nina Sembiring", "Rudi Saragih", "Lestari Manurung",
    "Hendra Sihombing", "Yuni Tambunan", "Fajar Nasution", "Dewi Harianja",
    "Rinaldi Panjaitan", "Novita Hutagalung", "Ahmad Fauzi", "Sri Wahyuni",
    "Bambang Sinambela", "Romauli Gultom", "Ivan Siahaan", "Mega Purba",
]


def _random_created_at(rng: random.Random, now: datetime) -> datetime:
    """Sebaran tanggal pendataan 5 tahun terakhir, condong ke tahun berjalan."""
    years = [now.year - 4, now.year - 3, now.year - 2, now.year - 1, now.year]
    year = rng.choices(years, weights=[14, 17, 20, 20, 25], k=1)[0]
    if year == now.year:
        start = datetime(year, 1, 2, 8, 0)
        end = max(start + timedelta(hours=2), now - timedelta(hours=rng.randint(1, 96)))
    else:
        start = datetime(year, 1, 2, 8, 0)
        end = datetime(year, 12, 28, 17, 0)
    delta = end - start
    seconds = rng.randint(0, max(0, int(delta.total_seconds())))
    return start + timedelta(seconds=seconds)


def build_seed_umkm(kecamatan_rows: list[Any], kelurahan_rows: list[Any],
                    kategori_rows: list[Any], seed: int = 2026) -> list[dict]:
    """Hasilkan data contoh UMKM yang realistis dan terdistribusi."""

    rng = random.Random(seed)
    now = datetime.now()

    kecamatan_rows = sorted(kecamatan_rows, key=lambda r: r["id"])
    kel_by_kec: dict[int, list[Any]] = defaultdict(list)
    for row in kelurahan_rows:
        kel_by_kec[int(row["kecamatan_id"])].append(row)
    kat_by_nama = {row["nama"]: row for row in kategori_rows}

    used_names: set[str] = set()
    records: list[dict] = []
    counter = 0

    for idx, kec in enumerate(kecamatan_rows):
        jumlah = _KECAMATAN_BOBOT[idx % len(_KECAMATAN_BOBOT)]
        kelurahan_list = kel_by_kec[int(kec["id"])]
        for _ in range(jumlah):
            counter += 1
            kategori = rng.choices(list(_CATEGORY_WEIGHTS), weights=list(_CATEGORY_WEIGHTS.values()), k=1)[0]
            bank = _NAME_BANK[kategori]

            nama = ""
            for _attempt in range(60):
                candidate = f"{rng.choice(bank['prefix'])} {rng.choice(bank['suffix'])}"
                if candidate not in used_names:
                    nama = candidate
                    break
            if not nama:
                nama = f"{rng.choice(bank['prefix'])} {rng.choice(bank['suffix'])} {counter}"
            used_names.add(nama)

            kel = rng.choice(kelurahan_list)
            produk = rng.choice(bank["produk"])

            skala = rng.choices(["Mikro", "Kecil", "Menengah"], weights=[62, 28, 10], k=1)[0]
            if skala == "Mikro":
                karyawan = rng.randint(1, 6)
                omzet = rng.randint(15, 140) * 100_000
            elif skala == "Kecil":
                karyawan = rng.randint(6, 22)
                omzet = rng.randint(150, 1400) * 100_000
            else:
                karyawan = rng.randint(22, 90)
                omzet = rng.randint(1500, 7800) * 100_000

            created = _random_created_at(rng, now)
            tahun_berdiri = max(1992, created.year - rng.randint(0, 18))
            status = "Nonaktif" if rng.random() < 0.12 else "Aktif"

            lat = min(2.993, max(2.925, float(kec["latitude"]) + rng.uniform(-0.0075, 0.0075)))
            lon = min(99.105, max(99.033, float(kec["longitude"]) + rng.uniform(-0.0085, 0.0085)))

            alamat = f"Jl. {rng.choice(['Sudirman', 'Sisingamangaraja', 'Veteran', 'Merdeka', 'Diponegoro', 'Sutomo', 'WR Supratman', 'Melanthon Siregar', 'Asahan', 'Tomuan'])} No. {rng.randint(1, 120)}"

            deskripsi = (
                f"{nama} adalah usaha {kategori.lower()} milik {rng.choice(_PEMILIK)} yang melayani "
                f"warga Kelurahan {kel['nama']} dan sekitarnya dengan produk unggulan {produk}."
            )

            records.append({
                "nama_usaha": nama,
                "pemilik": rng.choice(_PEMILIK),
                "nik": f"1272{rng.randint(0, 10**12 - 1):012d}",
                "no_hp": f"08{rng.choice(['13', '21', '22', '52', '53', '61', '62', '63', '77', '81'])}{rng.randint(0, 10**8 - 1):08d}",
                "kategori_id": int(kat_by_nama[kategori]["id"]),
                "kecamatan_id": int(kec["id"]),
                "kelurahan_id": int(kel["id"]),
                "alamat": alamat,
                "latitude": round(lat, 6),
                "longitude": round(lon, 6),
                "skala": skala,
                "status": status,
                "tahun_berdiri": tahun_berdiri,
                "jumlah_karyawan": karyawan,
                "omzet": float(omzet),
                "produk_unggulan": produk,
                "deskripsi": deskripsi,
                "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
                "updated_at": created.strftime("%Y-%m-%d %H:%M:%S"),
            })

    return records
