# LuluCraft — Aplikasi Desktop Manajemen UMKM Kerajinan Tangan (Python OOP)

**LuluCraft** adalah aplikasi desktop berbasis **Python Berorientasi Objek (OOP)** untuk mengelola bisnis UMKM kerajinan tangan seperti gantungan kunci, boneka rajut, pembatas buku, bunga kecil kering, lilin aromaterapi, topi rajut, tas rajut, gelang, selimut rajut/perca, serta paket hampers.

Desain antarmuka mengusung estetika artisanal hangat (**linen cream, terracotta, deep olive, dan espresso brown**) dilengkapi **logo emblem bunga lili & siluet kelinci**, **halaman login split-screen**, dan **visualisasi data interaktif**.

---

## ✨ Fitur Lengkap

1. **Halaman Login & Role-Based Access Control (RBAC)**
   - Hashing password aman menggunakan **PBKDF2-HMAC-SHA256** + *salt* acak.
   - 2 peran default:
     - **Admin / Pemilik** — `username: admin` | `password: admin123` (akses penuh)
     - **Kasir / Staf** — `username: kasir` | `password: kasir123` (akses dibatasi sesuai *polymorphism* `hak_akses()`)
2. **Dashboard Editorial**
   - Hero banner studio, navigasi kategori bergambar bulat, 4 kartu KPI real-time, grafik tren penjualan 14 hari & proporsi kategori (`matplotlib`), produk unggulan, banner jadwal deadline PO terdekat, serta peringatan stok produk & bahan baku menipis.
3. **Katalog Produk & Varian**
   - Menampilkan 9 produk utama LuluCraft + Paket Hampers dalam kartu bergambar estetik.
   - Filter kategori, pencarian *real-time*, informasi spesifikasi polimorfik, margin HPP, serta CRUD (Admin).
4. **Kasir / Point of Sale (POS)**
   - Keranjang interaktif, diskon, biaya packing, metode bayar (Tunai, QRIS, Transfer, E-Wallet), kembalian otomatis, pengurangan stok atomik (SQLite *transaction*), dan **ekspor struk PDF berlogo LuluCraft**.
5. **Pesanan Custom & Pre-Order (PO)**
   - Pencatatan request warna/aroma/inisial/kartu ucapan, pelacakan status produksi (`Antrean` → `Proses Pembuatan` → `Finishing & Packing` → `Siap Kirim` → `Selesai`), serta pencatatan **DP & pelunasan**.
6. **Inventaris Bahan Baku**
   - Tracking stok benang, soy wax, essential oil, kain perca, bunga kering, ring gantungan kunci, dan kemasan; mutasi **Stok Masuk / Keluar** lengkap dengan log riwayat & highlight stok kritis.
7. **Kalkulator HPP & Margin Harga Jual**
   - Otomatis memuat tarif tenaga kerja per jam berdasarkan **subclass produk OOP**, menghitung rekomendasi harga jual, dan dapat langsung disimpan ke katalog.
8. **Data Pelanggan (CRM) & Pengeluaran Operasional**
   - Manajemen kontak/preferensi pelanggan dan pencatatan kas keluar harian.
9. **Laporan Penjualan, Laba Rugi & Ekspor**
   - Filter rentang tanggal, cetak ulang struk PDF, ekspor **CSV**, dan ekspor **Laporan Keuangan PDF**.
10. **Pengaturan Studio & Backup Database**
    - Ubah nama/alamat/tagline toko untuk header struk, kelola akun staf, backup file `.db` SQLite, dan ringkasan arsitektur OOP untuk presentasi.

---

## 🧠 Penerapan Pemrograman Berorientasi Objek (OOP)

| Pilar OOP | Implementasi di LuluCraft |
| :--- | :--- |
| **Abstraction** | Kelas induk abstrak (`abc.ABC`): `Entitas`, `Pengguna`, dan `ProdukKerajinan` di folder `models/`. |
| **Encapsulation** | Atribut privat (`_harga_jual`, `_stok`, `_username`, `_password_hash`) dengan `@property` & *setter* tervalidasi. |
| **Inheritance** | `Admin` & `Kasir` mewarisi `Pengguna`. `ProdukRajut`, `ProdukAromaterapi`, `ProdukDekorasi`, `ProdukAksesori`, dan `PaketHampers` mewarisi `ProdukKerajinan`. |
| **Polymorphism** | Override metode `info_spesifikasi()`, `tarif_tenaga_kerja_jam()`, `hak_akses()`, dan `boleh_kelola_sistem()` sesuai tipe objek. |
| **Composition** | `Transaksi` merangkum kumpulan objek `ItemTransaksi`; `PaketHampers` merangkum komponen produk bundling. |
| **Modular Architecture** | Pemisahan bersih antara `config/`, `models/`, `database/`, `services/`, `utils/`, `views/`, dan `tests/`. |

---

## 📁 Struktur Folder

```text
LuluCraft/
├── main.py                  # Entry point aplikasi
├── requirements.txt         # Dependensi Python
├── config/theme.py          # Palet warna, font lintas OS, & path
├── assets/                  # Logo lili-kelinci, banner, & foto produk
├── models/                  # Kelas OOP (Abstraction, Inheritance, Polymorphism)
├── database/                # SQLite DatabaseManager & seeder data awal
├── services/                # Logika bisnis (Auth, Craft, Order, Analytics, Export)
├── utils/                   # Format Rupiah/tanggal & helper gambar Pillow
├── views/                   # UI modern CustomTkinter (Login, Dashboard, POS, dll.)
├── data/                    # File lulucraft.db (otomatis dibuat saat pertama jalan)
├── exports/                 # Hasil struk PDF & laporan CSV/PDF
└── tests/test_lulucraft.py  # Pengujian otomatis (pytest)
```

---

## 🚀 Cara Menjalankan di Terminal Visual Studio Code

1. Ekstrak file `LuluCraft.zip`, lalu buka folder `LuluCraft` di **Visual Studio Code** (`File → Open Folder`).
2. Buka terminal di VS Code (`Ctrl + `` ` atau menu `Terminal → New Terminal`).
3. Buat dan aktifkan *virtual environment*:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     python -m venv venv
     venv\Scripts\activate.bat
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
4. Pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```
   *(Catatan Linux Ubuntu: jika muncul error `No module named '_tkinter'`, jalankan `sudo apt-get install python3-tk`.)*
5. Jalankan aplikasi:
   ```bash
   python main.py
   ```
6. *(Opsional)* Jalankan pengujian otomatis untuk memverifikasi seluruh logika OOP & database:
   ```bash
   pytest -v
   ```

---

## 🖥️ Pintasan Layar Penuh & Navigasi

- Aplikasi otomatis dibuka dalam mode **Maximize** dan menyesuaikan skala layar/DPI secara dinamis agar tidak terpotong di laptop.
- Tekan **`F11`** (atau klik tombol **`⛶ Full`** di kanan atas) untuk masuk/keluar mode **Fullscreen** penuh.
- Tekan **`Esc`** untuk keluar dari mode Fullscreen atau menutup jendela dialog (*modal*).
- Seluruh halaman dapat di-*scroll* lancar dengan *mouse wheel* / *touchpad*, termasuk saat kursor berada di atas gambar produk, kartu, maupun grafik `matplotlib`.

