"""Perhitungan AHP dan pemeringkatan SEKAR."""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

CRITERIA = [
    "Umur", "Pekerjaan", "Status Perkawinan", "Pendapatan", "Desil",
    "Kondisi Rumah", "Jumlah Tanggungan", "Pendidikan", "Aset", "Disabilitas"
]
N = len(CRITERIA)
SAATY_MIN = 1.0 / 9.0
SAATY_MAX = 9.0
_EPS = 1e-6  # toleransi pembulatan saat nilai ditampilkan/diketik ulang (mis. 0.111111)
RI_TABLE = {1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
            6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


class AHPError(ValueError):
    """Kesalahan validasi pada matriks AHP."""


class MetodeAHP:
    def __init__(self, matrix=None):
        self.matrix = matrix if matrix is not None else self.identity_matrix()
        self.weights: List[float] = []
        self.lambda_max = 0.0
        self.ci = 0.0
        self.cr = 0.0

    @staticmethod
    def identity_matrix():
        """Matriks awal: semua kriteria sama penting (seluruh elemen bernilai 1)."""
        return [[1.0 for _ in range(N)] for _ in range(N)]

    @staticmethod
    def in_saaty_scale(value):
        return SAATY_MIN - _EPS <= value <= SAATY_MAX + _EPS

    @staticmethod
    def parse_saaty(text):
        """Mengubah teks seperti '3', '0,5' atau '1/7' menjadi float pada skala Saaty."""
        raw = str(text).strip().replace(",", ".")
        if not raw:
            raise AHPError("Nilai perbandingan tidak boleh kosong.")
        try:
            if "/" in raw:
                numerator, denominator = raw.split("/", 1)
                value = float(numerator) / float(denominator)
            else:
                value = float(raw)
        except (ValueError, ZeroDivisionError):
            raise AHPError(f"Nilai '{text}' tidak valid. Gunakan angka atau pecahan, contoh: 3 atau 1/3.")
        if not MetodeAHP.in_saaty_scale(value):
            raise AHPError(f"Nilai '{text}' di luar skala Saaty (1/9 sampai 9).")
        return min(SAATY_MAX, max(SAATY_MIN, value))

    @staticmethod
    def format_saaty(value):
        """Menampilkan nilai < 1 sebagai pecahan 1/n bila memungkinkan (lebih mudah dibaca)."""
        value = float(value)
        if value < 1.0:
            inverse = 1.0 / value
            if abs(inverse - round(inverse)) < 1e-4:
                return f"1/{int(round(inverse))}"
        if abs(value - round(value)) < 1e-9:
            return str(int(round(value)))
        return f"{value:.6g}"

    @staticmethod
    def matrix_from_upper_values(values):
        """Membentuk matriks resiprokal dari pasangan (i, j): nilai."""
        matrix = [[1.0 for _ in range(N)] for _ in range(N)]
        for (i, j), value in values.items():
            value = float(value)
            if not MetodeAHP.in_saaty_scale(value):
                raise AHPError("Nilai perbandingan harus berada pada rentang 1/9 sampai 9.")
            matrix[i][j] = value
            matrix[j][i] = 1.0 / value
        return matrix

    def validate(self):
        if len(self.matrix) != N or any(len(row) != N for row in self.matrix):
            raise AHPError("Matriks harus berukuran 10 x 10.")
        for i in range(N):
            if not math.isclose(float(self.matrix[i][i]), 1.0, rel_tol=1e-7):
                raise AHPError("Elemen diagonal matriks harus bernilai 1.")
            for j in range(N):
                value = float(self.matrix[i][j])
                if value <= 0:
                    raise AHPError("Semua elemen matriks harus lebih besar dari 0.")
                if not math.isclose(value * float(self.matrix[j][i]), 1.0, rel_tol=1e-5, abs_tol=1e-5):
                    raise AHPError("Matriks tidak resiprokal. Periksa nilai perbandingan.")
        return True

    def calculate(self):
        self.validate()
        column_sums = [sum(float(self.matrix[i][j]) for i in range(N)) for j in range(N)]
        normalized = [[float(self.matrix[i][j]) / column_sums[j] for j in range(N)] for i in range(N)]
        self.weights = [sum(row) / N for row in normalized]

        weighted_sum = [
            sum(float(self.matrix[i][j]) * self.weights[j] for j in range(N))
            for i in range(N)
        ]
        lambda_values = [weighted_sum[i] / self.weights[i] for i in range(N)]
        self.lambda_max = sum(lambda_values) / N
        self.ci = (self.lambda_max - N) / (N - 1)
        ri = RI_TABLE[N]
        self.cr = self.ci / ri if ri else 0.0
        return {
            "weights": dict(zip(CRITERIA, self.weights)),
            "lambda_max": self.lambda_max,
            "ci": self.ci,
            "cr": self.cr,
            "consistent": self.cr < 0.1,
            "normalized_matrix": normalized
        }

    @staticmethod
    def _criterion_scores(warga):
        """Mengubah data mentah menjadi skor preferensi 0..1; skor lebih tinggi lebih diprioritaskan."""
        job = {
            "Tidak bekerja": 1.00, "Buruh harian": 0.95, "Petani": 0.85,
            "Nelayan": 0.85, "Pedagang kecil": 0.75, "Pekerja informal": 0.80,
            "Karyawan": 0.45, "Wiraswasta": 0.50, "PNS": 0.15
        }
        marital = {"Cerai mati": 1.00, "Cerai hidup": 0.95, "Belum kawin": 0.65,
                   "Kawin": 0.80}
        house = {"Tidak layak": 1.00, "Kurang layak": 0.80,
                 "Semi permanen": 0.65, "Layak": 0.30, "Permanen": 0.15}
        education = {"Tidak sekolah": 1.00, "SD": 0.90, "SMP": 0.75,
                     "SMA/SMK": 0.55, "Diploma": 0.30, "Sarjana": 0.15}
        assets = {"Tidak ada": 1.00, "Rendah": 0.85, "Sedang": 0.50, "Tinggi": 0.15}
        disability = {"Ya": 1.00, "Tidak": 0.20}

        # Usia diprioritaskan pada kelompok rentan lansia dan usia produktif yang sangat muda.
        age = max(0.20, min(1.00, 0.35 + abs(int(warga.umur) - 45) / 70))
        income = max(0.0, min(1.0, 1.0 - float(warga.pendapatan) / 10_000_000))
        dependents = min(1.0, int(warga.jumlah_tanggungan) / 6.0)
        decile = max(0.0, min(1.0, (11 - int(warga.desil)) / 10.0))
        return [
            age,
            job.get(warga.pekerjaan, 0.60),
            marital.get(warga.status_perkawinan, 0.70),
            income,
            decile,
            house.get(warga.kondisi_rumah, 0.50),
            dependents,
            education.get(warga.pendidikan, 0.50),
            assets.get(warga.aset, 0.50),
            disability.get(warga.disabilitas, 0.20)
        ]

    def rank(self, warga_list, quota=10):
        if not self.weights:
            self.calculate()
        results = []
        for warga in warga_list:
            scores = self._criterion_scores(warga)
            total = sum(weight * score for weight, score in zip(self.weights, scores))
            results.append((warga, total, scores))
        results.sort(key=lambda item: (-item[1], item[0].nama.casefold()))
        selected_niks = {item[0].nik for item in results[:max(0, int(quota))]}
        for warga, score, _ in results:
            warga.skor_akhir = score
            warga.status = "Masuk Kuota" if warga.nik in selected_niks else "Di Luar Kuota"
        return results
