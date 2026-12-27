"""Layanan orkestrasi SPK: menghubungkan database, model, dan mesin AHP."""

import csv
import json
import re
from datetime import datetime

from app.config import (DATA_DUMMY, INSTANSI_DEFAULT, KEPALA_DEFAULT, KUOTA_DEFAULT,
                        SPESIFIKASI_KRITERIA)
from app.core.ahp import AHPSPK
from app.database.db import Database
from app.models.alternatif import Alternatif
from app.models.kriteria import Kriteria


class ValidasiError(Exception):
    """Kesalahan input yang ramah pengguna (ditampilkan di form)."""


class SPKService:
    """Facade aplikasi. Menggunakan komposisi: Database + metode AHP."""

    def __init__(self, db_path):
        self.db = Database(db_path)
        # Disimpan sebagai BaseSPK secara polimorfik (bisa diganti metode lain)
        self.metode = AHPSPK()

    # ================================================================ kriteria
    def daftar_kriteria(self) -> list:
        hasil = []
        for urutan, baris in enumerate(self.db.ambil_kriteria()):
            hasil.append(Kriteria(
                key=baris["key"], nama=baris["nama"], tipe=baris["tipe"],
                bobot=baris["bobot"], deskripsi=baris["deskripsi"],
                urutan=baris.get("urutan", urutan),
            ))
        return hasil

    def ambil_kriteria(self, key: str) -> Kriteria:
        for k in self.daftar_kriteria():
            if k.key == key:
                return k
        raise ValidasiError(f"Kriteria '{key}' tidak ditemukan.")

    def simpan_kriteria(self, kriteria: Kriteria):
        self.db.simpan_kriteria(kriteria)

    def atur_bobot_manual(self, key: str, bobot_baru: float):
        """Mengubah bobot satu kriteria lalu menormalkan bobot lainnya."""
        if not (0.0 < bobot_baru < 1.0):
            raise ValidasiError("Bobot harus lebih dari 0% dan kurang dari 100%.")
        daftar = self.daftar_kriteria()
        lainnya = [k for k in daftar if k.key != key]
        sisa = sum(k.bobot for k in lainnya)
        if sisa <= 0:
            faktor = 1.0 / len(lainnya) if lainnya else 0.0
            for k in lainnya:
                k.bobot = (1.0 - bobot_baru) * faktor
        else:
            faktor = (1.0 - bobot_baru) / sisa
            for k in lainnya:
                k.bobot = k.bobot * faktor
        bobot = {k.key: k.bobot for k in lainnya}
        bobot[key] = bobot_baru
        self.db.simpan_semua_bobot(bobot)
        self.db.simpan_pengaturan("sumber_bobot", "manual")

    def reset_bobot_merata(self):
        daftar = self.daftar_kriteria()
        sama = 1.0 / len(daftar)
        self.db.simpan_semua_bobot({k.key: sama for k in daftar})
        self.db.simpan_pengaturan("sumber_bobot", "manual")

    def terapkan_bobot(self, bobot_list: list, sumber: str = "ahp"):
        daftar = self.daftar_kriteria()
        total = sum(bobot_list) or 1.0
        peta = {k.key: nilai / total for k, nilai in zip(daftar, bobot_list)}
        self.db.simpan_semua_bobot(peta)
        self.db.simpan_pengaturan("sumber_bobot", sumber)

    def sumber_bobot(self) -> str:
        return self.db.ambil_pengaturan("sumber_bobot", "manual")

    # ================================================================== AHP
    def ambil_matriks_ahp(self):
        teks = self.db.ambil_pengaturan("matriks_ahp")
        if not teks:
            return None
        try:
            matriks = json.loads(teks)
        except json.JSONDecodeError:
            return None
        n = len(SPESIFIKASI_KRITERIA)
        if not isinstance(matriks, list) or len(matriks) != n:
            return None
        return matriks

    def simpan_matriks_ahp(self, matriks: list):
        self.db.simpan_pengaturan("matriks_ahp", json.dumps(matriks))

    def uji_konsistensi(self, matriks: list) -> dict:
        return self.metode.uji_konsistensi(matriks)

    def matriks_contoh(self) -> list:
        return self.metode.buat_matriks_contoh(len(SPESIFIKASI_KRITERIA))

    def status_konsistensi(self):
        """Ringkasan konsistensi matriks AHP tersimpan (None jika belum ada)."""
        matriks = self.ambil_matriks_ahp()
        if matriks is None:
            return None
        return self.metode.uji_konsistensi(matriks)

    # ============================================================ alternatif
    @staticmethod
    def parse_angka(teks) -> int:
        if isinstance(teks, (int, float)):
            return int(teks)
        bersih = re.sub(r"[^\d]", "", str(teks))
        if bersih == "":
            raise ValidasiError("Masukkan angka yang valid.")
        return int(bersih)

    def validasi_alternatif(self, nik: str, nama: str, data: dict, abaikan_id: int | None = None):
        nik = re.sub(r"\s+", "", str(nik or ""))
        if not re.fullmatch(r"\d{16}", nik):
            raise ValidasiError("NIK harus terdiri dari 16 digit angka.")
        nama = str(nama or "").strip()
        if len(nama) < 2:
            raise ValidasiError("Nama wajib diisi (minimal 2 karakter).")
        if len(nama) > 60:
            raise ValidasiError("Nama terlalu panjang (maksimal 60 karakter).")
        if self.db.nik_sudah_ada(nik, abaikan_id):
            raise ValidasiError("NIK tersebut sudah terdaftar sebagai calon penerima.")

        for spek in SPESIFIKASI_KRITERIA:
            key = spek["key"]
            nilai = data.get(key)
            if spek["jenis"] == "angka":
                try:
                    angka = int(nilai)
                except (TypeError, ValueError):
                    raise ValidasiError(f"{spek['nama']} harus berupa angka.")
                if angka < spek["min"] or angka > spek["max"]:
                    raise ValidasiError(
                        f"{spek['nama']} harus berada di antara {spek['min']} dan {spek['max']} {spek['satuan']}."
                    )
            else:
                if nilai not in [label for label, _ in spek["pilihan"]]:
                    raise ValidasiError(f"{spek['nama']} belum dipilih dengan benar.")

    def _ke_alternatif(self, baris: dict) -> Alternatif:
        return Alternatif(id=baris["id"], nik=baris["nik"], nama=baris["nama"], data=baris["data"])

    def daftar_alternatif(self, cari: str = "") -> list:
        hasil = [self._ke_alternatif(b) for b in self.db.ambil_alternatif()]
        kata = (cari or "").strip().lower()
        if kata:
            hasil = [a for a in hasil if kata in a.nama.lower() or kata in a.nik]
        return hasil

    def jumlah_alternatif(self) -> int:
        return len(self.db.ambil_alternatif())

    def simpan_alternatif(self, alternatif: Alternatif, baru: bool = True) -> int:
        self.validasi_alternatif(
            alternatif.nik, alternatif.nama, alternatif.data,
            abaikan_id=None if baru else alternatif.id,
        )
        if baru:
            id_baru = self.db.tambah_alternatif(alternatif.nik, alternatif.nama, alternatif.data)
            alternatif.id = id_baru
            return id_baru
        self.db.ubah_alternatif(alternatif.id, alternatif.nik, alternatif.nama, alternatif.data)
        return alternatif.id

    def hapus_alternatif(self, id_alt: int):
        self.db.hapus_alternatif(id_alt)

    def hapus_semua_alternatif(self):
        self.db.hapus_semua_alternatif()

    def isi_data_dummy(self) -> int:
        """Menambahkan seluruh data dummy yang belum terdaftar. Mengembalikan jumlah."""
        ditambahkan = 0
        for item in DATA_DUMMY:
            nik = item["nik"]
            if self.db.nik_sudah_ada(nik):
                continue
            data = {spek["key"]: item[spek["key"]] for spek in SPESIFIKASI_KRITERIA}
            self.db.tambah_alternatif(nik, item["nama"], data)
            ditambahkan += 1
        return ditambahkan

    # ============================================================== hasil SPK
    def hitung_ranking(self):
        kriteria = self.daftar_kriteria()
        alternatif = self.daftar_alternatif()
        hasil = self.metode.hitung(kriteria, alternatif, kuota=self.kuota())
        status = self.status_konsistensi()
        if status is not None:
            hasil.lambda_max = status["lambda_max"]
            hasil.ci = status["ci"]
            hasil.cr = status["cr"]
            hasil.konsisten = status["konsisten"]
        else:
            hasil.lambda_max = None
            hasil.cr = 0.0
            hasil.konsisten = True
        return hasil

    # ============================================================ pengaturan
    def kuota(self) -> int:
        try:
            nilai = int(self.db.ambil_pengaturan("kuota", KUOTA_DEFAULT))
        except (TypeError, ValueError):
            nilai = KUOTA_DEFAULT
        return max(1, nilai)

    def atur_kuota(self, jumlah: int):
        try:
            jumlah = int(jumlah)
        except (TypeError, ValueError):
            raise ValidasiError("Kuota harus berupa angka bulat.")
        if jumlah < 1:
            raise ValidasiError("Kuota minimal 1 orang.")
        if jumlah > 500:
            raise ValidasiError("Kuota maksimal 500 orang.")
        self.db.simpan_pengaturan("kuota", str(jumlah))

    def instansi(self) -> str:
        return self.db.ambil_pengaturan("instansi", INSTANSI_DEFAULT)

    def kepala(self) -> str:
        return self.db.ambil_pengaturan("kepala", KEPALA_DEFAULT)

    def simpan_identitas(self, instansi: str, kepala: str):
        instansi = (instansi or "").strip()
        kepala = (kepala or "").strip()
        if not instansi:
            raise ValidasiError("Nama instansi/desa tidak boleh kosong.")
        self.db.simpan_pengaturan("instansi", instansi)
        self.db.simpan_pengaturan("kepala", kepala)

    def reset_aplikasi(self):
        """Mengembalikan aplikasi ke kondisi awal (data warga & AHP dihapus)."""
        self.db.hapus_semua_alternatif()
        daftar = self.daftar_kriteria()
        for spek, k in zip(SPESIFIKASI_KRITERIA, daftar):
            k.nama = spek["nama"]
            k.tipe = spek["tipe"]
            k.deskripsi = spek["deskripsi"]
            k.bobot = 1.0 / len(daftar)
            self.db.simpan_kriteria(k)
        self.db.hapus_pengaturan("matriks_ahp")
        self.db.simpan_pengaturan("sumber_bobot", "manual")

    def waktu_sekarang(self) -> str:
        bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
                 "Agustus", "September", "Oktober", "November", "Desember"]
        now = datetime.now()
        return f"{now.day} {bulan[now.month - 1]} {now.year}"

    def tutup(self):
        self.db.tutup()
