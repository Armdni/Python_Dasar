"""Lapisan Model OOP LuluCraft.

Menunjukkan penerapan empat pilar OOP secara natural:
- Abstraction  : Entitas (ABC), Pengguna (ABC), ProdukKerajinan (ABC)
- Encapsulation: atribut privat + @property dengan validasi input
- Inheritance  : Admin/Kasir <- Pengguna; ProdukRajut/ProdukAromaterapi/
                 ProdukDekorasi/ProdukAksesori/PaketHampers <- ProdukKerajinan
- Polymorphism : info_spesifikasi(), estimasi_pengerjaan(), hitung_hpp_saran(),
                 hak_akses(), dan boleh_hapus_data()
"""
from .base import Entitas
from .user import Pengguna, Admin, Kasir, buat_pengguna
from .product import (
    ProdukKerajinan,
    ProdukRajut,
    ProdukAromaterapi,
    ProdukDekorasi,
    ProdukAksesori,
    PaketHampers,
    buat_produk_dari_dict,
    KATEGORI_LIST,
)
from .material import BahanBaku
from .customer import Pelanggan
from .order import ItemTransaksi, Transaksi, PesananCustom, STATUS_PO_LIST
from .expense import Pengeluaran

__all__ = [
    "Entitas",
    "Pengguna",
    "Admin",
    "Kasir",
    "buat_pengguna",
    "ProdukKerajinan",
    "ProdukRajut",
    "ProdukAromaterapi",
    "ProdukDekorasi",
    "ProdukAksesori",
    "PaketHampers",
    "buat_produk_dari_dict",
    "KATEGORI_LIST",
    "BahanBaku",
    "Pelanggan",
    "ItemTransaksi",
    "Transaksi",
    "PesananCustom",
    "STATUS_PO_LIST",
    "Pengeluaran",
]
