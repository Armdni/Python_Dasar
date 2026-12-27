# PeduliBoard — SPK AHP Penerima Bantuan Sosial

Aplikasi desktop **Sistem Pendukung Keputusan (SPK)** untuk menentukan prioritas calon penerima bantuan sosial (bansos) menggunakan metode **Analytical Hierarchy Process (AHP)**. Dibangun dengan **Python berorientasi objek** (abstraksi, pewarisan, enkapsulasi, komposisi), antarmuka modern bergaya *soft teal/blue* memakai `customtkinter`, dan basis data lokal `SQLite`.

---

## Fitur Utama

| Halaman | Fitur |
|---|---|
| **Dashboard** | Ringkasan jumlah calon penerima, kriteria, kuota, status konsistensi AHP, 5 peringkat teratas, dan grafik sebaran bobot kriteria. |
| **Data Kriteria** | Kelola 10 kriteria penilaian (Umur, Pekerjaan, Status Perkawinan, Pendapatan, Desil, Kondisi Rumah, Jumlah Tanggungan, Pendidikan, Aset, Disabilitas): ubah nama, tipe **Benefit/Cost**, bobot (%), deskripsi. Bobot manual otomatis dinormalisasi agar total 100%. |
| **Data Alternatif** | Kelola data calon penerima manfaat: tambah, ubah, hapus, lihat, pencarian nama/NIK, ekspor CSV. Validasi NIK 16 digit dan rentang nilai tiap kriteria. |
| **Penilaian AHP** | Matriks perbandingan berpasangan 10×10 dengan skala Saaty 1–9, nilai kebalikan terisi otomatis, uji konsistensi otomatis (λ maks, CI, RI, CR), bobot prioritas diterapkan hanya jika CR ≤ 0,10. Tersedia tombol **Isi Matriks Contoh** (CR ≈ 0,009). |
| **Hasil Ranking** | Tabel perangkingan lengkap (skor akhir, persentase kontribusi, status **Layak/Cadangan** sesuai kuota), grafik skor 10 teratas, atur kuota, ekspor laporan CSV (kop instansi + tabel bobot). |
| **Pengaturan** | Identitas laporan (instansi & kepala), kuota penerima, isi data dummy, hapus semua data warga, reset aplikasi. |
| **Data Dummy** | Sekali klik mengisi 18 warga contoh lengkap dengan 10 nilai kriteria untuk demonstrasi/pengujian. |
| **Jendela** | Otomatis **maksimal** saat dibuka, `F11` untuk layar penuh (*fullscreen*), `Esc` untuk keluar dari layar penuh, semua halaman dapat **di-scroll**. |

---

## Cara Menjalankan di VS Code

1. Buka folder `spk_ahp_bansos` di VS Code (`File → Open Folder`).
2. Buka terminal VS Code (`Ctrl + `` ` ``) lalu pasang dependensi:

   ```bash
   pip install -r requirements.txt
   ```

   > `main.py` juga otomatis memasang `customtkinter` bila belum tersedia saat pertama kali dijalankan.

3. Jalankan aplikasi:

   ```bash
   python main.py
   ```

   Atau klik tombol **Run** (▶) di VS Code pada file `main.py`.

**Prasyarat:** Python 3.10+ (diuji pada Python 3.11, Windows 11). `tkinter` sudah termasuk dalam instalasi Python resmi.

### Alur Demo Cepat
1. Klik **Isi Data Dummy** di sidebar (18 calon penerima otomatis terisi).
2. Buka **Penilaian AHP → Isi Matriks Contoh** → sistem menampilkan *Matriks Konsisten* dan bobot prioritas kriteria.
3. Buka **Hasil Ranking** → lihat perangkingan, ubah kuota bila perlu, lalu **Ekspor Laporan CSV**.
4. Kelola data di **Data Kriteria** dan **Data Alternatif** (tambah/ubah/hapus/cari).

Data tersimpan otomatis di `data/spk_bansos.db` dan dibuat ulang bila belum ada.

---

## Struktur Proyek & Penerapan OOP

```
spk_ahp_bansos/
├── main.py                     # Titik masuk aplikasi
├── requirements.txt
├── README.md
├── data/                       # Basis data SQLite (dibuat otomatis saat dijalankan)
├── app/
│   ├── config.py               # Konfigurasi pusat: palet warna, 10 kriteria, data dummy
│   ├── core/
│   │   ├── spk_base.py         # ABSTRACT CLASS BaseSPK + dataclass HasilSPK, BarisRanking
│   │   └── ahp.py              # AHPSPK(BaseSPK): matriks Saaty, uji CR, pembobotan, ranking
│   ├── models/
│   │   ├── kriteria.py         # Class Kriteria (enkapsulasi properti + validasi + skor 1–5)
│   │   └── alternatif.py       # Class Alternatif (data mentah + skor per kriteria)
│   ├── database/
│   │   └── db.py               # Class Database (lapisan SQLite: tabel kriteria, alternatif, pengaturan)
│   ├── services/
│   │   ├── spk_service.py      # Class SPKService (komposisi Database + AHPSPK, validasi, orkestrasi)
│   │   └── ekspor.py           # Fungsi ekspor laporan & data ke CSV
│   └── ui/
│       ├── app.py              # Class Aplikasi (jendela utama + router halaman)
│       ├── sidebar.py          # Class Sidebar, TombolNav (navigasi)
│       ├── theme.py            # Font, format angka/rupiah, warna peringkat
│       ├── icons.py            # Class Ikon — ikon vektor digambar di Canvas
│       ├── widgets.py          # Kartu, Lencana, Tombol, GrafikBatang, DialogDasar, dll.
│       └── pages/              # Halaman: dashboard, kriteria, alternatif, ahp, hasil, pengaturan
└── tests/
    └── test_ahp.py             # 17 unit test (unittest)
```

### Pilar OOP yang diterapkan
- **Abstraksi** — `BaseSPK(ABC)` di `app/core/spk_base.py` mendefinisikan kontrak metode abstrak `hitung()` dan `uji_konsistensi()` yang wajib diimplementasikan oleh setiap metode SPK.
- **Pewarisan & Polimorfisme** — `AHPSPK(BaseSPK)` mengimplementasikan kontrak tersebut; `SPKService` hanya memanggil antarmuka `BaseSPK` sehingga metode SPK lain dapat ditambahkan tanpa mengubah layanan.
- **Enkapsulasi** — Atribut privat (`_nama`, `_bobot`, `_data`, ...) dengan `@property` + setter bervalidasi pada `Kriteria`, `Alternatif`, dan `HasilSPK`.
- **Komposisi** — `SPKService` memiliki `Database` dan `AHPSPK`; setiap halaman UI memiliki referensi ke `Aplikasi`/`SPKService`.
- **Pewarisan UI** — `Kartu`, `Lencana`, `Tombol`, `KartuStatistik` mewarisi widget `customtkinter`; `DialogKriteria`, `DialogAlternatif`, `DialogKonfirmasi` mewarisi `DialogDasar`.

---

## Ringkasan Metode AHP

1. **Matriks perbandingan berpasangan** `A` berukuran 10×10 dengan skala Saaty `1/9 … 1 … 9`; `a[j][i] = 1 / a[i][j]` dan diagonal = 1.
2. **Bobot prioritas** (metode *row geometric mean* / *root mean*):
   `wᵢ = (∏ⱼ aᵢⱼ)^(1/n) / Σₖ (∏ⱼ aₖⱼ)^(1/n)`
3. **Uji konsistensi**: `λ maks = rata-rata (A·w)ᵢ / wᵢ`, `CI = (λ maks − n) / (n − 1)`, `CR = CI / RI`.
   Matriks dinyatakan konsisten bila **CR ≤ 0,10** (`RI` untuk n = 1…15: 0; 0; 0,58; 0,90; 1,12; 1,24; 1,32; 1,41; 1,45; 1,49; 1,51; 1,48; 1,56; 1,57; 1,59).
4. **Skor alternatif**: setiap data kriteria dikonversi menjadi skor dasar 1–5 (makin rentan = makin tinggi). Untuk kriteria bertipe **Cost**, skor akhir = `6 − skor dasar`; untuk **Benefit**, skor akhir = skor dasar.
5. **Skor akhir** = `Σ (bobot kriteria × skor kriteria)`; alternatif diurutkan menurun, `kuota` teratas ditandai **Layak**.

| No | Kriteria | Tipe | Jenis Data | Rentang / Pilihan |
|---|---|---|---|---|
| 1 | Umur | Benefit | angka | 15–100 tahun |
| 2 | Pekerjaan | Cost | pilihan | Tidak Bekerja s.d. PNS/TNI/Polri |
| 3 | Status Perkawinan | Benefit | pilihan | Belum Menikah, Menikah, Cerai Hidup, Cerai Mati |
| 4 | Pendapatan | Cost | angka | Rp 0–100.000.000 / bulan |
| 5 | Desil | Cost | angka | 1–10 (1 = termiskin) |
| 6 | Kondisi Rumah | Cost | pilihan | Rusak Berat s.d. Sangat Layak |
| 7 | Jumlah Tanggungan | Benefit | angka | 0–20 orang |
| 8 | Pendidikan | Cost | pilihan | Tidak Sekolah s.d. Diploma/Sarjana |
| 9 | Aset | Cost | pilihan | Tidak Memiliki Aset s.d. Mobil & Tanah/Bangunan |
| 10 | Disabilitas | Benefit | pilihan | Tidak Disabilitas, Ringan, Berat |

Semua tipe kriteria dapat diubah melalui halaman **Data Kriteria**.

---

## Pengujian

```bash
python -m unittest tests.test_ahp -v
```

Mencakup 17 pengujian: perhitungan bobot AHP, uji konsistensi/tidak konsisten, perbaikan otomatis sifat resiprokal, parsing skala Saaty, ranking & kuota, konversi skor Benefit/Cost, validasi model, CRUD alternatif, validasi input, normalisasi bobot manual, penerapan bobot AHP, ekspor CSV, dan reset aplikasi.

---

## Pemecahan Masalah

- **`ModuleNotFoundError: customtkinter`** → jalankan `pip install -r requirements.txt` (atau `pip install customtkinter`).
- **`No module named tkinter`** (Linux) → pasang paket sistem `python3-tk`.
- **Ingin memulai dari data kosong** → hapus folder `data/` atau gunakan tombol **Reset Aplikasi** di halaman Pengaturan.
- **Layar penuh** → tekan `F11` (aktif/nonaktif) dan `Esc` untuk keluar dari layar penuh.
