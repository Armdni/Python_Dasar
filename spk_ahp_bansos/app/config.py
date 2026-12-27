"""Konfigurasi pusat aplikasi PeduliBoard (SPK AHP Penerima Bantuan Sosial)."""

from pathlib import Path

APP_NAME = "PeduliBoard"
APP_SUBTITLE = "SPK AHP Penerima Bantuan Sosial"
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "spk_bansos.db"

KUOTA_DEFAULT = 5
INSTANSI_DEFAULT = "Desa Sukamaju"
KEPALA_DEFAULT = "Kepala Desa Sukamaju"

# ---------------------------------------------------------------------------
# Palet warna "soft modern" (terinspirasi dari dashboard MedBoard)
# ---------------------------------------------------------------------------
WARNA = {
    "latar": "#EEF4F8",
    "kartu": "#FFFFFF",
    "garis": "#E3EDF4",
    "teal": "#4DB8C4",
    "teal_tua": "#2B8B98",
    "teal_muda": "#E3F5F7",
    "teal_hover": "#43AEBA",
    "biru": "#8FB4F2",
    "biru_tua": "#4E7FD6",
    "biru_muda": "#EAF2FE",
    "kuning": "#F6C56E",
    "kuning_muda": "#FDF3E1",
    "oranye_teks": "#C07A1C",
    "oranye_muda": "#FFF1DE",
    "hijau_muda": "#E2F7EE",
    "hijau_teks": "#1E9E6A",
    "merah_muda": "#FDECEC",
    "merah_teks": "#D9534F",
    "teks": "#22313F",
    "teks_lembut": "#7C8DA0",
    "teks_redup": "#A9B8C6",
    "latar_bar": "#EAF1F6",
}

FONT_KELUARGA = "Segoe UI"

# ---------------------------------------------------------------------------
# 10 kriteria penilaian penerima manfaat bantuan sosial
#
# Setiap kriteria memiliki:
#   key       : identitas unik (dipakai di database & data alternatif)
#   nama      : nama kriteria yang tampil di aplikasi
#   singkat   : label pendek untuk header matriks AHP
#   tipe      : "Benefit" (nilai dasar makin besar -> skor makin tinggi)
#               "Cost"    (nilai dasar makin besar -> skor makin rendah)
#   jenis     : "angka" (input numerik) atau "pilihan" (opsi kategorikal)
#   pilihan   : daftar (label, nilai dasar 1-5) untuk kriteria kategorikal
# ---------------------------------------------------------------------------
SPESIFIKASI_KRITERIA = [
    {
        "key": "umur",
        "nama": "Umur",
        "singkat": "Umur",
        "tipe": "Benefit",
        "deskripsi": "Semakin lanjut usia, semakin rentan secara ekonomi dan kesehatan.",
        "jenis": "angka",
        "satuan": "tahun",
        "min": 15,
        "max": 100,
        "contoh": "58",
    },
    {
        "key": "pekerjaan",
        "nama": "Pekerjaan",
        "singkat": "Pekerjaan",
        "tipe": "Cost",
        "deskripsi": "Semakin mapan pekerjaan seseorang, semakin kecil prioritas bantuannya.",
        "jenis": "pilihan",
        "pilihan": [
            ("Tidak Bekerja", 1),
            ("Buruh/Petani/Nelayan", 2),
            ("Wirausaha", 3),
            ("Karyawan Swasta", 4),
            ("PNS/TNI/Polri", 5),
        ],
    },
    {
        "key": "status_perkawinan",
        "nama": "Status Perkawinan",
        "singkat": "Status Kawin",
        "tipe": "Benefit",
        "deskripsi": "Status cerai (terutama cerai mati) lebih rentan sebagai orang tua tunggal.",
        "jenis": "pilihan",
        "pilihan": [
            ("Belum Menikah", 1),
            ("Menikah", 2),
            ("Cerai Hidup", 4),
            ("Cerai Mati", 5),
        ],
    },
    {
        "key": "pendapatan",
        "nama": "Pendapatan",
        "singkat": "Pendapatan",
        "tipe": "Cost",
        "deskripsi": "Pendapatan bulanan kepala keluarga (dalam rupiah).",
        "jenis": "angka",
        "satuan": "Rp/bulan",
        "min": 0,
        "max": 100_000_000,
        "contoh": "850000",
    },
    {
        "key": "desil",
        "nama": "Desil",
        "singkat": "Desil",
        "tipe": "Cost",
        "deskripsi": "Desil kesejahteraan DTKS: 1 = termiskin, 10 = terkaya.",
        "jenis": "angka",
        "satuan": "desil (1-10)",
        "min": 1,
        "max": 10,
        "contoh": "2",
    },
    {
        "key": "kondisi_rumah",
        "nama": "Kondisi Rumah",
        "singkat": "Rumah",
        "tipe": "Cost",
        "deskripsi": "Kondisi fisik tempat tinggal keluarga.",
        "jenis": "pilihan",
        "pilihan": [
            ("Rusak Berat", 1),
            ("Rusak Sedang", 2),
            ("Rusak Ringan", 3),
            ("Layak", 4),
            ("Sangat Layak", 5),
        ],
    },
    {
        "key": "tanggungan",
        "nama": "Jumlah Tanggungan",
        "singkat": "Tanggungan",
        "tipe": "Benefit",
        "deskripsi": "Banyaknya anggota keluarga yang menjadi tanggungan.",
        "jenis": "angka",
        "satuan": "orang",
        "min": 0,
        "max": 20,
        "contoh": "4",
    },
    {
        "key": "pendidikan",
        "nama": "Pendidikan",
        "singkat": "Pendidikan",
        "tipe": "Cost",
        "deskripsi": "Jenjang pendidikan terakhir. Pendidikan rendah diprioritaskan.",
        "jenis": "pilihan",
        "pilihan": [
            ("Tidak Sekolah", 1),
            ("SD/Sederajat", 2),
            ("SMP/Sederajat", 3),
            ("SMA/SMK", 4),
            ("Diploma/Sarjana", 5),
        ],
    },
    {
        "key": "aset",
        "nama": "Aset",
        "singkat": "Aset",
        "tipe": "Cost",
        "deskripsi": "Kepemilikan aset berharga keluarga.",
        "jenis": "pilihan",
        "pilihan": [
            ("Tidak Memiliki Aset", 1),
            ("Motor", 2),
            ("Motor & Elektronik", 3),
            ("Mobil", 4),
            ("Mobil & Tanah/Bangunan", 5),
        ],
    },
    {
        "key": "disabilitas",
        "nama": "Disabilitas",
        "singkat": "Disabilitas",
        "tipe": "Benefit",
        "deskripsi": "Penyandang disabilitas memiliki kebutuhan bantuan yang lebih tinggi.",
        "jenis": "pilihan",
        "pilihan": [
            ("Tidak Disabilitas", 1),
            ("Disabilitas Ringan", 3),
            ("Disabilitas Berat", 5),
        ],
    },
]

SPEK_BY_KEY = {item["key"]: item for item in SPESIFIKASI_KRITERIA}

# Nilai preferensi contoh untuk tombol "Isi Matriks Contoh" (urutan sama dengan
# SPESIFIKASI_KRITERIA). Rasio antar nilai dibulatkan ke skala Saaty 1-9 sehingga
# menghasilkan matriks yang konsisten (CR < 0,1).
CONTOH_PREFERENSI = [2, 3, 2, 9, 8, 6, 4, 3, 5, 3]

# ---------------------------------------------------------------------------
# Data dummy untuk demonstrasi / pengujian sekali klik
# ---------------------------------------------------------------------------
DATA_DUMMY = [
    {"nik": "3201016805740001", "nama": "Siti Aminah", "umur": 68, "pekerjaan": "Tidak Bekerja", "status_perkawinan": "Cerai Mati", "pendapatan": 450000, "desil": 1, "kondisi_rumah": "Rusak Berat", "tanggungan": 2, "pendidikan": "Tidak Sekolah", "aset": "Tidak Memiliki Aset", "disabilitas": "Disabilitas Ringan"},
    {"nik": "3201011503810002", "nama": "Budi Santoso", "umur": 45, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Menikah", "pendapatan": 1200000, "desil": 2, "kondisi_rumah": "Rusak Sedang", "tanggungan": 4, "pendidikan": "SD/Sederajat", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201015409740003", "nama": "Sumarni", "umur": 52, "pekerjaan": "Tidak Bekerja", "status_perkawinan": "Cerai Hidup", "pendapatan": 600000, "desil": 1, "kondisi_rumah": "Rusak Berat", "tanggungan": 3, "pendidikan": "Tidak Sekolah", "aset": "Tidak Memiliki Aset", "disabilitas": "Disabilitas Berat"},
    {"nik": "3201012206880004", "nama": "Agus Setiawan", "umur": 38, "pekerjaan": "Wirausaha", "status_perkawinan": "Menikah", "pendapatan": 2500000, "desil": 5, "kondisi_rumah": "Rusak Ringan", "tanggungan": 3, "pendidikan": "SMA/SMK", "aset": "Motor & Elektronik", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201015712850005", "nama": "Dewi Lestari", "umur": 41, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Cerai Hidup", "pendapatan": 900000, "desil": 3, "kondisi_rumah": "Rusak Sedang", "tanggungan": 3, "pendidikan": "SMP/Sederajat", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201011204520006", "nama": "Slamet Riyadi", "umur": 74, "pekerjaan": "Tidak Bekerja", "status_perkawinan": "Menikah", "pendapatan": 700000, "desil": 2, "kondisi_rumah": "Rusak Sedang", "tanggungan": 2, "pendidikan": "SD/Sederajat", "aset": "Tidak Memiliki Aset", "disabilitas": "Disabilitas Berat"},
    {"nik": "3201016508910007", "nama": "Nurhayati", "umur": 35, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Menikah", "pendapatan": 800000, "desil": 2, "kondisi_rumah": "Rusak Ringan", "tanggungan": 5, "pendidikan": "SD/Sederajat", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201011810770008", "nama": "Joko Purwanto", "umur": 49, "pekerjaan": "Karyawan Swasta", "status_perkawinan": "Menikah", "pendapatan": 3200000, "desil": 7, "kondisi_rumah": "Layak", "tanggungan": 3, "pendidikan": "SMA/SMK", "aset": "Mobil", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201014310650009", "nama": "Painem", "umur": 61, "pekerjaan": "Tidak Bekerja", "status_perkawinan": "Cerai Mati", "pendapatan": 300000, "desil": 1, "kondisi_rumah": "Rusak Berat", "tanggungan": 1, "pendidikan": "Tidak Sekolah", "aset": "Tidak Memiliki Aset", "disabilitas": "Disabilitas Ringan"},
    {"nik": "3201012501970010", "nama": "Rudi Hartono", "umur": 29, "pekerjaan": "Wirausaha", "status_perkawinan": "Belum Menikah", "pendapatan": 1800000, "desil": 4, "kondisi_rumah": "Rusak Ringan", "tanggungan": 1, "pendidikan": "Diploma/Sarjana", "aset": "Motor & Elektronik", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201010205930011", "nama": "Wati Suryani", "umur": 33, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Menikah", "pendapatan": 1000000, "desil": 2, "kondisi_rumah": "Rusak Sedang", "tanggungan": 4, "pendidikan": "SMP/Sederajat", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201011011700012", "nama": "Bambang Sutrisno", "umur": 56, "pekerjaan": "PNS/TNI/Polri", "status_perkawinan": "Menikah", "pendapatan": 4500000, "desil": 8, "kondisi_rumah": "Sangat Layak", "tanggungan": 2, "pendidikan": "Diploma/Sarjana", "aset": "Mobil & Tanah/Bangunan", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201014709820013", "nama": "Kartini", "umur": 44, "pekerjaan": "Tidak Bekerja", "status_perkawinan": "Cerai Hidup", "pendapatan": 500000, "desil": 1, "kondisi_rumah": "Rusak Berat", "tanggungan": 5, "pendidikan": "Tidak Sekolah", "aset": "Tidak Memiliki Aset", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201010909990014", "nama": "Hendra Wijaya", "umur": 27, "pekerjaan": "Karyawan Swasta", "status_perkawinan": "Belum Menikah", "pendapatan": 2800000, "desil": 6, "kondisi_rumah": "Layak", "tanggungan": 0, "pendidikan": "Diploma/Sarjana", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201010508560015", "nama": "Marni", "umur": 70, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Cerai Mati", "pendapatan": 650000, "desil": 1, "kondisi_rumah": "Rusak Sedang", "tanggungan": 3, "pendidikan": "SD/Sederajat", "aset": "Tidak Memiliki Aset", "disabilitas": "Disabilitas Ringan"},
    {"nik": "3201011510950016", "nama": "Dedi Kurniawan", "umur": 31, "pekerjaan": "Wirausaha", "status_perkawinan": "Menikah", "pendapatan": 1500000, "desil": 3, "kondisi_rumah": "Rusak Ringan", "tanggungan": 2, "pendidikan": "SMA/SMK", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201015807870017", "nama": "Yanti Susanti", "umur": 39, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Cerai Hidup", "pendapatan": 750000, "desil": 2, "kondisi_rumah": "Rusak Sedang", "tanggungan": 4, "pendidikan": "SD/Sederajat", "aset": "Motor", "disabilitas": "Tidak Disabilitas"},
    {"nik": "3201011212610018", "nama": "Sukarno", "umur": 65, "pekerjaan": "Buruh/Petani/Nelayan", "status_perkawinan": "Menikah", "pendapatan": 550000, "desil": 1, "kondisi_rumah": "Rusak Berat", "tanggungan": 2, "pendidikan": "SD/Sederajat", "aset": "Tidak Memiliki Aset", "disabilitas": "Disabilitas Berat"},
]
