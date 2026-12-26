"""Model Transaksi (POS), ItemTransaksi, dan PesananCustom (Pre-Order)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import Entitas

STATUS_PO_LIST = [
    "Antrean",
    "Proses Pembuatan",
    "Finishing & Packing",
    "Siap Kirim",
    "Selesai",
]


class ItemTransaksi:
    """Baris item pada keranjang belanja atau struk transaksi (Composition)."""

    def __init__(
        self,
        produk_id: int,
        nama_produk: str,
        harga_satuan: float,
        hpp_satuan: float,
        qty: int,
        catatan: str = "",
    ) -> None:
        if qty <= 0:
            raise ValueError("Kuantitas item harus lebih dari 0.")
        self.produk_id = int(produk_id)
        self.nama_produk = str(nama_produk)
        self.harga_satuan = float(harga_satuan)
        self.hpp_satuan = float(hpp_satuan)
        self.qty = int(qty)
        self.catatan = str(catatan or "").strip()

    @property
    def subtotal(self) -> float:
        return self.harga_satuan * self.qty

    @property
    def total_hpp(self) -> float:
        return self.hpp_satuan * self.qty

    @property
    def laba(self) -> float:
        return self.subtotal - self.total_hpp


class Transaksi(Entitas):
    """Transaksi penjualan kasir (POS) yang terdiri atas kumpulan ItemTransaksi."""

    def __init__(
        self,
        nomor_nota: str,
        items: List[ItemTransaksi],
        nama_pelanggan: str = "Pelanggan Umum",
        pelanggan_id: Optional[int] = None,
        diskon: float = 0.0,
        biaya_packing: float = 0.0,
        metode_bayar: str = "Tunai",
        nominal_bayar: float = 0.0,
        kasir: str = "",
        catatan: str = "",
        tanggal: Optional[str] = None,
        transaksi_id: Optional[int] = None,
    ) -> None:
        super().__init__(entity_id=transaksi_id, created_at=tanggal)
        self.nomor_nota = str(nomor_nota).strip().upper()
        self.items: List[ItemTransaksi] = list(items)
        self.nama_pelanggan = str(nama_pelanggan or "Pelanggan Umum").strip()
        self.pelanggan_id = pelanggan_id
        self.diskon = max(0.0, float(diskon))
        self.biaya_packing = max(0.0, float(biaya_packing))
        self.metode_bayar = str(metode_bayar or "Tunai").strip()
        self.nominal_bayar = max(0.0, float(nominal_bayar))
        self.kasir = str(kasir or "").strip()
        self.catatan = str(catatan or "").strip()

    @property
    def subtotal(self) -> float:
        return sum(i.subtotal for i in self.items)

    @property
    def total_hpp(self) -> float:
        return sum(i.total_hpp for i in self.items)

    @property
    def grand_total(self) -> float:
        return max(0.0, self.subtotal - self.diskon + self.biaya_packing)

    @property
    def laba_kotor(self) -> float:
        return (self.subtotal - self.diskon) - self.total_hpp

    @property
    def kembalian(self) -> float:
        if self.metode_bayar != "Tunai":
            return 0.0
        return max(0.0, self.nominal_bayar - self.grand_total)

    def validasi(self) -> None:
        if not self.items:
            raise ValueError("Keranjang belanja masih kosong.")
        if self.diskon > self.subtotal:
            raise ValueError("Diskon tidak boleh melebihi subtotal belanja.")
        if self.metode_bayar == "Tunai" and self.nominal_bayar < self.grand_total:
            raise ValueError("Nominal pembayaran tunai kurang dari total tagihan.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "nomor_nota": self.nomor_nota,
            "pelanggan_id": self.pelanggan_id,
            "nama_pelanggan": self.nama_pelanggan,
            "subtotal": self.subtotal,
            "diskon": self.diskon,
            "biaya_packing": self.biaya_packing,
            "grand_total": self.grand_total,
            "total_hpp": self.total_hpp,
            "laba_kotor": self.laba_kotor,
            "metode_bayar": self.metode_bayar,
            "nominal_bayar": self.nominal_bayar,
            "kembalian": self.kembalian,
            "kasir": self.kasir,
            "catatan": self.catatan,
            "tanggal": self._created_at,
        }


class PesananCustom(Entitas):
    """Pesanan Pre-Order (PO) / Custom khas UMKM kerajinan tangan."""

    def __init__(
        self,
        kode_po: str,
        nama_pelanggan: str,
        kontak: str,
        nama_produk: str,
        kategori: str,
        jumlah: int,
        detail_custom: str,
        total_harga: float,
        dp_dibayar: float = 0.0,
        deadline: str = "",
        status: str = "Antrean",
        po_id: Optional[int] = None,
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(entity_id=po_id, created_at=created_at)
        self.kode_po = str(kode_po).strip().upper()
        self.nama_pelanggan = str(nama_pelanggan).strip()
        self.kontak = str(kontak or "").strip()
        self.nama_produk = str(nama_produk).strip()
        self.kategori = str(kategori or "Rajut").strip()
        self.jumlah = int(jumlah)
        self.detail_custom = str(detail_custom or "").strip()
        self.total_harga = float(total_harga)
        self.dp_dibayar = float(dp_dibayar)
        self.deadline = str(deadline or "").strip()
        self.status = status if status in STATUS_PO_LIST else "Antrean"
        self.validasi()

    @property
    def sisa_tagihan(self) -> float:
        return max(0.0, self.total_harga - self.dp_dibayar)

    @property
    def is_lunas(self) -> bool:
        return self.dp_dibayar >= self.total_harga

    def tambah_pembayaran(self, nominal: float) -> None:
        if nominal <= 0:
            raise ValueError("Nominal pembayaran harus lebih dari Rp 0.")
        if nominal > self.sisa_tagihan:
            raise ValueError("Pembayaran melebihi sisa tagihan pesanan.")
        self.dp_dibayar += nominal

    def validasi(self) -> None:
        if not self.nama_pelanggan:
            raise ValueError("Nama pemesan wajib diisi.")
        if not self.nama_produk:
            raise ValueError("Nama produk custom wajib diisi.")
        if self.jumlah <= 0:
            raise ValueError("Jumlah pesanan harus minimal 1.")
        if self.total_harga <= 0:
            raise ValueError("Total harga pesanan harus lebih dari Rp 0.")
        if self.dp_dibayar < 0:
            raise ValueError("Nominal DP tidak boleh negatif.")
        if self.dp_dibayar > self.total_harga:
            raise ValueError("Nominal DP tidak boleh melebihi total harga.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self._id,
            "kode_po": self.kode_po,
            "nama_pelanggan": self.nama_pelanggan,
            "kontak": self.kontak,
            "nama_produk": self.nama_produk,
            "kategori": self.kategori,
            "jumlah": self.jumlah,
            "detail_custom": self.detail_custom,
            "total_harga": self.total_harga,
            "dp_dibayar": self.dp_dibayar,
            "deadline": self.deadline,
            "status": self.status,
            "created_at": self._created_at,
        }
