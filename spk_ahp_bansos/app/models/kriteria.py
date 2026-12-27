"""Model Kriteria dengan enkapsulasi (properti + validasi)."""

from app.config import SPEK_BY_KEY

TIPE_VALID = ("Benefit", "Cost")


class Kriteria:
    """Merepresentasikan satu kriteria penilaian SPK beserta aturan skornya."""

    def __init__(self, key: str, nama: str, tipe: str, bobot: float,
                 deskripsi: str = "", urutan: int = 0):
        self._key = key
        self._spesifikasi = SPEK_BY_KEY[key]
        self._urutan = urutan
        self.nama = nama
        self.tipe = tipe
        self.bobot = bobot
        self.deskripsi = deskripsi

    # ---- properti terenkapsulasi -----------------------------------------
    @property
    def key(self) -> str:
        return self._key

    @property
    def urutan(self) -> int:
        return self._urutan

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, nilai: str):
        nilai = (nilai or "").strip()
        if not nilai:
            raise ValueError("Nama kriteria tidak boleh kosong.")
        self._nama = nilai

    @property
    def tipe(self) -> str:
        return self._tipe

    @tipe.setter
    def tipe(self, nilai: str):
        if nilai not in TIPE_VALID:
            raise ValueError("Tipe kriteria harus 'Benefit' atau 'Cost'.")
        self._tipe = nilai

    @property
    def bobot(self) -> float:
        return self._bobot

    @bobot.setter
    def bobot(self, nilai: float):
        nilai = float(nilai)
        if nilai < 0 or nilai > 1:
            raise ValueError("Bobot kriteria harus di antara 0 dan 1.")
        self._bobot = nilai

    @property
    def deskripsi(self) -> str:
        return self._deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai: str):
        self._deskripsi = (nilai or "").strip()

    # ---- spesifikasi dari config -----------------------------------------
    @property
    def spesifikasi(self) -> dict:
        return self._spesifikasi

    @property
    def jenis(self) -> str:
        return self._spesifikasi["jenis"]

    @property
    def singkat(self) -> str:
        return self._spesifikasi["singkat"]

    @property
    def satuan(self) -> str:
        return self._spesifikasi.get("satuan", "")

    @property
    def pilihan(self) -> list:
        return self._spesifikasi.get("pilihan", [])

    @property
    def label_pilihan(self) -> list:
        return [label for label, _ in self.pilihan]

    # ---- logika penilaian ------------------------------------------------
    def skor_dasar(self, nilai) -> int:
        """Mengubah data mentah alternatif menjadi nilai dasar 1-5."""
        if self.jenis == "pilihan":
            peta = {label: dasar for label, dasar in self.pilihan}
            if nilai not in peta:
                raise ValueError(f"Pilihan '{nilai}' tidak dikenal untuk kriteria {self.nama}.")
            return peta[nilai]

        x = float(nilai)
        key = self._key
        if key == "umur":
            batas = [(26, 1), (36, 2), (46, 3), (56, 4)]
            for atas, skor in batas:
                if x < atas:
                    return skor
            return 5
        if key == "pendapatan":
            batas = [(500_000, 1), (1_000_000, 2), (2_000_000, 3), (3_000_000, 4)]
            for atas, skor in batas:
                if x < atas:
                    return skor
            return 5
        if key == "desil":
            return max(1, min(5, int((x + 1) // 2)))
        if key == "tanggungan":
            batas = [(2, 1), (4, 2), (6, 3), (8, 4)]
            for atas, skor in batas:
                if x < atas:
                    return skor
            return 5
        return 1

    def skor_dari(self, nilai) -> int:
        """Skor akhir 1-5 sesuai tipe kriteria (Benefit/Cost)."""
        if nilai is None or nilai == "":
            raise ValueError(f"Data untuk kriteria {self.nama} belum diisi.")
        dasar = self.skor_dasar(nilai)
        return dasar if self._tipe == "Benefit" else 6 - dasar

    # ---- utilitas --------------------------------------------------------
    def format_nilai(self, nilai) -> str:
        """Format tampilan data mentah alternatif."""
        if nilai is None or nilai == "":
            return "-"
        if self._key == "pendapatan":
            return "Rp " + f"{int(nilai):,}".replace(",", ".")
        if self.jenis == "angka":
            return f"{nilai} {self.satuan}".strip()
        return str(nilai)

    def ke_dict(self) -> dict:
        return {
            "key": self._key,
            "nama": self._nama,
            "tipe": self._tipe,
            "bobot": self._bobot,
            "deskripsi": self._deskripsi,
            "urutan": self._urutan,
        }

    def __repr__(self) -> str:
        return f"Kriteria({self._key!r}, tipe={self._tipe}, bobot={self._bobot:.4f})"
