"""Lapisan persistensi SQLite untuk SEKAR."""
import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from models import Warga, User


DUMMY_WARGA = [
    ("1271000000000001","Siti Aminah",67,"Tidak bekerja","Cerai mati",450000,2,"Tidak layak",3,"SD","Tidak ada","Tidak"),
    ("1271000000000002","Budi Santoso",42,"Buruh harian","Kawin",900000,3,"Kurang layak",4,"SMP","Rendah","Tidak"),
    ("1271000000000003","Nurhayati",58,"Pedagang kecil","Cerai hidup",1200000,4,"Semi permanen",2,"SD","Rendah","Ya"),
    ("1271000000000004","Andi Saputra",35,"Karyawan","Kawin",2500000,6,"Layak",2,"SMA/SMK","Sedang","Tidak"),
    ("1271000000000005","Mariam",72,"Tidak bekerja","Cerai mati",300000,1,"Tidak layak",1,"Tidak sekolah","Tidak ada","Ya"),
    ("1271000000000006","Dedi Kurniawan",29,"Pekerja informal","Belum kawin",850000,3,"Kurang layak",3,"SMP","Rendah","Tidak"),
    ("1271000000000007","Rina Marlina",46,"Petani","Kawin",1100000,4,"Semi permanen",5,"SD","Rendah","Tidak"),
    ("1271000000000008","Agus Salim",51,"Nelayan","Kawin",950000,2,"Kurang layak",4,"SMP","Tidak ada","Tidak"),
    ("1271000000000009","Dewi Lestari",33,"Wiraswasta","Kawin",1800000,5,"Layak",1,"SMA/SMK","Sedang","Tidak"),
    ("1271000000000010","Rahmat Hidayat",61,"Tidak bekerja","Cerai hidup",500000,2,"Tidak layak",2,"SD","Tidak ada","Ya"),
    ("1271000000000011","Lina",39,"Buruh harian","Kawin",700000,3,"Kurang layak",4,"SMP","Rendah","Tidak"),
    ("1271000000000012","Tono",48,"Petani","Kawin",1300000,5,"Semi permanen",3,"SMA/SMK","Sedang","Tidak"),
]


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "sekar.db")


class DatabaseHandler:
    def __init__(self, db_path=DEFAULT_DB_PATH):
        # Path absolut: database selalu berada di folder aplikasi,
        # apa pun folder kerja (working directory) saat program dijalankan.
        self.db_path = db_path
        self.initialize_database()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def session(self):
        """Transaksi aman: commit jika sukses, rollback jika gagal, koneksi selalu ditutup.

        Catatan: `with sqlite3.connect(...)` saja hanya melakukan commit/rollback
        dan TIDAK menutup koneksi, sehingga file .db dapat tetap terkunci di Windows.
        """
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def _hash_password(password, salt=None):
        salt = salt or secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 180_000)
        return salt.hex(), digest.hex()

    def initialize_database(self):
        with self.session() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'Petugas',
                    salt TEXT NOT NULL,
                    password_hash TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS warga (
                    nik TEXT PRIMARY KEY,
                    nama TEXT NOT NULL,
                    umur INTEGER NOT NULL,
                    pekerjaan TEXT NOT NULL,
                    status_perkawinan TEXT NOT NULL,
                    pendapatan REAL NOT NULL,
                    desil INTEGER NOT NULL,
                    kondisi_rumah TEXT NOT NULL,
                    jumlah_tanggungan INTEGER NOT NULL,
                    pendidikan TEXT NOT NULL,
                    aset TEXT NOT NULL,
                    disabilitas TEXT NOT NULL,
                    skor_akhir REAL NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'Belum dihitung'
                );
                CREATE TABLE IF NOT EXISTS ahp_matrix (
                    row_index INTEGER NOT NULL,
                    col_index INTEGER NOT NULL,
                    value REAL NOT NULL,
                    PRIMARY KEY (row_index, col_index)
                );
            """)
            admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
            if not admin:
                salt, hashed = self._hash_password("admin123")
                conn.execute(
                    "INSERT INTO users(username,full_name,role,salt,password_hash) VALUES(?,?,?,?,?)",
                    ("admin", "Administrator SEKAR", "Administrator", salt, hashed)
                )
            count = conn.execute("SELECT COUNT(*) AS total FROM warga").fetchone()["total"]
            if count == 0:
                conn.executemany("""
                    INSERT INTO warga(nik,nama,umur,pekerjaan,status_perkawinan,pendapatan,
                    desil,kondisi_rumah,jumlah_tanggungan,pendidikan,aset,disabilitas)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
                """, DUMMY_WARGA)

    def authenticate(self, username, password):
        with self.session() as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone()
        if not row:
            return None
        salt = bytes.fromhex(row["salt"])
        _, hashed = self._hash_password(password, salt)
        if secrets.compare_digest(hashed, row["password_hash"]):
            return User(row["id"], row["username"], row["full_name"], row["role"])
        return None

    def get_all_warga(self, keyword=""):
        with self.session() as conn:
            if keyword.strip():
                pattern = f"%{keyword.strip()}%"
                rows = conn.execute(
                    "SELECT * FROM warga WHERE nik LIKE ? OR nama LIKE ? ORDER BY nama",
                    (pattern, pattern)
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM warga ORDER BY nama").fetchall()
        return [Warga.from_dict(dict(row)) for row in rows]

    def get_warga_by_nik(self, nik):
        with self.session() as conn:
            row = conn.execute("SELECT * FROM warga WHERE nik=?", (str(nik),)).fetchone()
        return Warga.from_dict(dict(row)) if row else None

    def save_warga(self, warga):
        data = warga.to_dict()
        with self.session() as conn:
            conn.execute("""
                INSERT INTO warga(nik,nama,umur,pekerjaan,status_perkawinan,pendapatan,
                desil,kondisi_rumah,jumlah_tanggungan,pendidikan,aset,disabilitas,skor_akhir,status)
                VALUES(:nik,:nama,:umur,:pekerjaan,:status_perkawinan,:pendapatan,
                :desil,:kondisi_rumah,:jumlah_tanggungan,:pendidikan,:aset,:disabilitas,:skor_akhir,:status)
                ON CONFLICT(nik) DO UPDATE SET
                nama=excluded.nama, umur=excluded.umur, pekerjaan=excluded.pekerjaan,
                status_perkawinan=excluded.status_perkawinan, pendapatan=excluded.pendapatan,
                desil=excluded.desil, kondisi_rumah=excluded.kondisi_rumah,
                jumlah_tanggungan=excluded.jumlah_tanggungan, pendidikan=excluded.pendidikan,
                aset=excluded.aset, disabilitas=excluded.disabilitas,
                skor_akhir=excluded.skor_akhir, status=excluded.status
            """, data)

    def nik_exists(self, nik):
        with self.session() as conn:
            row = conn.execute("SELECT 1 FROM warga WHERE nik=?", (str(nik),)).fetchone()
        return row is not None

    def update_ranking_results(self, warga_list):
        """Menyimpan skor dan status seleksi seluruh warga dalam satu transaksi."""
        with self.session() as conn:
            conn.executemany(
                "UPDATE warga SET skor_akhir=?, status=? WHERE nik=?",
                [(w.skor_akhir, w.status, w.nik) for w in warga_list]
            )

    def delete_warga(self, nik):
        with self.session() as conn:
            conn.execute("DELETE FROM warga WHERE nik=?", (str(nik),))

    def save_matrix(self, matrix):
        with self.session() as conn:
            conn.execute("DELETE FROM ahp_matrix")
            conn.executemany(
                "INSERT INTO ahp_matrix(row_index,col_index,value) VALUES(?,?,?)",
                [(i, j, float(matrix[i][j])) for i in range(len(matrix)) for j in range(len(matrix))]
            )

    def load_matrix(self, size=10):
        matrix = [[1.0 for _ in range(size)] for _ in range(size)]
        with self.session() as conn:
            rows = conn.execute("SELECT row_index,col_index,value FROM ahp_matrix").fetchall()
        if len(rows) == size * size:
            for row in rows:
                matrix[row["row_index"]][row["col_index"]] = row["value"]
        return matrix
