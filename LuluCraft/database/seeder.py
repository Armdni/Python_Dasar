"""Pengisi data awal (seeder) realistis untuk toko UMKM LuluCraft."""
from __future__ import annotations

from datetime import datetime, timedelta
import hashlib
import os

from .db_manager import DatabaseManager


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Menghasilkan hash password aman menggunakan PBKDF2-HMAC-SHA256."""
    actual_salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), actual_salt, 100_000)
    return f"{actual_salt.hex()}:{digest.hex()}"


def seed_database(db: DatabaseManager) -> None:
    """Mengisi data awal hanya jika tabel terkait masih kosong."""
    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # 1. Pengaturan toko default
    defaults = {
        "store_name": "LuluCraft",
        "store_tagline": "HANDMADE • HEARTMADE",
        "store_address": "Jl. Mawar No. 18, Bandung",
        "store_phone": "0812-3456-7890",
        "store_instagram": "@lulucraft.id",
        "announcement": "LuluCraft Studio  •  Kerajinan Tangan Penuh Kasih, Dibuat dalam Batch Kecil",
    }
    for k, v in defaults.items():
        if db.fetch_one("SELECT key FROM settings WHERE key = ?", (k,)) is None:
            db.execute("INSERT INTO settings (key, value) VALUES (?, ?)", (k, v))

    # 2. Akun pengguna awal (Admin & Kasir)
    if db.fetch_one("SELECT id FROM users LIMIT 1") is None:
        db.execute(
            "INSERT INTO users (username, nama_lengkap, password_hash, peran, aktif, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("admin", "Lulu Amalia (Owner)", hash_password("admin123"), "admin", 1, today_str),
        )
        db.execute(
            "INSERT INTO users (username, nama_lengkap, password_hash, peran, aktif, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("kasir", "Nadia Putri (Staf)", hash_password("kasir123"), "kasir", 1, today_str),
        )

    # 3. Katalog 9 produk utama LuluCraft + 1 Paket Hampers
    if db.fetch_one("SELECT id FROM products LIMIT 1") is None:
        products = [
            (
                "LC-AK01", "Gantungan Kunci Kelinci & Daisy", "Aksesori", 25000, 11000, 18, 5,
                "Cream, Mocha, Sage", "Ready", 1, "gantungan_kunci.png", "BESTSELLER",
                "Gantungan kunci rajut tangan karakter kelinci & bunga daisy dengan ring kuningan antik.",
                "Benang Katun & Ring Brass"
            ),
            (
                "LC-RJ01", "Boneka Rajut Kelinci Lulu", "Rajut", 85000, 42000, 9, 3,
                "Oatmeal, Terracotta, Sand", "Ready", 3, "boneka_rajut.png", "BESTSELLER",
                "Amigurumi kelinci rajut lembut dengan pita olive. Aman untuk anak & hadiah spesial.",
                "Milk Cotton 5ply & Dakron Grade A"
            ),
            (
                "LC-AK02", "Pembatas Buku Lily & Macrame", "Aksesori", 22000, 8500, 14, 5,
                "Lily Putih, Olive Woven", "Ready", 1, "pembatas_buku.png", "NEW",
                "Set pembatas buku bunga lili kering press dan macrame tassel tangan.",
                "Kertas Katun Press & Tali Macrame"
            ),
            (
                "LC-DK01", "Bunga Kecil Kering Mini Bouquet", "Dekorasi", 48000, 21000, 11, 4,
                "Lagurus, Daisy, Lavender", "Ready", 1, "bunga_kering.png", "",
                "Buket mungil bunga kering asli dalam balutan kertas kraft & tali rami (termasuk vas mini).",
                "Lagurus, Daisy & Eucalyptus Kering"
            ),
            (
                "LC-AR01", "Lilin Aromaterapi Amber Soy", "Aromaterapi", 65000, 30000, 12, 4,
                "Lavender, Vanilla, Sandalwood", "Ready", 2, "lilin_aromaterapi.png", "BESTSELLER",
                "Lilin soy wax alami tuangan tangan dalam jar kaca amber dengan tutup gabus rustic.",
                "100% Soy Wax • Lavender & Vanilla (120gr)"
            ),
            (
                "LC-RJ02", "Topi Rajut Beanie Cable Cream", "Rajut", 78000, 36000, 2, 4,
                "Cream, Olive, Warm Brown", "PO", 4, "topi_rajut.png", "",
                "Topi rajut motif kepang lembut, hangat, dan breathable untuk dewasa maupun anak.",
                "Wol Katun Lembut • Ukuran All Size"
            ),
            (
                "LC-RJ03", "Tas Rajut Tote Artisan", "Rajut", 165000, 82000, 5, 2,
                "Natural Linen, Mocha", "PO", 5, "tas_rajut.png", "NEW",
                "Tas bahu rajut tangan kokoh bertekstur padat, muat laptop 13 inch dan buku catatan.",
                "Benang Polycotton Tebal • Furing Linen"
            ),
            (
                "LC-AK03", "Gelang Manik Kayu & Macrame", "Aksesori", 28000, 10500, 3, 5,
                "Terracotta Mix, Olive Daisy", "Ready", 1, "gelang.png", "",
                "Gelang handmade kombinasi manik kayu, batu earthy, dan kepangan macrame charm bunga.",
                "Manik Kayu, Clay & Tali Waxed"
            ),
            (
                "LC-RJ04", "Selimut Rajut & Perca Patchwork", "Rajut", 320000, 165000, 2, 2,
                "120×150 cm, 150×200 cm", "PO", 10, "selimut_rajut.png", "LIMITED",
                "Selimut motif perca hangat dengan lapisan tepi rajut tangan bernuansa earthy.",
                "Katun Perca Premium & Benang Rajut"
            ),
            (
                "LC-HM01", "Paket Hampers LuluCraft Serenity", "Hampers", 145000, 74000, 6, 3,
                "Birthday, Wisuda, Gift", "Ready", 2, "hampers_gift.png", "BESTSELLER",
                "Gift box eksklusif pita olive lengkap dengan kartu ucapan personal & bunga mini.",
                "Lilin Aromaterapi, Bunga Kecil Kering, Pembatas Buku, Kartu Ucapan"
            ),
        ]
        for p in products:
            db.execute(
                """INSERT INTO products
                (kode, nama, kategori, harga_jual, hpp, stok, stok_minimum, varian,
                 tipe_stok, estimasi_hari, gambar, badge, deskripsi, atribut_khusus, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (*p, today_str),
            )

    # 4. Bahan baku awal
    if db.fetch_one("SELECT id FROM materials LIMIT 1") is None:
        materials = [
            ("BB-001", "Benang Milk Cotton Cream", "Rajut", 14, "gulung", 6, 14500, "Toko Benang Surya"),
            ("BB-002", "Benang Milk Cotton Terracotta", "Rajut", 3, "gulung", 5, 14500, "Toko Benang Surya"),
            ("BB-003", "Benang Polycotton Natural (Tas)", "Rajut", 6, "gulung", 4, 24000, "Rajut Sentosa"),
            ("BB-004", "Soy Wax Flakes Natural", "Aromaterapi", 2.4, "kg", 2.0, 78000, "Aroma Botani ID"),
            ("BB-005", "Essential Oil Lavender", "Aromaterapi", 85, "ml", 100, 1200, "Aroma Botani ID"),
            ("BB-006", "Jar Kaca Amber 120gr + Tutup Gabus", "Aromaterapi", 18, "pcs", 10, 8500, "Kaca Kita"),
            ("BB-007", "Kain Perca Katun Motif Earthy", "Perca", 12, "meter", 5, 18000, "Pasar Baru Tekstil"),
            ("BB-008", "Bunga Lagurus & Daisy Kering", "Dekorasi", 4, "ikat", 6, 22000, "Flora Kering BDG"),
            ("BB-009", "Ring Gantungan Kunci Brass", "Aksesori", 35, "pcs", 15, 2200, "Aksesori Kriya"),
            ("BB-010", "Box Kraft Hampers + Pita Olive", "Kemasan", 9, "set", 8, 9500, "Kemas Eco"),
        ]
        for m in materials:
            db.execute(
                """INSERT INTO materials
                (kode, nama, kategori, stok, satuan, stok_minimum, harga_satuan, supplier, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (*m, today_str),
            )

    # 5. Pelanggan awal
    if db.fetch_one("SELECT id FROM customers LIMIT 1") is None:
        customers = [
            ("Rina Wijaya", "0813-9011-2233", "Jl. Dipatiukur No. 41, Bandung", "Suka warna cream & sage"),
            ("Dimas Pratama", "0857-4455-8899", "Jl. Kaliurang KM 5, Yogyakarta", "Langganan hampers ulang tahun"),
            ("Alya Maharani", "0812-7788-3344", "Jl. Kemang Timur No. 9, Jakarta", "Reseller aksesori rajut"),
            ("Sinta Kusuma", "0821-6655-4433", "Jl. Soekarno Hatta No. 12, Malang", "Sering pesan custom selimut"),
            ("Bima Saputra", "0878-2211-9900", "Jl. Dago Pakar No. 7, Bandung", "Peminat lilin lavender"),
        ]
        for c in customers:
            db.execute(
                "INSERT INTO customers (nama, telepon, alamat, catatan, created_at) VALUES (?, ?, ?, ?, ?)",
                (*c, today_str),
            )

    # 6. Riwayat transaksi 14 hari terakhir (agar grafik Dashboard langsung hidup!)
    if db.fetch_one("SELECT id FROM transactions LIMIT 1") is None:
        prod_rows = {r["kode"]: r for r in db.fetch_all("SELECT * FROM products")}
        sample_sales = [
            (12, "Rina Wijaya", "Transfer", [("LC-RJ01", 1), ("LC-AK01", 2)]),
            (10, "Bima Saputra", "QRIS", [("LC-AR01", 2), ("LC-AK02", 1)]),
            (9, "Alya Maharani", "Transfer", [("LC-AK01", 4), ("LC-AK03", 3)]),
            (7, "Pelanggan Umum", "Tunai", [("LC-DK01", 2), ("LC-AR01", 1)]),
            (6, "Dimas Pratama", "QRIS", [("LC-HM01", 2)]),
            (5, "Sinta Kusuma", "Transfer", [("LC-RJ03", 1), ("LC-AK02", 2)]),
            (4, "Pelanggan Umum", "Tunai", [("LC-RJ02", 1), ("LC-AK01", 2)]),
            (3, "Rina Wijaya", "QRIS", [("LC-HM01", 1), ("LC-DK01", 1)]),
            (2, "Bima Saputra", "Transfer", [("LC-AR01", 3), ("LC-AK03", 2)]),
            (1, "Alya Maharani", "QRIS", [("LC-RJ01", 2), ("LC-RJ04", 1)]),
            (0, "Dimas Pratama", "Tunai", [("LC-HM01", 1), ("LC-AK01", 2)]),
        ]
        for idx, (days_ago, cust, method, lines) in enumerate(sample_sales, start=1):
            dt = now - timedelta(days=days_ago, hours=(idx % 6))
            tgl_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            nota = f"LC-{dt.strftime('%Y%m%d')}-{idx:03d}"
            items_data = []
            subtotal = 0.0
            total_hpp = 0.0
            for kode, qty in lines:
                pr = prod_rows[kode]
                sub = pr["harga_jual"] * qty
                hpp_sub = pr["hpp"] * qty
                subtotal += sub
                total_hpp += hpp_sub
                items_data.append((pr["id"], pr["nama"], pr["harga_jual"], pr["hpp"], qty, sub))
            diskon = 10000.0 if subtotal >= 250000 else 0.0
            packing = 5000.0 if "LC-HM01" not in [x[0] for x in lines] and idx % 3 == 0 else 0.0
            grand = subtotal - diskon + packing
            laba = (subtotal - diskon) - total_hpp
            tx_id = db.execute(
                """INSERT INTO transactions
                (nomor_nota, pelanggan_id, nama_pelanggan, subtotal, diskon, biaya_packing,
                 grand_total, total_hpp, laba_kotor, metode_bayar, nominal_bayar, kembalian,
                 kasir, catatan, tanggal)
                VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)""",
                (nota, cust, subtotal, diskon, packing, grand, total_hpp, laba, method, grand, "Lulu Amalia (Owner)", "", tgl_str),
            )
            for pid, pname, price, hpp, qty, sub in items_data:
                db.execute(
                    """INSERT INTO transaction_items
                    (transaction_id, produk_id, nama_produk, harga_satuan, hpp_satuan, qty, subtotal, catatan)
                    VALUES (?, ?, ?, ?, ?, ?, ?, '')""",
                    (tx_id, pid, pname, price, hpp, qty, sub),
                )

    # 7. Pesanan Custom / Pre-Order (PO) aktif dengan deadline dekat
    if db.fetch_one("SELECT id FROM custom_orders LIMIT 1") is None:
        orders = [
            (
                "PO-2026-001", "Rina Wijaya", "0813-9011-2233", "Selimut Rajut & Perca Patchwork",
                "Rajut", 1, "Ukuran 150x200 cm, dominan cream, olive & terracotta, tambah bordir inisial 'RW'",
                350000, 175000, (now + timedelta(days=2)).strftime("%Y-%m-%d"), "Finishing & Packing"
            ),
            (
                "PO-2026-002", "Nadia Kusuma", "0812-3344-5566", "Lilin Aromaterapi Souvenir",
                "Aromaterapi", 10, "Aroma Sandalwood & Lavender mix, stiker ucapan pernikahan 'Nadia & Rafi'",
                580000, 300000, (now + timedelta(days=3)).strftime("%Y-%m-%d"), "Proses Pembuatan"
            ),
            (
                "PO-2026-003", "Clara Tan", "0856-7711-2200", "Boneka Rajut Kelinci Lulu",
                "Rajut", 2, "Pita dusty pink & sage, dalam 1 box hampers dengan kartu ucapan wisuda",
                195000, 100000, (now + timedelta(days=1)).strftime("%Y-%m-%d"), "Siap Kirim"
            ),
            (
                "PO-2026-004", "Farhan Aditya", "0821-8899-0011", "Tas Rajut Tote Artisan",
                "Rajut", 1, "Warna warm mocha, tali bahu lebih panjang 5cm + saku resleting dalam",
                185000, 80000, (now + timedelta(days=6)).strftime("%Y-%m-%d"), "Antrean"
            ),
        ]
        for o in orders:
            db.execute(
                """INSERT INTO custom_orders
                (kode_po, nama_pelanggan, kontak, nama_produk, kategori, jumlah, detail_custom,
                 total_harga, dp_dibayar, deadline, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (*o, today_str),
            )

    # 8. Pengeluaran operasional bulan ini
    if db.fetch_one("SELECT id FROM expenses LIMIT 1") is None:
        expenses = [
            ((now - timedelta(days=11)).strftime("%Y-%m-%d"), "Bahan Baku", "Restock benang milk cotton & polycotton", 285000),
            ((now - timedelta(days=8)).strftime("%Y-%m-%d"), "Kemasan", "Pembelian box kraft, pita olive & bubble wrap", 145000),
            ((now - timedelta(days=4)).strftime("%Y-%m-%d"), "Operasional", "Listrik & kuota internet studio", 120000),
            ((now - timedelta(days=2)).strftime("%Y-%m-%d"), "Promosi", "Cetak stiker logo LuluCraft & kartu thank you", 75000),
        ]
        for e in expenses:
            db.execute(
                "INSERT INTO expenses (tanggal, kategori, deskripsi, nominal) VALUES (?, ?, ?, ?)",
                e,
            )
