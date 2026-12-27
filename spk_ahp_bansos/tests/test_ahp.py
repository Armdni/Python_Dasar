"""Pengujian unit untuk mesin AHP, model, dan layanan aplikasi."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import SPESIFIKASI_KRITERIA  # noqa: E402
from app.core.ahp import AHPSPK  # noqa: E402
from app.models.alternatif import Alternatif  # noqa: E402
from app.models.kriteria import Kriteria  # noqa: E402
from app.services.ekspor import ekspor_alternatif_csv, ekspor_ranking_csv  # noqa: E402
from app.services.spk_service import SPKService, ValidasiError  # noqa: E402


class TestMesinAHP(unittest.TestCase):
    def setUp(self):
        self.ahp = AHPSPK()

    def test_bobot_matriks_sederhana(self):
        matriks = [[1, 3], [1 / 3, 1]]
        hasil = self.ahp.uji_konsistensi(matriks)
        self.assertAlmostEqual(sum(hasil["bobot"]), 1.0, places=6)
        self.assertAlmostEqual(hasil["bobot"][0], 0.75, places=2)
        self.assertAlmostEqual(hasil["bobot"][1], 0.25, places=2)
        self.assertTrue(hasil["konsisten"])

    def test_matriks_contoh_konsisten(self):
        matriks = self.ahp.buat_matriks_contoh(len(SPESIFIKASI_KRITERIA))
        hasil = self.ahp.uji_konsistensi(matriks)
        self.assertTrue(hasil["konsisten"])
        self.assertLess(hasil["cr"], 0.10)
        self.assertAlmostEqual(sum(hasil["bobot"]), 1.0, places=6)

    def test_matriks_tidak_konsisten_terdeteksi(self):
        matriks = [[1, 9, 1 / 9], [1 / 9, 1, 9], [9, 1 / 9, 1]]
        hasil = self.ahp.uji_konsistensi(matriks)
        self.assertFalse(hasil["konsisten"])
        self.assertGreater(hasil["cr"], 0.10)

    def test_matriks_resiprokal_otomatis(self):
        matriks = [[1, 5], [2, 1]]  # nilai bawah bukan kebalikan dari atas
        self.ahp.uji_konsistensi(matriks)
        self.assertAlmostEqual(matriks[1][0], 1 / 5)

    def test_parse_dan_label_skala(self):
        self.assertAlmostEqual(self.ahp.parse_skala("1/3"), 1 / 3)
        self.assertEqual(self.ahp.parse_skala("7"), 7.0)
        self.assertEqual(self.ahp.label_skala(5.0), "5")
        self.assertEqual(self.ahp.label_skala(1 / 4), "1/4")

    def test_ranking_dan_kuota(self):
        kriteria = [
            Kriteria("umur", "Umur", "Benefit", 0.5),
            Kriteria("pendapatan", "Pendapatan", "Cost", 0.5),
        ]
        warga = [
            Alternatif(1, "3201016805740001", "A", {"umur": 70, "pendapatan": 400000}),
            Alternatif(2, "3201011503810002", "B", {"umur": 25, "pendapatan": 9000000}),
        ]
        hasil = self.ahp.hitung(kriteria, warga, kuota=1)
        self.assertEqual(hasil.ranking[0].alternatif.nama, "A")
        self.assertTrue(hasil.ranking[0].layak)
        self.assertFalse(hasil.ranking[1].layak)
        self.assertAlmostEqual(sum(b.persentase for b in hasil.ranking), 100.0, places=6)


class TestKriteriaDanAlternatif(unittest.TestCase):
    def test_skor_benefit_dan_cost(self):
        pendapatan = Kriteria("pendapatan", "Pendapatan", "Cost", 0.1)
        self.assertEqual(pendapatan.skor_dari(400000), 5)   # miskin -> skor tinggi
        self.assertEqual(pendapatan.skor_dari(5000000), 1)  # kaya -> skor rendah
        pendapatan.tipe = "Benefit"
        self.assertEqual(pendapatan.skor_dari(400000), 1)

    def test_skor_kriteria_lain(self):
        self.assertEqual(Kriteria("umur", "Umur", "Benefit", 0.1).skor_dari(70), 5)
        self.assertEqual(Kriteria("umur", "Umur", "Benefit", 0.1).skor_dari(20), 1)
        self.assertEqual(Kriteria("desil", "Desil", "Cost", 0.1).skor_dari(1), 5)
        self.assertEqual(Kriteria("desil", "Desil", "Cost", 0.1).skor_dari(10), 1)
        self.assertEqual(Kriteria("tanggungan", "Tanggungan", "Benefit", 0.1).skor_dari(9), 5)

    def test_validasi_properti(self):
        with self.assertRaises(ValueError):
            Kriteria("umur", "", "Benefit", 0.1)
        with self.assertRaises(ValueError):
            Kriteria("umur", "Umur", "Netral", 0.1)
        with self.assertRaises(ValueError):
            Kriteria("umur", "Umur", "Benefit", 1.5)


class TestLayananSPK(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._folder.name, "uji.db")
        self.layanan = SPKService(self.db_path)

    def tearDown(self):
        self.layanan.tutup()
        self._folder.cleanup()

    def test_kriteria_awal_sepuluh_dan_bobot_merata(self):
        daftar = self.layanan.daftar_kriteria()
        self.assertEqual(len(daftar), 10)
        self.assertAlmostEqual(sum(k.bobot for k in daftar), 1.0, places=2)
        self.assertEqual(daftar[0].nama, "Umur")
        self.assertEqual(daftar[-1].nama, "Disabilitas")

    def test_data_dummy_dan_ranking(self):
        jumlah = self.layanan.isi_data_dummy()
        self.assertEqual(jumlah, 18)
        self.assertEqual(self.layanan.isi_data_dummy(), 0)  # tidak dobel
        hasil = self.layanan.hitung_ranking()
        self.assertEqual(len(hasil.ranking), 18)
        self.assertEqual(hasil.jumlah_layak, self.layanan.kuota())
        skor = [b.skor for b in hasil.ranking]
        self.assertEqual(skor, sorted(skor, reverse=True))
        self.assertEqual(hasil.ranking[0].peringkat, 1)

    def test_tambah_ubah_hapus_alternatif(self):
        nilai_angka = {"umur": 45, "pendapatan": 1500000, "desil": 3, "tanggungan": 3}
        data = {s["key"]: (nilai_angka[s["key"]] if s["jenis"] == "angka" else s["pilihan"][0][0])
                for s in SPESIFIKASI_KRITERIA}
        alt = Alternatif(nik="3201016805749999", nama="Warga Uji", data=data)
        id_baru = self.layanan.simpan_alternatif(alt, baru=True)
        self.assertEqual(self.layanan.jumlah_alternatif(), 1)
        alt.nama = "Warga Uji Diubah"
        self.layanan.simpan_alternatif(alt, baru=False)
        self.assertEqual(self.layanan.daftar_alternatif()[0].nama, "Warga Uji Diubah")
        self.assertEqual(id_baru, alt.id)
        self.layanan.hapus_alternatif(id_baru)
        self.assertEqual(self.layanan.jumlah_alternatif(), 0)

    def test_validasi_input_tidak_valid(self):
        data = {s["key"]: 45 for s in SPESIFIKASI_KRITERIA if s["jenis"] == "angka"}
        with self.assertRaises(ValidasiError):
            self.layanan.simpan_alternatif(Alternatif(nik="123", nama="X", data=data))
        with self.assertRaises(ValidasiError):
            self.layanan.simpan_alternatif(Alternatif(nik="3201016805740001", nama="", data=data))
        # data dummy sudah terdaftar -> NIK tidak boleh ganda
        self.layanan.isi_data_dummy()
        with self.assertRaises(ValidasiError):
            self.layanan.simpan_alternatif(Alternatif(nik="3201016805740001", nama="Duplikat", data={}))

    def test_bobot_manual_dinormalkan(self):
        self.layanan.atur_bobot_manual("pendapatan", 0.25)
        daftar = self.layanan.daftar_kriteria()
        self.assertAlmostEqual(sum(k.bobot for k in daftar), 1.0, places=6)
        self.assertAlmostEqual(self.layanan.ambil_kriteria("pendapatan").bobot, 0.25, places=6)
        self.assertEqual(self.layanan.sumber_bobot(), "manual")
        with self.assertRaises(ValidasiError):
            self.layanan.atur_bobot_manual("pendapatan", 1.2)

    def test_simpan_matriks_dan_terapkan_bobot_ahp(self):
        matriks = self.layanan.matriks_contoh()
        hasil = self.layanan.uji_konsistensi(matriks)
        self.layanan.simpan_matriks_ahp(matriks)
        self.layanan.terapkan_bobot(hasil["bobot"], "ahp")
        self.assertEqual(self.layanan.sumber_bobot(), "ahp")
        tersimpan = self.layanan.ambil_matriks_ahp()
        self.assertEqual(len(tersimpan), 10)
        self.assertAlmostEqual(sum(k.bobot for k in self.layanan.daftar_kriteria()), 1.0, places=6)

    def test_kuota_dan_ekspor_csv(self):
        self.layanan.isi_data_dummy()
        self.layanan.atur_kuota(3)
        self.assertEqual(self.layanan.kuota(), 3)
        with self.assertRaises(ValidasiError):
            self.layanan.atur_kuota(0)
        hasil = self.layanan.hitung_ranking()
        self.assertEqual(hasil.jumlah_layak, 3)

        path_ranking = os.path.join(self._folder.name, "ranking.csv")
        ekspor_ranking_csv(path_ranking, self.layanan, hasil)
        with open(path_ranking, encoding="utf-8-sig") as berkas:
            isi = berkas.read()
        self.assertIn("LAPORAN HASIL PERANGKINGAN", isi)
        self.assertIn("Siti Aminah", isi)

        path_alt = os.path.join(self._folder.name, "alternatif.csv")
        ekspor_alternatif_csv(path_alt, self.layanan)
        self.assertTrue(os.path.getsize(path_alt) > 0)

    def test_reset_aplikasi(self):
        self.layanan.isi_data_dummy()
        self.layanan.atur_bobot_manual("umur", 0.4)
        self.layanan.reset_aplikasi()
        self.assertEqual(self.layanan.jumlah_alternatif(), 0)
        self.assertIsNone(self.layanan.ambil_matriks_ahp())
        self.assertAlmostEqual(sum(k.bobot for k in self.layanan.daftar_kriteria()), 1.0, places=6)
        self.assertEqual(self.layanan.sumber_bobot(), "manual")


if __name__ == "__main__":
    unittest.main(verbosity=2)
