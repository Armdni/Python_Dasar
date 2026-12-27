"""Fitur ekspor laporan ke berkas CSV (kompatibel Excel)."""

import csv
from datetime import datetime

from app.config import APP_NAME, SPESIFIKASI_KRITERIA


def _angka_id(nilai: float, desimal: int = 3) -> str:
    return f"{nilai:.{desimal}f}".replace(".", ",")


def ekspor_ranking_csv(path: str, service, hasil) -> str:
    """Menulis laporan hasil perangkingan penerima bantuan ke CSV."""
    with open(path, "w", newline="", encoding="utf-8-sig") as berkas:
        tulis = csv.writer(berkas, delimiter=";")
        tulis.writerow(["LAPORAN HASIL PERANGKINGAN PENERIMA BANTUAN SOSIAL"])
        tulis.writerow([service.instansi()])
        tulis.writerow([f"Metode: {hasil.nama_metode}"])
        tulis.writerow([f"Tanggal cetak: {datetime.now().strftime('%d-%m-%Y %H:%M')}"])
        tulis.writerow([f"Kuota penerima: {service.kuota()} orang"])
        tulis.writerow([])
        tulis.writerow(["No", "Peringkat", "NIK", "Nama", "Skor Akhir", "Persentase (%)", "Status"])
        for no, baris in enumerate(hasil.ranking, start=1):
            tulis.writerow([
                no,
                baris.peringkat,
                baris.alternatif.nik,
                baris.alternatif.nama,
                _angka_id(baris.skor),
                _angka_id(baris.persentase),
                "Layak" if baris.layak else "Cadangan",
            ])
        tulis.writerow([])
        tulis.writerow(["Bobot Kriteria Hasil AHP"])
        tulis.writerow(["Kriteria", "Tipe", "Bobot (%)"])
        daftar = service.daftar_kriteria()
        for k in daftar:
            tulis.writerow([k.nama, k.tipe, _angka_id(hasil.bobot.get(k.key, 0.0) * 100, 2)])
    return path


def ekspor_alternatif_csv(path: str, service) -> str:
    """Menulis data seluruh calon penerima beserta skor tiap kriteria ke CSV."""
    daftar = service.daftar_kriteria()
    with open(path, "w", newline="", encoding="utf-8-sig") as berkas:
        tulis = csv.writer(berkas, delimiter=";")
        tulis.writerow([f"DATA CALON PENERIMA BANTUAN SOSIAL - {service.instansi()}"])
        tulis.writerow([f"Aplikasi: {APP_NAME} | Dicetak: {datetime.now().strftime('%d-%m-%Y %H:%M')}"])
        tulis.writerow([])
        judul = ["No", "NIK", "Nama"]
        for spek in SPESIFIKASI_KRITERIA:
            judul.append(spek["nama"])
            judul.append(f"Skor {spek['nama']} (1-5)")
        tulis.writerow(judul)
        for no, alt in enumerate(service.daftar_alternatif(), start=1):
            baris = [no, alt.nik, alt.nama]
            for k in daftar:
                baris.append(k.format_nilai(alt.ambil(k.key)))
                baris.append(alt.skor_kriteria(k))
            tulis.writerow(baris)
    return path
