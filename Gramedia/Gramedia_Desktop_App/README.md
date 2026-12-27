# Gramedia Desktop App

Aplikasi desktop simulasi toko buku dan produk Gramedia untuk pembelajaran
Pemrograman Berorientasi Objek (PBO). Dibangun menggunakan Python, Tkinter,
dan SQLite.

## Fitur
- Registrasi dan login pengguna.
- Beranda dengan banner promosi dari `images/banner_gramedia.jpg`.
- Kategori Semua, Buku, Alat Tulis, Tas, dan Mainan.
- Katalog produk dengan gambar, harga, dan deskripsi singkat.
- Pencarian produk.
- Keranjang dengan tambah/kurangi kuantitas dan hapus produk.
- Checkout simulasi dengan data penerima, pengiriman, dan pembayaran.
- Penyimpanan pengguna dan pesanan menggunakan SQLite.
- Tautan ke kanal sosial media Gramedia.
- Area beranda, katalog, dan checkout yang dapat di-scroll.

## Persyaratan
- Python 3.10 atau lebih baru.
- Pillow (untuk pemrosesan dan tampilan gambar).

## Cara menjalankan
Buka folder proyek ini di Visual Studio Code, lalu jalankan pada terminal:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Gambar
Simpan gambar promosi dengan nama `banner_gramedia.jpg` di folder `images`.
Gambar produk berada di folder yang sama. Jika suatu gambar produk belum
tersedia, aplikasi menampilkan placeholder sehingga aplikasi tetap dapat dibuka.

## Struktur proyek
```text
Gramedia_Desktop_App/
├── data/
│   └── gramedia_desktop.db
├── gramedia/
│   ├── app.py
│   ├── auth.py
│   ├── commerce.py
│   ├── config.py
│   ├── database.py
│   ├── home.py
│   └── ui_components.py
├── images/
├── main.py
├── requirements.txt
└── README.md
```

## Catatan
Pembayaran dan checkout merupakan simulasi pembelajaran, bukan transaksi
komersial sungguhan.
