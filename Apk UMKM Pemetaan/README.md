# SI-PETA UMKM Kota Pematangsiantar

Aplikasi desktop modern berbasis **Python Berorientasi Objek (OOP)** untuk pendataan, analitik, dan pemetaan geografis pelaku **UMKM di Kota Pematangsiantar, Sumatera Utara**.

Dirancang khusus agar bernilai tinggi untuk penilaian **Tugas Pemrograman Berorientasi Objek (OOP)** sekaligus nyaman, responsif, lancar di-scroll, mendukung **Layar Penuh (Fullscreen)**, dan siap dijalankan langsung di **Terminal Visual Studio Code**.

---

## ✨ Fitur Utama

### 1. Login Modern & Role-Based Access Control (RBAC)
- Password diamankan menggunakan **PBKDF2-HMAC-SHA256 + random salt**.
- Tombol **isi cepat akun demo** pada halaman login untuk memudahkan pengujian/presentasi.
- Pembagian hak akses otomatis:
  | Peran (Role) | Username | Password | Hak Akses |
  | :--- | :--- | :--- | :--- |
  | **Admin** | `admin` | `admin123` | Akses penuh (CRUD UMKM, Master Data, Pengguna, Log, Backup/Restore) |
  | **Surveyor** | `surveyor` | `surveyor123` | Tambah/Edit UMKM, Peta, Ekspor & Impor CSV |
  | **Pimpinan** | `pimpinan` | `pimpinan123` | Lihat Dashboard, Peta, Laporan, Ekspor, dan Log Aktivitas |

### 2. Dashboard Analitik Scrollable
- **5 Kartu KPI Real-time:** Total UMKM, UMKM Aktif, Kecamatan Tercakup, Total Tenaga Kerja, dan Estimasi Omzet/Bulan.
- **4 Grafik Visual Matplotlib** yang otomatis menyesuaikan tema Terang/Gelap:
  - Grafik Batang: Distribusi UMKM per Kecamatan (8 kecamatan Kota Pematangsiantar).
  - Grafik Donat: Proporsi per Kategori Usaha.
  - Grafik Garis: Tren Pendataan UMKM Bulanan.
  - Grafik Horizontal: Klasifikasi Skala Usaha (Mikro, Kecil, Menengah).
- **Mini-Peta Sebaran** + **Tabel UMKM Terbaru** dengan tombol cepat lihat detail / buka peta penuh.
- **Filter Cepat Global** berdasarkan Kecamatan dan Kategori.

### 3. Manajemen Data UMKM (CRUD Lengkap)
- Menggunakan **`ttk.Treeview` kustom** agar scrolling super ringan dan cepat meski data bertambah ratusan/ribuan.
- Pencarian *real-time* (nama usaha, pemilik, kode, alamat, kelurahan) + pintasan **`Ctrl+F`**.
- Filter multi-kriteria (Kecamatan, Kategori, Skala, Status) + klik judul kolom untuk mengurutkan (*sorting*).
- Form modal *scrollable* lengkap dengan **upload foto usaha** (otomatis dikompres Pillow) dan tombol **Pilih Koordinat dari Peta**.
- Modal **Detail UMKM** dilengkapi daftar **5 UMKM terdekat (Rumus Haversine)** dan tombol **Rute Google Maps**.

### 4. Peta Interaktif GIS Kota Pematangsiantar
- **Peta Live (`tkintermapview`)** dengan pilihan server peta: OpenStreetMap, Google Peta, Google Satelit, dan CartoDB Positron.
- **Otomatis fallback ke Peta Skematik Offline** jika komputer sedang tanpa internet, sehingga aplikasi **tidak pernah crash**.
- Filter **Layer Kategori Usaha** (warna marker berbeda per kategori).
- **Analisis Radius (Haversine):** aktifkan mode radius, geser slider `0.5–8.0 km`, klik peta untuk memindahkan pusat lingkaran, dan lihat daftar UMKM di dalam radius terurut jarak terdekat.
- Mode **Tambah UMKM via Klik Peta**.
- Tombol **Buka Peta Browser** (ekspor & buka peta web interaktif Leaflet.js).

### 5. Master Data, Laporan, Ekspor/Impor & Pengaturan
- **Master Data:** Kelola Kategori Usaha (dengan *color picker* warna marker peta) & 8 Kecamatan Kota Pematangsiantar (`Siantar Barat`, `Siantar Timur`, `Siantar Utara`, `Siantar Selatan`, `Siantar Marihat`, `Siantar Marimbun`, `Siantar Sitalasari`, `Siantar Martoba`).
- **Ekspor Polymorphic:** **Excel (`.xlsx`)** 2 sheet rapi, **PDF (`.pdf`)** landscape siap cetak, **CSV (`.csv`)**, dan **Peta Web HTML (Leaflet)**.
- **Impor Massal CSV** + tombol **Unduh Template CSV** & laporan validasi per baris.
- **Manajemen Pengguna** & **Log Aktivitas (Audit Trail)**.
- **Pengaturan:** Mode Gelap/Terang, koordinat default peta, **Backup & Restore SQLite**, serta **Reset ke 42 Data Demo Pematangsiantar**.

---

## 🧠 Penerapan Konsep OOP

| Prinsip / Pola | Implementasi pada Proyek |
| :--- | :--- |
| **Abstraction** | `BaseEntity` (`models/base.py`), `BaseRepository` (`database/repositories.py`), `BaseExporter` (`services/export_service.py`), `BaseView` (`views/base_view.py`) menggunakan `ABC` dan `@abstractmethod`. |
| **Inheritance** | `UMKM`, `KategoriUsaha`, `Kecamatan`, `User`, `ActivityLog` mewarisi `BaseEntity`. `CSVExporter`, `ExcelExporter`, `PDFExporter`, `LeafletHTMLExporter` mewarisi `BaseExporter`. Seluruh halaman mewarisi `BaseView`. |
| **Polymorphism** | Method `validate()`, `to_dict()`, `display_summary()`, `export()`, `refresh()`, `apply_theme()` dijalankan seragam lintas subclass. |
| **Encapsulation** | Atribut sensitif/tervalidasi disimpan privat (`_id`, `_password_hash`, `_omzet_bulanan`, `_jumlah_karyawan`, `_nama_usaha`) dan diakses melalui `@property` getter/setter. |
| **Design Patterns** | **Singleton** (`DatabaseManager`), **Repository Pattern** (`database/repositories.py`), **Observer Pattern** (`ThemeManager`), dan **Layered/MVC Architecture**. |

```mermaid
flowchart LR
    V["Views (CustomTkinter + Map + Charts)"] --> S["Services (Auth, Geo, Stats, Export, Import, Backup)"]
    V --> R["Repositories (CRUD SQLite)"]
    S --> R
    R --> DB["DatabaseManager (Singleton SQLite)"]
    R --> M["Models (BaseEntity -> UMKM, Kategori, Kecamatan, User, Log)"]
```

---

## 📁 Struktur Folder Proyek

```text
umkm_pemetaan_siantar/
├── main.py                  # Entry point aplikasi
├── config.py                # Konfigurasi global, warna tema, koordinat Pematangsiantar
├── requirements.txt         # Daftar library Python
├── run.bat / run.sh         # Skrip jalankan cepat (Windows / Linux & macOS)
├── README.md                # Dokumentasi lengkap
├── .vscode/                 # Konfigurasi siap tekan F5 di Visual Studio Code
├── assets/                  # Logo aplikasi & placeholder foto usaha
├── data/                    # Database SQLite, upload foto, ekspor & backup (otomatis dibuat)
├── models/                  # Class entitas OOP (BaseEntity & turunannya)
├── database/                # Singleton SQLite, Repository Pattern & seed data Pematangsiantar
├── services/                # Logika bisnis (Auth, Haversine, Stats, Export, Import, Backup)
├── utils/                   # ThemeManager, SmoothScrollController, validators, image_utils
├── views/                   # Halaman UI modern & modal dialog
│   └── components/          # StatCard, StyledTreeview, ChartCard, SmartMapPanel
└── tests/                   # Unit test otomatis (test_app.py)
```

---

## 🚀 Cara Menjalankan di Terminal Visual Studio Code

1. **Ekstrak file ZIP** ke folder pilihan Anda, lalu buka folder `umkm_pemetaan_siantar` di **Visual Studio Code** (`File → Open Folder...`).
2. Buka **Terminal VS Code** (``Ctrl + ` ``).

### Windows (PowerShell / CMD)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
*(Atau cukup jalankan `.\run.bat` di terminal / klik dua kali file `run.bat`.)*

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
*(Atau cukup jalankan `chmod +x run.sh && ./run.sh`.)*

### Menjalankan Unit Test
```bash
python -m unittest discover -s tests -v
```

### Pintasan Keyboard (Shortcuts)
- **`F11`** — Masuk / Keluar mode Layar Penuh (*Fullscreen*).
- **`Esc`** — Keluar dari mode Layar Penuh.
- **`Ctrl + F`** — Langsung menuju kotak pencarian Data UMKM.

---

## 🛠 Troubleshooting Singkat

- **`ModuleNotFoundError: No module named 'tkinter'`** (Linux): jalankan `sudo apt-get install python3-tk`.
- **Peta live tidak menampilkan gambar tile:** pastikan koneksi internet aktif. Aplikasi tetap berjalan mulus menggunakan **Mode Peta Skematik Offline** bawaan jika tidak ada internet.
- **Data demo:** seluruh nama usaha, nomor HP, NIB, dan omzet bawaan adalah **data simulasi/dummy** untuk keperluan pembelajaran & tugas kuliah dengan menggunakan daftar 8 kecamatan dan koridor jalan asli Kota Pematangsiantar.
