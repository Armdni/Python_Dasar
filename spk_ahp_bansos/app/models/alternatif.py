"""Model Alternatif (calon penerima manfaat bantuan sosial)."""


class Alternatif:
    """Merepresentasikan seorang calon penerima beserta data mentah kriterianya."""

    def __init__(self, id: int | None = None, nik: str = "", nama: str = "", data: dict | None = None):
        self._id = id
        self._nik = nik
        self._nama = nama
        self._data = dict(data or {})

    @property
    def id(self) -> int | None:
        return self._id

    @id.setter
    def id(self, nilai: int | None):
        self._id = nilai

    @property
    def nik(self) -> str:
        return self._nik

    @nik.setter
    def nik(self, nilai: str):
        self._nik = str(nilai).strip()

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, nilai: str):
        self._nama = str(nilai).strip()

    @property
    def data(self) -> dict:
        """Salinan data mentah agar tidak bisa diubah dari luar secara liar."""
        return dict(self._data)

    def ambil(self, key: str):
        return self._data.get(key)

    def atur(self, key: str, nilai):
        self._data[key] = nilai

    def skor_kriteria(self, kriteria) -> int:
        """Skor 1-5 alternatif ini pada satu kriteria."""
        return kriteria.skor_dari(self._data.get(kriteria.key))

    def ringkasan(self, kriteria_daftar: list) -> dict:
        """Ringkasan nilai mentah untuk ditampilkan di dialog detail."""
        hasil = {}
        for k in kriteria_daftar:
            nilai = self._data.get(k.key)
            hasil[k.key] = {
                "mentah": k.format_nilai(nilai),
                "skor": k.skor_dari(nilai) if nilai is not None else "-",
            }
        return hasil

    def __repr__(self) -> str:
        return f"Alternatif(id={self._id!r}, nik={self._nik!r}, nama={self._nama!r})"
