"""Pengujian otomatis (pytest) untuk memverifikasi OOP, database, service, dan ekspor LuluCraft."""
from __future__ import annotations

import os
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from database.db_manager import DatabaseManager
from database.seeder import seed_database
from models.material import BahanBaku
from models.order import ItemTransaksi, PesananCustom, Transaksi
from models.product import (
    PaketHampers,
    ProdukAksesori,
    ProdukAromaterapi,
    ProdukDekorasi,
    ProdukKerajinan,
    ProdukRajut,
)
from models.user import Admin, Kasir
from services.analytics_service import AnalyticsService
from services.auth_service import AuthService
from services.craft_service import CraftService
from services.export_service import ExportService
from services.order_service import OrderService


@pytest.fixture()
def env():
    with tempfile.TemporaryDirectory() as tmp:
        db_path = os.path.join(tmp, "test_lulucraft.db")
        db = DatabaseManager(db_path)
        seed_database(db)
        yield {
            "tmp": tmp,
            "db": db,
            "auth": AuthService(db),
            "craft": CraftService(db),
            "orders": OrderService(db),
            "analytics": AnalyticsService(db),
        }


def test_oop_abstraction_and_polymorphism():
    # ProdukKerajinan bersifat abstrak sehingga tidak bisa diinstansiasi langsung
    with pytest.raises(TypeError):
        ProdukKerajinan(kode="X", nama="X", kategori="Rajut", harga_jual=1000, hpp=500, stok=1)  # type: ignore[abstract]

    rajut = ProdukRajut(kode="R1", nama="Boneka", harga_jual=80000, hpp=40000, stok=5)
    lilin = ProdukAromaterapi(kode="A1", nama="Lilin", harga_jual=60000, hpp=30000, stok=5)
    bunga = ProdukDekorasi(kode="D1", nama="Bunga", harga_jual=45000, hpp=20000, stok=5)
    ganci = ProdukAksesori(kode="K1", nama="Ganci", harga_jual=25000, hpp=10000, stok=5)
    hampers = PaketHampers(komponen=["Lilin", "Bunga"], kode="H1", nama="Gift Box", harga_jual=140000, hpp=70000, stok=3)

    assert rajut.tarif_tenaga_kerja_jam() != ganci.tarif_tenaga_kerja_jam()
    assert "Rajut" in rajut.info_spesifikasi()
    assert "Aromaterapi" in lilin.info_spesifikasi()
    assert "Dekorasi" in bunga.info_spesifikasi()
    assert "Aksesori" in ganci.info_spesifikasi()
    assert "Isi Paket" in hampers.info_spesifikasi()

    # Encapsulation validation
    with pytest.raises(ValueError):
        rajut.stok = -1
    with pytest.raises(ValueError):
        rajut.harga_jual = 0


def test_auth_login_and_rbac(env):
    auth: AuthService = env["auth"]
    admin = auth.login("admin", "admin123")
    assert isinstance(admin, Admin)
    assert admin.boleh_kelola_sistem() is True
    assert "settings" in admin.hak_akses()

    auth.logout()
    kasir = auth.login("kasir", "kasir123")
    assert isinstance(kasir, Kasir)
    assert kasir.boleh_kelola_sistem() is False
    assert "settings" not in kasir.hak_akses()

    with pytest.raises(ValueError):
        auth.login("admin", "salahbanget")


def test_catalog_and_material_crud(env):
    craft: CraftService = env["craft"]
    prods = craft.list_products()
    assert len(prods) >= 10  # 9 produk utama + 1 hampers

    new_p = ProdukRajut(kode="LC-TEST", nama="Syal Test", harga_jual=95000, hpp=45000, stok=4)
    saved = craft.save_product(new_p)
    assert saved.id is not None
    assert craft.get_product(saved.id) is not None
    craft.delete_product(saved.id)
    assert craft.get_product(saved.id) is None

    mat = BahanBaku(kode="BB-T1", nama="Benang Test", kategori="Rajut", stok=5, satuan="gulung", stok_minimum=3, harga_satuan=12000)
    saved_m = craft.save_material(mat)
    assert saved_m.id is not None
    craft.adjust_material_stock(saved_m.id, "MASUK", 4, "Restock uji")
    craft.adjust_material_stock(saved_m.id, "KELUAR", 2, "Pakai uji")
    updated = [m for m in craft.list_materials() if m.id == saved_m.id][0]
    assert updated.stok == 7

    with pytest.raises(ValueError):
        craft.adjust_material_stock(saved_m.id, "KELUAR", 50, "Kebanyakan")


def test_pos_checkout_and_exports(env):
    craft: CraftService = env["craft"]
    orders: OrderService = env["orders"]
    prod = craft.list_products()[0]
    stok_awal = prod.stok

    tx = Transaksi(
        nomor_nota=orders.generate_nomor_nota(),
        items=[ItemTransaksi(prod.id, prod.nama, prod.harga_jual, prod.hpp, 2)],  # type: ignore[arg-type]
        nama_pelanggan="Pembeli Uji",
        diskon=5000,
        biaya_packing=3000,
        metode_bayar="Tunai",
        nominal_bayar=prod.harga_jual * 2 + 10000,
        kasir="Admin",
    )
    saved_tx = orders.checkout_pos(tx)
    assert saved_tx.id is not None
    prod_after = craft.get_product(prod.id)  # type: ignore[arg-type]
    assert prod_after is not None and prod_after.stok == stok_awal - 2

    detail = orders.get_transaction_detail(saved_tx.id)
    assert detail is not None
    pdf_path = ExportService.export_receipt_pdf(detail, craft.get_settings(), os.path.join(env["tmp"], "struk.pdf"))
    assert os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000

    csv_path = ExportService.export_sales_csv(orders.list_transactions(), os.path.join(env["tmp"], "sales.csv"))
    assert os.path.exists(csv_path) and os.path.getsize(csv_path) > 100

    rep_pdf = ExportService.export_report_pdf(
        orders.list_transactions(),
        env["analytics"].profit_loss_report(),
        craft.get_settings(),
        target_path=os.path.join(env["tmp"], "report.pdf"),
    )
    assert os.path.exists(rep_pdf) and os.path.getsize(rep_pdf) > 1500


def test_custom_order_workflow(env):
    orders: OrderService = env["orders"]
    po = PesananCustom(
        kode_po=orders.generate_kode_po(),
        nama_pelanggan="Tes Pelanggan",
        kontak="08123456789",
        nama_produk="Selimut Perca Custom",
        kategori="Rajut",
        jumlah=1,
        detail_custom="Warna earthy",
        total_harga=300000,
        dp_dibayar=100000,
        deadline="2026-12-31",
    )
    saved = orders.create_custom_order(po)
    assert saved.id is not None
    assert saved.sisa_tagihan == 200000

    orders.update_po_status(saved.id, "Proses Pembuatan")
    paid = orders.pay_po(saved.id, 200000)
    assert paid.is_lunas is True

    with pytest.raises(ValueError):
        orders.pay_po(saved.id, 5000)
