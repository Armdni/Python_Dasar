# SIPETA — Sistem Pemetaan dan Pendataan UMKM Kota Pematangsiantar

Aplikasi desktop berbasis **Python OOP** untuk mendata, memetakan, dan melaporkan
Usaha Mikro, Kecil, dan Menengah (UMKM) di Kota Pematangsiantar. Dibangun dengan
**CustomTkinter** (antarmuka), **SQLite** (basis data lokal), **Pillow** (logo),
dan **openpyxl** (ekspor Excel).

Tampilan mengusung tema cerah dan modern: sidebar hijau toska, kartu putih,
aksen sian muda, kuning, dan merah muda. Logo SIPETA berupa gulungan peta yang
terbuka setengah dengan siluet perbukitan dan garis rute berwarna emas lembut.

![Halaman Login](screenshots/01_login.png)

---

## Fitur Utama

| Modul | Fitur |
|-------|-------|
| **Login** | Autentikasi berbasis peran (admin, operator, pimpinan), password ter-hash (PBKDF2 + salt), sesi pengguna, log aktivitas, pencatatan login/logout. |
| **Dashboard** | Banner sapaan, filter kecamatan, kartu KPI (total, aktif, baru tahun ini, omzet/bulan), grafik batang per kecamatan, donat kategori, peta ringkas, UMKM terbaru, tren 5 tahun, aktivitas terbaru, unduh laporan Excel. |
| **Data UMKM** | Pencarian, filter kecamatan/kategori/skala, tabel berpaginasi, tambah/ubah/hapus dengan dialog formulir dan validasi, detail lengkap, ekspor CSV. |
| **Peta Sebaran** | Peta interaktif Kota Pematangsiantar (zoom +/−, reset, geser, klik titik), filter, panel ringkasan titik terpilih, sebaran per kategori, tautan ke detail dan form ubah. |
| **Laporan** | Rekap per kecamatan (aktif, mikro/kecil/menengah, omzet, karyawan, baris total), rekap per kategori, komposisi skala usaha, filter kecamatan/kategori, ekspor CSV dan Excel. |
| **Pengaturan** | Khusus admin: profil instansi, info database, cadangkan database (.db), ekspor Excel/CSV, manajemen pengguna (tambah, reset password, nonaktifkan/aktifkan, hapus), info aplikasi. |
| **Antarmuka** | Semua halaman dapat di-scroll, tombol **Layar Penuh** dan pintasan **F11** (keluar dengan **Esc**), notifikasi toast, pencarian global, dialog konfirmasi. |

### Tangkapan Layar

| Dashboard | Data UMKM |
|-----------|-----------|
| ![Dashboard](screenshots/02_dashboard_top.png) | ![Data UMKM](screenshots/14_umkm_footer.png) |

| Peta Sebaran | Laporan |
|--------------|---------|
| ![Peta](screenshots/09_peta_selected.png) | ![Laporan](screenshots/10_laporan_top.png) |

| Pengaturan | Formulir UMKM |
|------------|---------------|
| ![Pengaturan](screenshots/12_pengaturan_top.png) | ![Form](screenshots/16_form_filled.png) |

Folder `screenshots/` berisi dokumentasi tampilan lengkap (login, dashboard,
data UMKM, peta, laporan, pengaturan, dialog, mode layar penuh, dan tampilan
tiap peran).

---

## Akun Demo

| Peran | Username | Password | Hak Akses |
|-------|----------|----------|-----------|
| Administrator | `admin` | `admin123` | Semua menu + Pengaturan + kelola pengguna + CRUD UMKM |
| Operator | `operator` | `operator123` | Dashboard, Data UMKM (CRUD), Peta, Laporan |
| Pimpinan | `pimpinan` | `pimpinan123` | Dashboard, Data UMKM (hanya lihat), Peta, Laporan |

Tombol **Isi** pada kartu akun demo di halaman login dapat dipakai untuk
mengisi kredensial secara otomatis.

---

## Cara Menjalankan di Terminal VS Code

1. Buka folder proyek (`SIPETA`) di VS Code.
2. Buka terminal: **Terminal → New Terminal**.
3. (Disarankan) buat virtual environment agar pustaka tidak bentrok:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python main.py
   ```

   **Windows (Command Prompt):**
   ```bat
   python -m venv .venv
   .venv\Scripts\activate.bat
   pip install -r requirements.txt
   python main.py
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python3 main.py
   ```

4. Alternatif cepat setelah dependensi terpasang: jalankan `run.bat` (Windows)
   atau `./run.sh` (macOS/Linux), atau langsung `python main.py`.

> Di VS Code, pastikan interpreter yang dipilih (pojok kanan bawah) sama dengan
> lingkungan tempat `pip install` dijalankan.

### Kebutuhan Sistem

- Python **3.10+** dengan modul **Tkinter/Tk**.
  - Windows/macOS: Tkinter sudah termasuk pada installer resmi Python.
  - Linux (Debian/Ubuntu): `sudo apt install python3-tk python3-venv`.
- Pustaka pada `requirements.txt`:
  - `customtkinter` — komponen antarmuka modern.
  - `Pillow` — pemrosesan logo.
  - `openpyxl` — ekspor laporan Excel (`.xlsx`).

---

## Data Awal & Penyimpanan

Saat aplikasi pertama kali dijalankan, basis data SQLite dibuat otomatis di
`data/sipeta.db` dan diisi data awal Kota Pematangsiantar:

- **8 kecamatan** dan **53 kelurahan**
- **7 kategori usaha**: Kuliner, Fashion, Kerajinan, Jasa, Perdagangan, Pertanian, Kesehatan
- **96 UMKM** contoh dengan koordinat lokasi (85 aktif, 28 baru tahun berjalan, terdiri dari skala Mikro/Kecil/Menengah)
- 3 akun pengguna demo

Ketentuan lain:

- Hapus `data/sipeta.db` lalu jalankan ulang aplikasi untuk mengembalikan data
  ke kondisi awal (seed ulang otomatis).
- **Backup cepat** di sidebar menyimpan salinan ke `data/backup/sipeta_backup_<waktu>.db`.
- Semua operasi tambah/ubah/hapus/reset/login tercatat di tabel log aktivitas
  (lihat tombol **Aktivitas** di header atau kartu Aktivitas Terbaru di dashboard).

---

## Pintasan & Interaksi

| Aksi | Keterangan |
|------|------------|
| **F11** / tombol **Layar Penuh** | Masuk/keluar mode layar penuh |
| **Esc** | Keluar dari mode layar penuh |
| **Enter** | Masuk saat di kolom login; mencari saat fokus di kolom pencarian; simpan saat di formulir UMKM |
| **Scroll** | Semua halaman, daftar, dialog detail, dan formulir dapat di-scroll dengan roda mouse/trackpad |
| **Peta** | Klik titik untuk memilih UMKM, scroll untuk zoom, seret untuk menggeser, tombol +/−/Reset di kanan atas peta |
| **Isi** (akun demo) | Mengisi username/password demo ke formulir login |

---

## Arsitektur & Penerapan OOP

Aplikasi memakai arsitektur berlapis dengan pemisahan tanggung jawab yang jelas.
UI tidak pernah menulis SQL langsung; seluruh akses data melewati service dan
repository.

```
main.py                         Titik masuk (memanggil sipeta.app.run)
sipeta/
├── config.py                   Konstanta aplikasi (path, batas peta, pilihan skala/status/peran)
├── theme.py                    Palet warna, tipografi, warna kategori, label peran
├── logo.py                     Pembuat logo prosedural (gulungan peta emas lembut)
├── security.py                 Hash & verifikasi password (PBKDF2 + salt)
├── models.py                   Model domain (dataclass): User, Kecamatan, Kelurahan, Kategori, Umkm, LogAktivitas
├── database.py                 DatabaseManager: koneksi SQLite, skema tabel, seed data awal
├── seed.py                     Data awal wilayah, kategori, dan UMKM contoh
├── repositories.py             UserRepository, WilayahRepository, KategoriRepository, UmkmRepository, LogRepository, PengaturanRepository
├── services.py                 AppContext, AuthService, UmkmService, DashboardService, LaporanService, SettingsService, AuthError, ValidationError
├── utils.py                    Format angka/rupiah/tanggal, ekspor CSV & Excel, helper
├── app.py                      SipetaApp: inisialisasi jendela, sesi, login/logout, layer penuh
└── views/
    ├── login.py                LoginView (panel brand + formulir login + akun demo)
    ├── main.py                 MainFrame: sidebar, header, navigasi halaman, toast
    ├── dashboard.py            DashboardPage
    ├── umkm.py                 UmkmPage (tabel, filter, paginasi, CRUD)
    ├── peta.py                 PetaPage (peta interaktif + panel detail)
    ├── laporan.py              LaporanPage (rekap + ekspor)
    ├── pengaturan.py           PengaturanPage (profil, cadangan, pengguna)
    ├── dialogs.py              BaseDialog → ConfirmDialog, UmkmFormDialog, UmkmDetailDialog, UserFormDialog, ResetPasswordDialog, ActivityDialog
    └── components.py           Komponen kustom: MapCanvas, BarChartCanvas, DonutChartCanvas, LineChartCanvas, SparklineCanvas, MiniBar, make_card, make_avatar, make_pill, skala_pill, status_pill
```

### Pilar OOP yang Diterapkan

1. **Enkapsulasi**
   - Query SQL terisolasi di kelas repository (`UmkmRepository`, `UserRepository`, dst.).
   - Aturan bisnis dan validasi terpusat di service (`UmkmService.validate`, `AuthService.create_user`, dst.) yang melempar `ValidationError` berisi daftar pesan.
   - State dan perilaku setiap layar disimpan pada kelasnya masing-masing (mis. `UmkmPage.page`, `PetaPage.selected`, `DashboardPage.data`); widget internal tidak diakses dari luar kelas.

2. **Pewarisan (Inheritance)**
   - Halaman (`DashboardPage`, `UmkmPage`, `PetaPage`, `LaporanPage`, `PengaturanPage`) mewarisi `ctk.CTkScrollableFrame` sehingga otomatis dapat di-scroll.
   - Semua dialog mewarisi `BaseDialog` (`ctk.CTkToplevel`) yang menangani pemusatan jendela, modal grab, dan penutupan aman.
   - `ConfirmDialog` mewarisi `BaseDialog`; `SipetaApp`, `MainFrame`, `LoginView` mewarisi komponen CustomTkinter; grafik/peta kustom mewarisi `tk.Canvas`.

3. **Polimorfisme**
   - Seluruh halaman memiliki antarmuka konstruktor yang seragam `(master, app, **kwargs)` dan didaftarkan pada `PAGES`; `MainFrame.navigate(name, **kwargs)` dapat membangun halaman apa pun secara generik (destroy → instansiasi → pack).
   - `ConfirmDialog.ask(...)` dipakai seragam untuk konfirmasi hapus/logout; `BaseDialog.close()` diimplementasikan seragam untuk semua dialog.
   - Service menyediakan operasi seragam (mis. `rekap(...)` pada `LaporanService`, `ringkasan(...)` pada `DashboardService`).

4. **Abstraksi & Komposisi**
   - `AppContext` berperan sebagai *composition root* / dependency injection: merakit `DatabaseManager`, semua repository, dan semua service; `SipetaApp` dan setiap halaman mengaksesnya lewat `app.ctx`.
   - `MainFrame` menyusun sidebar, header, kontainer halaman, dan toast; halaman menyusun komponen-komponen kecil (`make_card`, `MiniBar`, `MapCanvas`, dst.).
   - `SipetaApp` bertindak sebagai controller: `can_edit`/`is_admin` menentukan hak akses, `navigate()` dan `toast()` didelegasikan ke `MainFrame`, `toggle_fullscreen()` mengatur mode layar penuh.

### Alur Data

```
View (widget) → Service (validasi & aturan) → Repository (SQL) → SQLite (data/sipeta.db)
      ↑                                                              │
      └──────────── Model domain (dataclass) ←─────────────── hasil query
```

Contoh: `UmkmFormDialog._save()` mengumpulkan input → `ctx.umkm.save(data, user, id)` →
`UmkmService.validate()` → `UmkmRepository.insert()/update()` → `LogRepository.add()`
→ dialog memanggil `on_saved()` → halaman memuat ulang tabel dan menampilkan toast.

### Peran & Keamanan

- Password disimpan sebagai hash **PBKDF2-HMAC-SHA256** dengan salt acak (`security.py`), bukan teks biasa.
- Hak akses diperiksa di lapisan service (mis. hanya admin yang bisa mengelola pengguna; admin aktif terakhir tidak dapat dinonaktifkan/dihapus; pengguna tidak dapat menghapus akunnya sendiri).
- Visibilitas menu dan tombol di UI mengikuti peran (`app.can_edit`, `app.is_admin`), dan `MainFrame.navigate` menolak halaman `pengaturan` bagi non-admin.

---

## Ekspor & Cadangan

| Jenis | Format | Lokasi |
|-------|--------|--------|
| Laporan rekapitulasi (dashboard/laporan/pengaturan) | Excel `.xlsx` (ringkasan, rekap kecamatan, rekap kategori, skala, detail UMKM) | Dipilih lewat dialog simpan |
| Data UMKM (UMKM/laporan/pengaturan) | CSV dipisah koma, UTF-8 dengan BOM (kompatibel Excel) | Dipilih lewat dialog simpan |
| Cadangan database | SQLite `.db` | Dipilih lewat dialog simpan, atau `data/backup/` untuk backup cepat sidebar |

Jika `openpyxl` belum terpasang, ekspor Excel menampilkan pesan kesalahan yang
ramah dan menyarankan `pip install openpyxl`; ekspor CSV tetap berfungsi.

---

## Pemecahan Masalah

- **`ModuleNotFoundError: No module named 'customtkinter'`** — jalankan
  `pip install -r requirements.txt` pada terminal/interpreter yang sama dengan
  `python main.py` (perhatikan virtual environment di VS Code).
- **`ModuleNotFoundError: No module named 'tkinter'` (Linux)** — pasang paket
  sistem: `sudo apt install python3-tk`.
- **Ekspor Excel gagal** — pasang `openpyxl` (`pip install openpyxl`).
- **Ingin kembali ke data awal** — tutup aplikasi, hapus `data/sipeta.db`
  (opsional hapus `data/backup/`), lalu jalankan ulang; database dan data
  contoh akan dibuat ulang otomatis.
- **Layar penuh di Linux window manager tertentu** — gunakan tombol
  **Layar Penuh** di header jika tombol F11 ditangkap sistem.
- **Font** — aplikasi otomatis memilih font modern yang tersedia di sistem
  (Segoe UI, Inter, Helvetica Neue, DejaVu Sans, Arial), sehingga tidak perlu
  memasang font tambahan.
