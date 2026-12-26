"""Unit test lengkap untuk model OOP, repository SQLite, auth, geospasial, ekspor & impor."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import config
from database.connection import DatabaseManager
from database.repositories import (
    ActivityLogRepository,
    KategoriRepository,
    UMKMRepository,
    UserRepository,
    WilayahRepository,
)
from database.seed import seed_database
from models.base import BaseEntity
from models.kategori import KategoriUsaha
from models.umkm import UMKM
from models.user import Role
from services.auth_service import AuthService
from services.backup_service import BackupService
from services.export_service import (
    BaseExporter,
    CSVExporter,
    ExcelExporter,
    LeafletHTMLExporter,
    PDFExporter,
)
from services.geo_service import GeoService
from services.import_service import ImportService
from services.stats_service import StatsService
from utils.validators import format_rupiah, is_valid_hex_color, is_valid_phone, parse_float


class TestSiPetaUMKM(unittest.TestCase):
    """Menguji seluruh lapisan non-GUI pada database SQLite sementara."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)
        self.db_path = self.tmp_dir / "test_siantar.db"
        self.db = DatabaseManager(self.db_path)
        seed_database(self.db)
        self.kat_repo = KategoriRepository(self.db)
        self.wil_repo = WilayahRepository(self.db)
        self.umkm_repo = UMKMRepository(self.db)
        self.user_repo = UserRepository(self.db)
        self.log_repo = ActivityLogRepository(self.db)
        self.auth = AuthService(self.user_repo, self.log_repo)

    def tearDown(self) -> None:
        self.db.close()
        self._tmp.cleanup()

    def test_seed_contains_8_kecamatan_and_42_umkm(self) -> None:
        self.assertEqual(len(self.wil_repo.get_all()), 8)
        self.assertEqual(len(self.kat_repo.get_all()), 8)
        self.assertEqual(self.umkm_repo.count_all(), 42)

    def test_oop_inheritance_and_polymorphism(self) -> None:
        entities: list[BaseEntity] = [
            *self.kat_repo.get_all()[:1],
            *self.wil_repo.get_all()[:1],
            *self.umkm_repo.get_all()[:1],
            *self.user_repo.get_all()[:1],
        ]
        self.assertEqual(len(entities), 4)
        for ent in entities:
            self.assertIsInstance(ent, BaseEntity)
            self.assertTrue(ent.is_valid())
            self.assertIsInstance(ent.to_dict(), dict)
            self.assertTrue(len(ent.display_summary()) > 0)

    def test_validation_rules(self) -> None:
        self.assertTrue(is_valid_hex_color("#0D9488"))
        self.assertFalse(is_valid_hex_color("ZZZ"))
        self.assertTrue(is_valid_phone("0812-3456-7890"))
        self.assertFalse(is_valid_phone("abc"))
        ok, val = parse_float("15.000.000")
        self.assertTrue(ok)
        self.assertEqual(val, 15_000_000.0)
        self.assertEqual(format_rupiah(15_000_000), "Rp 15.000.000")

        invalid_umkm = UMKM(kode="", nama_usaha="A", nama_pemilik="B", kategori_id=0, kecamatan_id=0, alamat="Jl")
        self.assertGreaterEqual(len(invalid_umkm.validate()), 5)

    def test_umkm_crud_and_search(self) -> None:
        kat = self.kat_repo.get_by_name("Kopi & Kafe")
        kec = self.wil_repo.get_by_name("Siantar Barat")
        assert kat and kat.id and kec and kec.id

        baru = self.umkm_repo.create(
            UMKM(
                kode="PS-999",
                nama_usaha="Kopi Uji Coba Siantar",
                nama_pemilik="Tester OOP",
                kategori_id=kat.id,
                kecamatan_id=kec.id,
                alamat="Jl. Merdeka No. 1",
                omzet_bulanan=12_500_000,
                jumlah_karyawan=3,
                latitude=2.9600,
                longitude=99.0640,
            )
        )
        self.assertIsNotNone(baru.id)
        found = self.umkm_repo.search(keyword="Uji Coba")
        self.assertEqual(len(found), 1)

        baru.nama_usaha = "Kopi Uji Coba Updated"
        updated = self.umkm_repo.update(baru)
        self.assertEqual(updated.nama_usaha, "Kopi Uji Coba Updated")

        assert updated.id is not None
        self.assertTrue(self.umkm_repo.delete(updated.id))
        self.assertIsNone(self.umkm_repo.get_by_kode("PS-999"))

    def test_auth_and_rbac(self) -> None:
        ok, _, user = self.auth.login("admin", "admin123")
        self.assertTrue(ok)
        self.assertEqual(user.role, Role.ADMIN)
        self.assertTrue(self.auth.can("users:manage"))

        self.auth.logout()
        ok_bad, _, _ = self.auth.login("admin", "salah")
        self.assertFalse(ok_bad)

        ok_p, _, p_user = self.auth.login("pimpinan", "pimpinan123")
        self.assertTrue(ok_p)
        self.assertEqual(p_user.role, Role.PIMPINAN)
        self.assertFalse(self.auth.can("umkm:delete"))
        self.assertTrue(self.auth.can("report:export"))

    def test_geo_haversine_and_radius(self) -> None:
        dist_zero = GeoService.haversine_km(config.DEFAULT_LAT, config.DEFAULT_LNG, config.DEFAULT_LAT, config.DEFAULT_LNG)
        self.assertAlmostEqual(dist_zero, 0.0, places=5)

        items = self.umkm_repo.get_all()
        within = GeoService.filter_within_radius(config.DEFAULT_LAT, config.DEFAULT_LNG, 2.0, items)
        self.assertGreater(len(within), 0)
        # Pastikan urut dari yang terdekat
        dists = [d for _, d in within]
        self.assertEqual(dists, sorted(dists))

        nearest = GeoService.find_nearest(items[0], items, limit=5)
        self.assertEqual(len(nearest), 5)

    def test_stats_service(self) -> None:
        items = self.umkm_repo.get_all()
        stats = StatsService.compute(items)
        self.assertEqual(stats.total_umkm, 42)
        self.assertEqual(stats.total_kecamatan, 8)
        self.assertGreater(stats.total_omzet, 0)
        self.assertEqual(sum(stats.per_skala.values()), 42)

    def test_polymorphic_exporters(self) -> None:
        items = self.umkm_repo.get_all()[:15]
        exporters: list[tuple[BaseExporter, str]] = [
            (CSVExporter(), "out.csv"),
            (ExcelExporter(), "out.xlsx"),
            (PDFExporter(), "out.pdf"),
            (LeafletHTMLExporter(), "out.html"),
        ]
        for exp, fname in exporters:
            out = exp.export(items, self.tmp_dir / fname)
            self.assertTrue(out.exists(), f"{exp.format_name} gagal membuat file")
            self.assertGreater(out.stat().st_size, 100)

    def test_csv_import_and_template(self) -> None:
        tpl = ImportService.write_template(self.tmp_dir / "template.csv")
        svc = ImportService(self.umkm_repo, self.kat_repo, self.wil_repo)
        res = svc.import_csv(tpl)
        self.assertEqual(res.inserted, 1)
        self.assertEqual(res.skipped, 0)
        self.assertEqual(self.umkm_repo.count_all(), 43)

        # Impor ulang file yang sama -> duplikat dilewati
        res2 = svc.import_csv(tpl)
        self.assertEqual(res2.inserted, 0)
        self.assertEqual(res2.skipped, 1)

    def test_backup_and_restore(self) -> None:
        bk = BackupService(self.db)
        backup_file = bk.backup(self.tmp_dir / "snap.db")
        self.assertTrue(backup_file.exists())

        # Tambah kategori baru lalu restore
        self.kat_repo.create(KategoriUsaha(nama="Kategori Sementara", warna_marker="#123456"))
        self.assertEqual(len(self.kat_repo.get_all()), 9)

        bk.restore(backup_file)
        self.assertEqual(len(KategoriRepository(self.db).get_all()), 8)


if __name__ == "__main__":
    unittest.main()
