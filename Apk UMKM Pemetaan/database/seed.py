"""Seeding data awal autentik Kota Pematangsiantar (8 Kecamatan, 8 Kategori, 42 UMKM Demo)."""

from __future__ import annotations

import hashlib
import os
from typing import Dict, List, Tuple

import config
from database.connection import DatabaseManager
from database.repositories import (
    ActivityLogRepository,
    KategoriRepository,
    SettingsRepository,
    UMKMRepository,
    UserRepository,
    WilayahRepository,
)
from models.activity_log import ActivityLog
from models.kategori import KategoriUsaha
from models.umkm import UMKM
from models.user import Role, User
from models.wilayah import Kecamatan


def _hash_password_simple(password: str) -> str:
    """Hash PBKDF2-HMAC-SHA256 konsisten dengan AuthService."""
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"pbkdf2_sha256$120000${salt}${dk.hex()}"


DEFAULT_KATEGORI: List[Tuple[str, str, str, str]] = [
    ("Kuliner & Minuman", "#EF4444", "utensils", "Warung makan, restoran, roti khas, dan jajanan lokal."),
    ("Kopi & Kafe", "#92400E", "coffee", "Kedai kopi tradisional, roastery, dan kafe modern Siantar."),
    ("Oleh-Oleh & Snack", "#F59E0B", "gift", "Makanan ringan, keripik, roti, dan buah tangan khas."),
    ("Fashion & Ulos", "#EC4899", "shirt", "Butik pakaian, konveksi, dan pengrajin tenun ulos."),
    ("Kerajinan & Souvenir", "#8B5CF6", "sparkles", "Anyaman, ukiran, dan cendera mata khas Simalungun/Batak."),
    ("Jasa & Bengkel", "#0EA5E9", "wrench", "Servis kendaraan, laundry, percetakan, dan jasa harian."),
    ("Perdagangan & Sembako", "#10B981", "shopping-bag", "Toko kelontong, grosir, dan kebutuhan rumah tangga."),
    ("Pertanian & Agribisnis", "#14B8A6", "leaf", "Bibit tanaman, hasil kebun, pupuk, dan hidroponik."),
]

# 8 Kecamatan resmi Kota Pematangsiantar beserta koordinat pusat perkiraan
DEFAULT_KECAMATAN: List[Tuple[str, str, int, float, float, float]] = [
    ("Siantar Barat", "21111", 8, 2.9618, 99.0558, 3.21),
    ("Siantar Timur", "21131", 7, 2.9625, 99.0752, 4.52),
    ("Siantar Utara", "21141", 7, 2.9765, 99.0672, 3.65),
    ("Siantar Selatan", "21121", 6, 2.9488, 99.0630, 2.02),
    ("Siantar Marihat", "21129", 7, 2.9362, 99.0748, 7.83),
    ("Siantar Marimbun", "21128", 6, 2.9228, 99.0585, 18.01),
    ("Siantar Sitalasari", "21139", 5, 2.9465, 99.0368, 22.72),
    ("Siantar Martoba", "21137", 7, 2.9895, 99.0865, 18.02),
]

# 42 data UMKM representatif (nama & kontak simulasi/dummy untuk keperluan tugas kuliah)
SEED_UMKM_DATA: List[Tuple] = [
    # (kode, nama, pemilik, kategori, kecamatan, skala, alamat, kelurahan, hp, jam, status, lat, lng, omzet, karyawan, tahun, nib, tgl_input, deskripsi)
    ("PS-001", "Kedai Kopi Merdeka Heritage", "Hendra Wijaya", "Kopi & Kafe", "Siantar Barat", "Menengah", "Jl. Merdeka No. 112", "Dwikora", "0812-0000-1001", "06:30 - 22:00", "Aktif", 2.9601, 99.0641, 48000000, 12, 2008, "9120001001", "2026-01-12", "Kedai kopi klasik bergaya kopitiam Siantar dengan racikan robusta lokal."),
    ("PS-002", "Roti & Bakery Siantar Jaya", "Surya Dharma", "Oleh-Oleh & Snack", "Siantar Barat", "Menengah", "Jl. Sutomo No. 88", "Proklamasi", "0812-0000-1002", "07:00 - 21:00", "Aktif", 2.9587, 99.0623, 62000000, 16, 2005, "9120001002", "2026-01-18", "Bakery legendaris memproduksi roti manis isi selai srikaya dan cokelat."),
    ("PS-003", "Warung Mie Pansit Horas", "Lina Susanti", "Kuliner & Minuman", "Siantar Barat", "Kecil", "Jl. Bandung No. 24", "Dwikora", "0812-0000-1003", "08:00 - 17:00", "Aktif", 2.9612, 99.0604, 24500000, 6, 2016, "9120001003", "2026-01-25", "Menyajikan mie pansit khas Siantar halal dengan kaldu rempah gurih."),
    ("PS-004", "Galeri Ulos Harapan Dame", "Rosdiana Simanjuntak", "Fashion & Ulos", "Siantar Barat", "Kecil", "Jl. Kartini No. 45", "Timbang Galung", "0812-0000-1004", "09:00 - 19:00", "Aktif", 2.9638, 99.0518, 19500000, 4, 2018, "9120001004", "2026-02-04", "Menjual kain ulos tenun tangan, songket, dan busana etnik Batak-Simalungun."),
    ("PS-005", "Percetakan & Sablon Prima", "Budi Santoso", "Jasa & Bengkel", "Siantar Barat", "Kecil", "Jl. Cokroaminoto No. 57", "Baru", "0812-0000-1005", "08:30 - 18:00", "Aktif", 2.9652, 99.0589, 21000000, 5, 2015, "9120001005", "2026-02-11", "Jasa cetak undangan, banner, stiker kemasan UMKM, dan sablon kaos."),
    ("PS-006", "Toko Sembako Berkah Pagi", "Ahmad Fauzi", "Perdagangan & Sembako", "Siantar Barat", "Mikro", "Jl. Wahidin No. 19", "Bantan", "0812-0000-1006", "06:00 - 20:00", "Aktif", 2.9646, 99.0542, 11500000, 2, 2019, "9120001006", "2026-02-19", "Menyediakan kebutuhan pokok harian dengan harga bersahabat."),

    ("PS-007", "Simalungun Coffee Roastery", "Johannes Purba", "Kopi & Kafe", "Siantar Timur", "Kecil", "Jl. Sangnawaluh No. 32", "Siopat Suhu", "0812-0000-1007", "09:00 - 23:00", "Aktif", 2.9634, 99.0802, 29000000, 7, 2021, "9120001007", "2026-02-26", "Roastery biji kopi arabika & robusta dataran tinggi Simalungun."),
    ("PS-008", "Rumah Makan Andalan Timur", "Maruli Sinaga", "Kuliner & Minuman", "Siantar Timur", "Kecil", "Jl. Ahmad Yani No. 142", "Asuhan", "0812-0000-1008", "10:00 - 22:00", "Aktif", 2.9668, 99.0736, 27500000, 8, 2014, "9120001008", "2026-03-03", "Restoran keluarga dengan menu ikan bakar, ayam napinadar halal, dan jus segar."),
    ("PS-009", "Oleh-Oleh Ting-Ting & Kacang", "Mei Ling Tan", "Oleh-Oleh & Snack", "Siantar Timur", "Menengah", "Jl. Sutomo Ujung No. 201", "Pahlawan", "0812-0000-1009", "08:00 - 20:30", "Aktif", 2.9598, 99.0715, 42000000, 11, 2010, "9120001009", "2026-03-10", "Pusat oleh-oleh khas Siantar: ting-ting, teng-teng, dan keripik pisang."),
    ("PS-010", "Studio Jahit & Kebaya Cantik", "Rini Andriani", "Fashion & Ulos", "Siantar Timur", "Mikro", "Jl. Pattimura No. 63", "Tomuan", "0812-0000-1010", "09:00 - 17:30", "Aktif", 2.9569, 99.0778, 9800000, 3, 2020, "9120001010", "2026-03-17", "Menerima jahit kebaya modern, seragam komunitas, dan modifikasi kain etnik."),
    ("PS-011", "Bengkel Motor Mandiri Jaya", "Rizky Pratama", "Jasa & Bengkel", "Siantar Timur", "Mikro", "Jl. Melanthon Siregar No. 14", "Sukaraja", "0812-0000-1011", "08:00 - 18:00", "Perlu Verifikasi", 2.9551, 99.0825, 13000000, 3, 2017, "", "2026-03-22", "Servis rutin sepeda motor, ganti oli, dan penjualan suku cadang."),
    ("PS-012", "Grosir Minuman & Snack Timur", "Hendra Gunawan", "Perdagangan & Sembako", "Siantar Timur", "Menengah", "Jl. Sangnawaluh No. 98", "Siopat Suhu", "0812-0000-1012", "07:30 - 19:00", "Aktif", 2.9679, 99.0844, 58000000, 9, 2012, "9120001012", "2026-04-02", "Distributor minuman kemasan dan makanan ringan untuk warung sekitar."),

    ("PS-013", "Warung Soto & Kopi Pagi Utara", "Siti Rahmawati", "Kuliner & Minuman", "Siantar Utara", "Mikro", "Jl. Sisingamangaraja No. 78", "Bane", "0812-0000-1013", "06:30 - 15:00", "Aktif", 2.9742, 99.0645, 12800000, 3, 2019, "9120001013", "2026-04-08", "Menyajikan soto ayam rempah, lontong sayur, dan kopi tubruk pagi."),
    ("PS-014", "Martoba Craft & Souvenir", "Dedi Kurniawan", "Kerajinan & Souvenir", "Siantar Utara", "Mikro", "Jl. Medan KM 2.5", "Sigulang-gulang", "0812-0000-1014", "09:00 - 18:00", "Aktif", 2.9802, 99.0704, 8500000, 2, 2022, "9120001014", "2026-04-15", "Kerajinan kayu mini rumah adat Bolon, gantungan kunci, dan plakat."),
    ("PS-015", "Laundry Kilat Bersih Wangi", "Fitri Handayani", "Jasa & Bengkel", "Siantar Utara", "Mikro", "Jl. Patuan Anggi No. 41", "Baru", "0812-0000-1015", "07:30 - 20:00", "Aktif", 2.9708, 99.0631, 9200000, 3, 2021, "9120001015", "2026-04-21", "Jasa cuci setrika kiloan express dan perawatan sepatu."),
    ("PS-016", "Toko Pakaian Anak Ceria", "Yuliana Siregar", "Fashion & Ulos", "Siantar Utara", "Kecil", "Jl. Vihara No. 50", "Melayu", "0812-0000-1016", "09:00 - 20:00", "Aktif", 2.9719, 99.0688, 17500000, 4, 2017, "9120001016", "2026-05-03", "Busana anak dan perlengkapan bayi berkualitas dengan harga terjangkau."),
    ("PS-017", "Keripik Singkong Balado Kita", "Nurbaiti Hasibuan", "Oleh-Oleh & Snack", "Siantar Utara", "Mikro", "Jl. Ade Irma Suryani No. 33", "Kahean", "0812-0000-1017", "08:00 - 17:00", "Aktif", 2.9781, 99.0619, 7600000, 2, 2020, "9120001017", "2026-05-11", "Produksi rumahan keripik singkong pedas manis kemasan standing pouch."),

    ("PS-018", "Kedai Kopi Toba View", "Tumpal Nababan", "Kopi & Kafe", "Siantar Selatan", "Kecil", "Jl. Gereja No. 58", "Kristen", "0812-0000-1018", "08:00 - 23:00", "Aktif", 2.9502, 99.0614, 26000000, 6, 2019, "9120001018", "2026-05-18", "Kafe santai anak muda dengan live acoustic akhir pekan dan kopi manual brew."),
    ("PS-019", "Kue Tradisional & Bolu Selatan", "Marni Hutapea", "Oleh-Oleh & Snack", "Siantar Selatan", "Mikro", "Jl. Sudirman No. 29", "Toba", "0812-0000-1019", "07:00 - 18:00", "Aktif", 2.9476, 99.0654, 14200000, 4, 2016, "9120001019", "2026-05-26", "Menjual bolu gulung, bika ambon mini, dan kue basah pesanan arisan."),
    ("PS-020", "Dapur Sehat Catering Siantar", "Dewi Lestari", "Kuliner & Minuman", "Siantar Selatan", "Kecil", "Jl. Pane No. 72", "Karombah", "0812-0000-1020", "07:00 - 19:00", "Aktif", 2.9522, 99.0672, 23800000, 7, 2018, "9120001020", "2026-06-04", "Layanan nasi kotak dan katering harian untuk kantor dan acara kampus."),
    ("PS-021", "Galeri Tenun Hiou Simalungun", "Dameria Saragih", "Kerajinan & Souvenir", "Siantar Selatan", "Kecil", "Jl. Diponegoro No. 66", "Aek Nauli", "0812-0000-1021", "09:00 - 18:00", "Aktif", 2.9449, 99.0609, 22400000, 5, 2015, "9120001021", "2026-06-12", "Pusat kain Hiou tradisional Simalungun dan tas etnik kombinasi kulit."),
    ("PS-022", "Service Elektronik & AC Cepat", "Fajar Nugroho", "Jasa & Bengkel", "Siantar Selatan", "Mikro", "Jl. M.H. Thamrin No. 12", "Simalungun", "0812-0000-1022", "08:00 - 17:30", "Tidak Aktif", 2.9511, 99.0581, 0, 1, 2020, "", "2026-06-20", "Jasa servis TV, kulkas, dan cuci AC panggilan (sedang renovasi lokasi)."),

    ("PS-023", "Kopi Kebun Marihat", "Sihar Gultom", "Kopi & Kafe", "Siantar Marihat", "Mikro", "Jl. Parapat No. 118", "Baringin Pancur", "0812-0000-1023", "07:00 - 21:00", "Aktif", 2.9384, 99.0706, 13400000, 3, 2021, "9120001023", "2026-06-28", "Kedai kopi pinggir jalan utama dengan pemandangan hijau khas Marihat."),
    ("PS-024", "Tani Sejahtera Hidroponik", "Arif Rahman", "Pertanian & Agribisnis", "Siantar Marihat", "Kecil", "Jl. Melanthon Siregar No. 180", "Pardamean", "0812-0000-1024", "07:00 - 17:00", "Aktif", 2.9355, 99.0804, 18900000, 4, 2020, "9120001024", "2026-07-06", "Sayuran hidroponik segar (selada, pakcoy, kangkung) dan instalasi NFT."),
    ("PS-025", "Warung Ayam Penyet Marihat", "Sri Wahyuni", "Kuliner & Minuman", "Siantar Marihat", "Mikro", "Jl. Marihat Jaya No. 25", "Sukaraja", "0812-0000-1025", "10:00 - 21:30", "Aktif", 2.9401, 99.0752, 10800000, 3, 2019, "9120001025", "2026-07-14", "Ayam penyet sambal terasi dadak dan minuman es teh tarik."),
    ("PS-026", "Toko Pupuk & Bibit Makmur", "Joko Susilo", "Pertanian & Agribisnis", "Siantar Marihat", "Kecil", "Jl. Saribu Dolok No. 40", "BP Nauli", "0812-0000-1026", "07:30 - 17:30", "Aktif", 2.9309, 99.0725, 25500000, 5, 2013, "9120001026", "2026-07-21", "Menyediakan bibit buah, pupuk organik, dan peralatan kebun."),
    ("PS-027", "Anyaman Pandan Kreatif", "Tiurmaida Panggabean", "Kerajinan & Souvenir", "Siantar Marihat", "Mikro", "Jl. Farel Pasaribu No. 88", "Sukamaju", "0812-0000-1027", "08:30 - 16:30", "Perlu Verifikasi", 2.9332, 99.0789, 5400000, 2, 2023, "", "2026-07-29", "Tikar, tas belanja, dan tempat tisu dari anyaman pandan alami."),

    ("PS-028", "Agrowisata Bibit & Bunga Marimbun", "Binsar Manullang", "Pertanian & Agribisnis", "Siantar Marimbun", "Kecil", "Jl. Parapat KM 5.5", "Tong Marimbun", "0812-0000-1028", "08:00 - 18:00", "Aktif", 2.9221, 99.0598, 22000000, 6, 2018, "9120001028", "2026-08-05", "Penjualan tanaman hias, media tanam, dan bibit kopi arabika."),
    ("PS-029", "Warung Bandrek & Pisang Goreng", "Eko Prasetyo", "Kuliner & Minuman", "Siantar Marimbun", "Mikro", "Jl. Parapat KM 4.2", "Simarimbun", "0812-0000-1029", "15:00 - 23:00", "Aktif", 2.9278, 99.0625, 8900000, 2, 2021, "9120001029", "2026-08-13", "Tempat persinggahan wisatawan rute Danau Toba dengan wedang jahe hangat."),
    ("PS-030", "Bengkel Las & Kanopi Marimbun", "Haryanto", "Jasa & Bengkel", "Siantar Marimbun", "Kecil", "Jl. Sidamanik No. 17", "Naga Huta", "0812-0000-1030", "08:00 - 17:00", "Aktif", 2.9196, 99.0512, 19800000, 5, 2016, "9120001030", "2026-08-20", "Pengerjaan pagar besi, kanopi rumah, dan teralis jendela."),
    ("PS-031", "Madu Hutan & Jamu Asli", "Ratna Sari", "Oleh-Oleh & Snack", "Siantar Marimbun", "Mikro", "Jl. Marihat Baris No. 9", "Pematang Marihat", "0812-0000-1031", "08:00 - 17:00", "Aktif", 2.9251, 99.0681, 10200000, 2, 2022, "9120001031", "2026-08-28", "Madu murni kemasan botol dan serbuk jahe merah instan."),
    ("PS-032", "Toko Tani & Pakan Ternak", "Pardamean Damanik", "Perdagangan & Sembako", "Siantar Marimbun", "Mikro", "Jl. Parapat KM 6", "Naga Huta Timur", "0812-0000-1032", "07:00 - 18:00", "Perlu Verifikasi", 2.9158, 99.0564, 14600000, 3, 2019, "", "2026-09-04", "Pakan ayam, ikan air tawar, dan perlengkapan peternak lokal."),

    ("PS-033", "Sentra Keripik Ubi Sitalasari", "Hotmaida Silalahi", "Oleh-Oleh & Snack", "Siantar Sitalasari", "Kecil", "Jl. Viyata Yudha No. 55", "Setia Negara", "0812-0000-1033", "08:00 - 17:30", "Aktif", 2.9482, 99.0412, 16800000, 5, 2017, "9120001033", "2026-09-12", "Produksi keripik ubi ungu dan talas gurih untuk toko oleh-oleh."),
    ("PS-034", "Kafe Taman Bah Kapul", "Kevin Panjaitan", "Kopi & Kafe", "Siantar Sitalasari", "Kecil", "Jl. Sisingamangaraja Barat No. 90", "Bah Kapul", "0812-0000-1034", "10:00 - 22:30", "Aktif", 2.9429, 99.0358, 24200000, 6, 2022, "9120001034", "2026-09-19", "Kafe bernuansa outdoor asri cocok untuk diskusi dan kerja laptop."),
    ("PS-035", "Pembibitan Jeruk & Alpukat", "Saut Marbun", "Pertanian & Agribisnis", "Siantar Sitalasari", "Kecil", "Jl. Gurilla No. 31", "Gurilla", "0812-0000-1035", "07:00 - 17:00", "Aktif", 2.9524, 99.0294, 21500000, 4, 2014, "9120001035", "2026-09-27", "Menyediakan bibit unggul bersertifikat untuk petani Siantar-Simalungun."),
    ("PS-036", "Konveksi Kaos Kampus Siantar", "Ronal Situmorang", "Fashion & Ulos", "Siantar Sitalasari", "Kecil", "Jl. Viyata Yudha No. 18", "Bukit Sofa", "0812-0000-1036", "09:00 - 18:00", "Aktif", 2.9508, 99.0445, 28000000, 8, 2019, "9120001036", "2026-10-05", "Melayani pembuatan jaket almamater, kaos event, dan seragam olahraga."),
    ("PS-037", "Swalayan Mini Sejahtera", "Indra Kusuma", "Perdagangan & Sembako", "Siantar Sitalasari", "Kecil", "Jl. Handayani No. 22", "Bah Sorma", "0812-0000-1037", "07:00 - 21:30", "Aktif", 2.9412, 99.0422, 31500000, 4, 2020, "9120001037", "2026-10-14", "Minimarket lokal menjual produk harian dan titipan UMKM sekitar."),

    ("PS-038", "Kuliner Bakso & Mie Ayam Martoba", "Slamet Riyadi", "Kuliner & Minuman", "Siantar Martoba", "Mikro", "Jl. Medan KM 5.2", "Naga Pita", "0812-0000-1038", "10:00 - 21:00", "Aktif", 2.9862, 99.0804, 15200000, 4, 2018, "9120001038", "2026-10-22", "Bakso urat sapi buatan sendiri dan mie ayam pangsit."),
    ("PS-039", "Kerajinan Kayu Jati Belanda", "Wahyu Hidayat", "Kerajinan & Souvenir", "Siantar Martoba", "Kecil", "Jl. Rakutta Sembiring No. 77", "Naga Pitu", "0812-0000-1039", "08:00 - 17:30", "Aktif", 2.9908, 99.0891, 20600000, 5, 2020, "9120001039", "2026-11-02", "Pembuatan rak kafe, meja belajar, dan box hampers dari kayu palet."),
    ("PS-040", "Grosir Beras & Sembako Utara", "Taufik Ismail", "Perdagangan & Sembako", "Siantar Martoba", "Menengah", "Jl. Medan KM 6.5", "Tambun Nabolon", "0812-0000-1040", "07:00 - 18:30", "Aktif", 2.9942, 99.0938, 72000000, 10, 2011, "9120001040", "2026-11-11", "Gudang beras lokal Simalungun dan distribusi sembako grosir."),
    ("PS-041", "Bengkel Mobil & Ban Martoba", "Hendrik Sianipar", "Jasa & Bengkel", "Siantar Martoba", "Kecil", "Jl. Medan KM 4.8", "Pondok Sayur", "0812-0000-1041", "08:00 - 18:00", "Aktif", 2.9835, 99.0772, 34000000, 6, 2015, "9120001041", "2026-11-23", "Spooring balancing, ganti ban, dan perawatan mesin mobil."),
    ("PS-042", "Fashion Hijab & Busana Muslimah", "Nadia Putri", "Fashion & Ulos", "Siantar Martoba", "Mikro", "Jl. Rakutta Sembiring No. 15", "Tanjung Tongah", "0812-0000-1042", "09:00 - 20:00", "Perlu Verifikasi", 2.9881, 99.0852, 11800000, 2, 2023, "", "2026-12-04", "Koleksi hijab voal, gamis modern, dan aksesoris fesyen."),
]


def seed_database(db: DatabaseManager, force_reset_umkm: bool = False) -> None:
    """Isi data awal jika tabel masih kosong (idempotent)."""
    kategori_repo = KategoriRepository(db)
    wilayah_repo = WilayahRepository(db)
    umkm_repo = UMKMRepository(db)
    user_repo = UserRepository(db)
    log_repo = ActivityLogRepository(db)
    settings_repo = SettingsRepository(db)

    # Pengaturan default
    defaults = {
        "theme": "light",
        "map_center_lat": str(config.DEFAULT_LAT),
        "map_center_lng": str(config.DEFAULT_LNG),
        "map_zoom": str(config.DEFAULT_ZOOM),
        "map_tile": "OpenStreetMap",
    }
    for k, v in defaults.items():
        if not settings_repo.get(k):
            settings_repo.set(k, v)

    # Seed Kategori
    existing_kat = kategori_repo.get_all()
    if not existing_kat:
        for nama, warna, ikon, desk in DEFAULT_KATEGORI:
            kategori_repo.create(
                KategoriUsaha(nama=nama, warna_marker=warna, ikon=ikon, deskripsi=desk)
            )
    kat_map: Dict[str, int] = {k.nama: k.id for k in kategori_repo.get_all() if k.id is not None}

    # Seed Kecamatan
    existing_kec = wilayah_repo.get_all()
    if not existing_kec:
        for nama, kode_pos, jml_kel, lat, lng, luas in DEFAULT_KECAMATAN:
            wilayah_repo.create(
                Kecamatan(
                    nama=nama,
                    kode_pos=kode_pos,
                    jumlah_kelurahan=jml_kel,
                    center_lat=lat,
                    center_lng=lng,
                    luas_km2=luas,
                )
            )
    kec_map: Dict[str, int] = {w.nama: w.id for w in wilayah_repo.get_all() if w.id is not None}

    # Seed Pengguna Demo
    if not user_repo.get_all():
        demo_users = [
            ("admin", "Administrator Dinas", Role.ADMIN, "admin123", "admin@pemetaan-siantar.demo"),
            ("surveyor", "Surveyor Lapangan", Role.SURVEYOR, "surveyor123", "surveyor@pemetaan-siantar.demo"),
            ("pimpinan", "Kepala Bidang UMKM", Role.PIMPINAN, "pimpinan123", "pimpinan@pemetaan-siantar.demo"),
        ]
        for uname, full_name, role, pwd, email in demo_users:
            user_repo.create(
                User(
                    username=uname,
                    nama_lengkap=full_name,
                    role=role,
                    password_hash=_hash_password_simple(pwd),
                    email=email,
                    aktif=True,
                )
            )

    # Seed UMKM
    if force_reset_umkm:
        conn = db.get_connection()
        with conn:
            conn.execute("DELETE FROM umkm")

    if umkm_repo.count_all() == 0:
        for row in SEED_UMKM_DATA:
            (
                kode,
                nama,
                pemilik,
                kat_nama,
                kec_nama,
                skala,
                alamat,
                kelurahan,
                hp,
                jam,
                status,
                lat,
                lng,
                omzet,
                karyawan,
                tahun,
                nib,
                tgl_input,
                deskripsi,
            ) = row
            umkm_repo.create(
                UMKM(
                    kode=kode,
                    nama_usaha=nama,
                    nama_pemilik=pemilik,
                    kategori_id=kat_map[kat_nama],
                    kecamatan_id=kec_map[kec_nama],
                    skala_usaha=skala,
                    alamat=alamat,
                    kelurahan=kelurahan,
                    no_hp=hp,
                    jam_operasional=jam,
                    status=status,
                    latitude=lat,
                    longitude=lng,
                    omzet_bulanan=omzet,
                    jumlah_karyawan=karyawan,
                    tahun_berdiri=tahun,
                    nib=nib,
                    deskripsi=deskripsi,
                    tanggal_input=tgl_input,
                )
            )
        log_repo.create(
            ActivityLog(
                username="system",
                aksi="SEED",
                modul="Database",
                keterangan=f"Inisialisasi {len(SEED_UMKM_DATA)} data UMKM Kota Pematangsiantar.",
            )
        )
