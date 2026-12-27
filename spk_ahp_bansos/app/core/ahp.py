"""Mesin perhitungan Analytical Hierarchy Process (AHP).

Mewarisi BaseSPK (Inheritance) dan mengimplementasikan seluruh kontrak
abstract-nya sehingga dapat dipanggil secara polimorfik oleh layanan aplikasi.
"""

import math

from app.config import CONTOH_PREFERENSI
from app.core.spk_base import BarisRanking, BaseSPK, HasilSPK

# Indeks Random (RI) tabel Saaty untuk n = 1..15
INDEKS_RANDOM = {
    1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32,
    8: 1.41, 9: 1.45, 10: 1.49, 11: 1.51, 12: 1.48, 13: 1.56,
    14: 1.57, 15: 1.59,
}

BATAS_CR = 0.10


class AHPSPK(BaseSPK):
    """Metode Analytical Hierarchy Process (Saaty)."""

    nama_metode = "Analytical Hierarchy Process (AHP)"

    # Skala Saaty yang boleh dipilih pada matriks perbandingan
    SKALA = [
        "1/9", "1/8", "1/7", "1/6", "1/5", "1/4", "1/3", "1/2",
        "1", "2", "3", "4", "5", "6", "7", "8", "9",
    ]

    # ------------------------------------------------------------------ util
    @staticmethod
    def parse_skala(teks) -> float:
        """Mengubah label skala ('1/3', '5', 1/3) menjadi bilangan float."""
        if isinstance(teks, (int, float)):
            return float(teks)
        teks = str(teks).strip()
        if "/" in teks:
            pembilang, penyebut = teks.split("/", 1)
            return float(pembilang) / float(penyebut)
        return float(teks)

    @staticmethod
    def label_skala(nilai: float) -> str:
        """Kebalikan dari parse_skala: mengubah angka menjadi label skala Saaty."""
        if nilai >= 1:
            bulat = int(round(nilai))
            return str(min(9, max(1, bulat)))
        balik = nilai ** -1
        bulat = int(round(balik))
        return f"1/{min(9, max(1, bulat))}"

    @classmethod
    def matriks_dari_baris(cls, baris: list) -> list:
        """Menyusun matriks resiprokal lengkap dari nilai segitiga atas.

        baris berisi daftar nilai untuk pasangan (i, j) dengan i < j sesuai
        urutan pembacaan baris demi baris.
        """
        # Jumlah pasangan m = n(n-1)/2, sehingga n = (1 + akar(1 + 8m)) / 2
        m = len(baris)
        n = int(round((1 + math.sqrt(1 + 8 * m)) / 2))
        matriks = [[1.0] * n for _ in range(n)]
        indeks = 0
        for i in range(n):
            for j in range(i + 1, n):
                nilai = cls.parse_skala(baris[indeks])
                matriks[i][j] = nilai
                matriks[j][i] = 1.0 / nilai
                indeks += 1
        return matriks

    @classmethod
    def buat_matriks_contoh(cls, n: int | None = None) -> list:
        """Matriks contoh yang konsisten dari vektor preferensi (skala Saaty)."""
        preferensi = CONTOH_PREFERENSI
        if n is not None:
            preferensi = preferensi[:n]
        n = len(preferensi)
        matriks = [[1.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                rasio = preferensi[i] / preferensi[j]
                if rasio >= 1:
                    nilai = float(min(9, max(1, int(round(rasio)))))
                else:
                    nilai = 1.0 / min(9, max(1, int(round(1 / rasio))))
                matriks[i][j] = nilai
                matriks[j][i] = 1.0 / nilai
        return matriks

    # --------------------------------------------------------- konsistensi
    def uji_konsistensi(self, matriks: list) -> dict:
        """Menghitung bobot prioritas (eigenvector), lambda maks, CI, dan CR.

        Bobot dihitung dengan rata-rata geometrik tiap baris (pendekatan
        eigenvector utama), lalu dinormalisasi hingga berjumlah 1.
        """
        n = len(matriks)
        if n == 0:
            return {"bobot": [], "lambda_max": None, "ci": 0.0, "cr": 0.0,
                    "ri": 0.0, "konsisten": True, "n": 0}

        # pastikan matriks resiprokal dan diagonal bernilai 1
        for i in range(n):
            for j in range(n):
                if i == j:
                    matriks[i][j] = 1.0
                else:
                    matriks[j][i] = 1.0 / matriks[i][j]

        geo = []
        for i in range(n):
            kali = 1.0
            for j in range(n):
                kali *= matriks[i][j]
            geo.append(kali ** (1.0 / n))
        total = sum(geo)
        bobot = [g / total for g in geo]

        if n <= 2:
            return {"bobot": bobot, "lambda_max": float(n), "ci": 0.0, "cr": 0.0,
                    "ri": 0.0, "konsisten": True, "n": n}

        jumlah = 0.0
        for i in range(n):
            baris_kali = sum(matriks[i][j] * bobot[j] for j in range(n))
            jumlah += baris_kali / bobot[i]
        lambda_max = jumlah / n
        ci = (lambda_max - n) / (n - 1)
        ri = INDEKS_RANDOM.get(n, 1.59)
        cr = ci / ri if ri else 0.0
        cr = max(0.0, cr)

        return {
            "bobot": bobot,
            "lambda_max": lambda_max,
            "ci": ci,
            "cr": cr,
            "ri": ri,
            "konsisten": cr <= BATAS_CR,
            "n": n,
        }

    # ----------------------------------------------------------- perhitungan
    def hitung(self, kriteria: list, alternatif: list, kuota: int = 0) -> HasilSPK:
        """Menghitung skor akhir dan perangkingan seluruh alternatif.

        skor akhir = jumlah (bobot kriteria x skor alternatif pada kriteria)
        Persentase = kontribusi skor terhadap total skor seluruh alternatif.
        """
        if not kriteria:
            return HasilSPK(self.nama_metode, {}, [], jumlah_layak=0)

        total_bobot = sum(k.bobot for k in kriteria)
        bobot = {k.key: (k.bobot / total_bobot if total_bobot else 1 / len(kriteria))
                 for k in kriteria}

        sementara = []
        for alt in alternatif:
            skor_k = {}
            for k in kriteria:
                try:
                    skor_k[k.key] = k.skor_dari(alt.ambil(k.key))
                except (ValueError, TypeError):
                    skor_k[k.key] = 1
            total = sum(bobot[k.key] * skor_k[k.key] for k in kriteria)
            sementara.append((alt, total, skor_k))

        sementara.sort(key=lambda item: (-item[1], item[0].nama.lower()))
        jumlah_semua = sum(item[1] for item in sementara) or 1.0

        ranking = []
        peringkat_sebelumnya = 0
        skor_sebelumnya = None
        for posisi, (alt, total, skor_k) in enumerate(sementara):
            if skor_sebelumnya is not None and abs(total - skor_sebelumnya) < 1e-9:
                peringkat = peringkat_sebelumnya
            else:
                peringkat = posisi + 1
            peringkat_sebelumnya = peringkat
            skor_sebelumnya = total
            ranking.append(BarisRanking(
                peringkat=peringkat,
                alternatif=alt,
                skor=total,
                persentase=total / jumlah_semua * 100.0,
                skor_kriteria=skor_k,
                layak=posisi < kuota,
            ))

        return HasilSPK(
            nama_metode=self.nama_metode,
            bobot=bobot,
            ranking=ranking,
            jumlah_layak=min(kuota, len(ranking)),
        )
