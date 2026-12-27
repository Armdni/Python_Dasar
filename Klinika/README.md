# 🔬 Klinika — Clinic Management System

**Klinika** adalah aplikasi desktop manajemen klinik berbasis **Python berorientasi objek** dengan antarmuka modern, cerah, dan responsif (CustomTkinter + SQLite). Aplikasi mencakup alur kerja klinik sehari-hari: mulai dari login staf, pendaftaran pasien & antrean, pemeriksaan SOAP dokter, farmasi & stok obat, kasir/pembayaran, laporan & statistik, manajemen pengguna, hingga pencadangan database.

> Tagline: **Better Care. Brighter Lives.**

---

## ✨ Fitur Utama

| Halaman | Fitur |
| --- | --- |
| **Login** | Autentikasi username & password (hash PBKDF2-HMAC-SHA256 + salt acak), validasi inline, tampilkan/sembunyikan password, akun nonaktif ditolak. |
| **Dashboard** | Ringkasan statistik hari ini: kunjungan, pasien, pendapatan, stok menipis; antrean aktif; peringatan stok & kedaluwarsa; aktivitas terbaru. |
| **Data Pasien** | CRUD master pasien (nama, NIK 16 digit, tanggal lahir, jenis kelamin, golongan darah, telepon, alamat, asuransi), pencarian, nomor rekam medis otomatis. |
| **Pendaftaran & Antrean** | Daftarkan pasien ke poli (Umum, Gigi, KIA, Anak) dengan dokter & keluhan; nomor antrean otomatis per poli per hari; batalkan kunjungan berstatus *Menunggu*. |
| **Pemeriksaan** | Catatan SOAP (Subjektif, Objektif, Asesmen, Plan), tanda vital, diagnosis ICD-10, resep obat (dengan aturan pakai & pengecekan stok), simpan sekaligus mengurangi stok obat dalam satu transaksi. |
| **Farmasi & Stok Obat** | CRUD data obat, kode otomatis, stok masuk, peringatan stok menipis/kedaluwarsa, proteksi hapus obat yang sudah memiliki resep. |
| **Kasir & Pembayaran** | Rincian tagihan otomatis (konsultasi + obat), diskon, uang diterima & kembalian otomatis untuk tunai, tombol uang cepat, metode **Tunai / QRIS / Kartu Debit / BPJS-Asuransi**, riwayat transaksi hari ini. |
| **Laporan & Statistik** | Filter periode (Hari Ini, 7/30 Hari, Semua Waktu), kartu ringkasan, grafik batang tren kunjungan 7 hari, rekap per poli, diagnosis terbanyak, ekspor CSV (kunjungan & pendapatan). |
| **Manajemen Pengguna** | CRUD akun staf, 5 peran (Administrator, Dokter, Perawat, Apoteker, Kasir), aktif/nonaktif, proteksi akun sendiri & administrator terakhir. |
| **Pengaturan** | Profil klinik, **Backup** database SQLite, **Restore** dari backup, **Reset** ke data demo. |

### Hak Akses per Peran (RBAC)

| Peran | Halaman yang dapat diakses |
| --- | --- |
| **Administrator** | Semua halaman |
| **Dokter** | Dashboard, Data Pasien, Pendaftaran, Pemeriksaan, Laporan |
| **Perawat** | Dashboard, Data Pasien, Pendaftaran |
| **Apoteker** | Dashboard, Farmasi |
| **Kasir** | Dashboard, Data Pasien, Pendaftaran, Kasir |

Menu sidebar, tombol aksi, dan navigasi otomatis menyesuaikan peran pengguna yang sedang masuk.

---

## 🚀 Cara Menjalankan di VS Code

1. Buka folder proyek (`Klinika`) di VS Code, lalu buka terminal (**Ctrl + `**).
2. Pasang dependensi (hanya satu: CustomTkinter):

   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan aplikasi:

   ```bash
   python main.py
   ```

   Atau tekan **F5** di VS Code (konfigurasi *Jalankan Klinika* sudah tersedia di `.vscode/launch.json`).

> Kebutuhan: **Python 3.10+** (diuji pada Python 3.11, Windows 10/11). Database SQLite dibuat otomatis di `data/klinika.db` saat pertama kali dijalankan, lengkap dengan data demo.

### Akun Demo

| Username | Password | Peran |
| --- | --- | --- |
| `admin` | `admin123` | Administrator |
| `dokter` | `dokter123` | Dokter |
| `perawat` | `perawat123` | Perawat |
| `apoteker` | `apoteker123` | Apoteker |
| `kasir` | `kasir123` | Kasir |

### Tips Penggunaan

- **F11** atau tombol **Layar Penuh** di pojok kanan atas: masuk/keluar mode layar penuh. **Esc** juga keluar dari layar penuh.
- Semua halaman konten dapat **digulir** (scroll) bila isinya melebihi tinggi jendela.
- **Alur kerja contoh:** login `admin` → *Pendaftaran* (daftarkan pasien ke poli) → login `dokter` → *Pemeriksaan* (isi SOAP + resep, simpan) → login `apoteker` → *Farmasi* (pastikan stok) → login `kasir` → *Kasir* (pilih tagihan, proses bayar) → *Laporan* (lihat statistik & ekspor CSV).
- **Backup/Restore**: buka *Pengaturan* → **Backup Database** menyimpan salinan file `.db`; **Restore** mengganti seluruh data dengan isi file backup lalu kembali ke layar login; **Reset ke Data Demo** mengembalikan data awal.
- Lokasi database dapat diubah lewat variabel lingkungan `KLINIKA_DB`, misalnya: `set KLINIKA_DB=D:\klinika\data.db` (Windows CMD) lalu `python main.py`.

---

## 🏗️ Struktur Proyek

```text
Klinika/
├── main.py                     # Titik masuk aplikasi
├── requirements.txt            # Dependensi (customtkinter)
├── README.md
├── .vscode/launch.json         # Konfigurasi debug VS Code (F5)
├── data/                       # Dibuat otomatis: klinika.db (SQLite)
└── klinika/
    ├── config.py               # Konstanta, palet data master, helper format (rupiah, tanggal)
    ├── core/                   # Lapisan domain & data (tanpa ketergantungan UI)
    │   ├── database.py         # Singleton Database, skema, seed demo, backup/restore
    │   ├── models.py           # Dataclass: User, Patient, Visit, Medicine, Prescription, Payment
    │   ├── repositories.py     # Repository pattern (BaseRepository + 7 repository)
    │   ├── services.py         # Service layer, validasi bisnis, transaksi, Strategy pembayaran
    │   ├── security.py         # Hash password PBKDF2-HMAC-SHA256 + salt acak
    │   └── errors.py           # ServiceError
    └── ui/                     # Lapisan presentasi (CustomTkinter)
        ├── app.py              # KlinikaApp: jendela, sesi login, navigasi RBAC, fullscreen
        ├── theme.py            # Palet warna & font
        ├── widgets.py          # Komponen reusable: Card, StatCard, DataTable, dialog, toast, logo
        ├── sidebar.py          # Sidebar navigasi
        ├── topbar.py           # Topbar (judul halaman, tombol layar penuh, info pengguna)
        ├── login_view.py       # Halaman login
        └── views/              # Halaman fitur: dashboard, patients, registration, examination,
                                # pharmacy, cashier, reports, users, settings
```

---

## 🧩 Konsep Pemrograman Berorientasi Objek (OOP)

- **Singleton** — `Database.instance()` menjamin hanya ada satu koneksi database di seluruh aplikasi.
- **Repository Pattern** — `BaseRepository` menyediakan operasi CRUD (`get`, `all`, `insert`, `update`, `delete`, `query`) dan setiap entitas memiliki repository sendiri (`PatientRepository`, `VisitRepository`, …) sehingga SQL terpusat di satu lapisan.
- **Service Layer** — `AuthService`, `UserService`, `PatientService`, `VisitService`, `PharmacyService`, `BillingService`, `ReportService`, `SettingsService` memuat aturan bisnis & validasi; UI tidak pernah menulis SQL langsung. Kesalahan bisnis dilempar sebagai `ServiceError` yang ditampilkan rapi sebagai pesan ramah pengguna.
- **Strategy Pattern** — perhitungan pembayaran didelegasikan ke `CashStrategy`, `QrisStrategy`, `DebitStrategy`, dan `InsuranceStrategy` (turunan `PaymentStrategy`) sehingga menambah metode bayar baru tidak mengubah alur utama `BillingService`.
- **Inheritance & Composition** — `KlinikaApp` mewarisi `CTk`, semua halaman mewarisi `BaseView`, dialog mewarisi `BaseDialog` → `FormDialog` / `MessageDialog`; `Services` menyusun seluruh service sebagai satu wadah ketergantungan.
- **Encapsulation** — akses data hanya lewat method publik repository/service; transaksi database dibungkus context manager `Database.transaction()` (commit/rollback otomatis) agar simpan pemeriksaan + pengurangan stok bersifat atomik.
- **Dataclass** — model domain (`User`, `Patient`, `Visit`, `Medicine`, `Prescription`, `Payment`) ringkas dan bertipe jelas.
- **Keamanan** — password tidak pernah disimpan mentah; disimpan sebagai hash PBKDF2-HMAC-SHA256 dengan salt acak per pengguna.

---

## 🎨 Catatan Tampilan

- Tema terang dan modern terinspirasi situs layanan kesehatan: palet biru–putih (`#1F5FD6`, `#0B2B5B`, `#F3F7FD`), kartu bersudut membulat, badge status berwarna, ikon, dan logo **mikroskop** yang digambar secara vektor pada `Canvas` (`draw_microscope` / `MicroscopeLogo` di `widgets.py`).
- Font utama: **Segoe UI** (dengan fallback sistem).
