SEKAR - Sistem Evaluasi Kelayakan Asistensi Rakyat
Aplikasi desktop Sistem Pendukung Keputusan menggunakan metode Analytical Hierarchy Process (AHP).

FITUR UTAMA
- Login petugas.
- Pengelolaan data warga: tambah, cari, ubah, dan hapus.
- Perbandingan berpasangan 10 kriteria menggunakan skala Saaty.
- Perhitungan bobot, Lambda Maks, CI, dan Consistency Ratio (CR).
- Perankingan otomatis berdasarkan skor AHP.
- Kuota maksimal 10 warga dengan skor tertinggi.
- Ekspor hasil perankingan ke CSV.
- Penyimpanan data menggunakan SQLite.

CARA MENJALANKAN
1. Ekstrak ZIP ke folder lokal.
2. Pastikan Python 3.10 atau lebih baru telah terpasang.
3. Buka folder hasil ekstrak di Visual Studio Code.
4. Jalankan melalui terminal:
      python main.py

TIDAK MEMERLUKAN INSTALASI PUSTAKA EKSTERNAL
Aplikasi menggunakan Tkinter dan SQLite yang tersedia bersama instalasi Python standar.

AKUN DEMO
Username : admin
Password : admin123

CATATAN
- Database sekar.db berada di folder proyek dan akan dibuat otomatis bila belum tersedia.
- Data awal contoh akan dimasukkan hanya ketika tabel warga masih kosong.
- Untuk seleksi, sistem mengurutkan seluruh warga berdasarkan skor akhir tertinggi.
  Maksimal 10 peringkat teratas berstatus "Masuk Kuota"; sisanya "Di Luar Kuota".
- Hasil perhitungan merupakan alat bantu keputusan dan tetap perlu diverifikasi petugas.
- Simpan salinan cadangan file sekar.db secara berkala.

STRUKTUR PROYEK
main.py          : titik awal aplikasi
login_gui.py     : antarmuka login
gui.py           : dashboard dan seluruh halaman aplikasi
database.py      : pengelolaan database SQLite
models.py        : model data pengguna dan warga
ahp_logic.py     : perhitungan AHP dan perankingan
assets/          : aset logo SEKAR
sekar.db         : basis data aplikasi
