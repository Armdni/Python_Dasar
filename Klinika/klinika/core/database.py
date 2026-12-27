"""Lapisan database: Singleton SQLite, skema tabel, dan data demo Klinika."""
import random
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

from ..config import DB_PATH, DEFAULT_SETTINGS, ICD_LIST, POLI_FEES, POLI_PREFIX
from .security import hash_password

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rm_number TEXT NOT NULL UNIQUE,
    nik TEXT NOT NULL DEFAULT '',
    full_name TEXT NOT NULL,
    gender TEXT NOT NULL DEFAULT 'Laki-laki',
    birth_date TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',
    address TEXT NOT NULL DEFAULT '',
    blood_type TEXT NOT NULL DEFAULT '-',
    allergy TEXT NOT NULL DEFAULT '-',
    insurance TEXT NOT NULL DEFAULT 'Umum',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS visits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    visit_date TEXT NOT NULL,
    visit_time TEXT NOT NULL,
    queue_number TEXT NOT NULL,
    poli TEXT NOT NULL,
    doctor_id INTEGER REFERENCES users(id),
    complaint TEXT NOT NULL DEFAULT '',
    objective TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Menunggu',
    blood_pressure TEXT NOT NULL DEFAULT '',
    temperature TEXT NOT NULL DEFAULT '',
    pulse TEXT NOT NULL DEFAULT '',
    weight TEXT NOT NULL DEFAULT '',
    height TEXT NOT NULL DEFAULT '',
    diagnosis_code TEXT NOT NULL DEFAULT '',
    diagnosis_name TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Analgesik',
    unit TEXT NOT NULL DEFAULT 'Tablet',
    price INTEGER NOT NULL DEFAULT 0,
    stock INTEGER NOT NULL DEFAULT 0,
    min_stock INTEGER NOT NULL DEFAULT 10,
    expiry_date TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prescriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id INTEGER NOT NULL REFERENCES visits(id) ON DELETE CASCADE,
    medicine_id INTEGER NOT NULL REFERENCES medicines(id),
    medicine_name TEXT NOT NULL,
    qty INTEGER NOT NULL,
    dosage TEXT NOT NULL DEFAULT '',
    price INTEGER NOT NULL,
    subtotal INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id INTEGER NOT NULL REFERENCES visits(id) ON DELETE CASCADE,
    invoice_no TEXT NOT NULL UNIQUE,
    method TEXT NOT NULL,
    consultation_fee INTEGER NOT NULL DEFAULT 0,
    medicine_total INTEGER NOT NULL DEFAULT 0,
    discount INTEGER NOT NULL DEFAULT 0,
    total INTEGER NOT NULL DEFAULT 0,
    cash_received INTEGER NOT NULL DEFAULT 0,
    change_amount INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'Lunas',
    paid_at TEXT NOT NULL,
    cashier_id INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


class Database:
    """Pembungkus koneksi SQLite tunggal (Singleton) untuk seluruh aplikasi."""

    _instance: "Database | None" = None

    @classmethod
    def instance(cls) -> "Database":
        if cls._instance is None:
            cls._instance = Database()
        return cls._instance

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else DB_PATH
        self.conn: sqlite3.Connection | None = None
        self._in_tx = False
        self.connect()
        self.create_schema()
        self.seed_if_empty()

    # ------------------------------------------------------------------ koneksi
    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def close(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except sqlite3.Error:
                pass
            self.conn = None

    # ------------------------------------------------------------------ query helper
    def query(self, sql: str, params=()):
        return self.conn.execute(sql, params).fetchall()

    def query_one(self, sql: str, params=()):
        return self.conn.execute(sql, params).fetchone()

    def execute(self, sql: str, params=()):
        cur = self.conn.execute(sql, params)
        if not self._in_tx:
            self.conn.commit()
        return cur.lastrowid

    @contextmanager
    def transaction(self):
        """Konteks transaksi atomik: commit bila sukses, rollback bila gagal."""
        if self._in_tx:
            yield self.conn
            return
        self._in_tx = True
        try:
            yield self.conn
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        finally:
            self._in_tx = False

    # ------------------------------------------------------------------ skema & seed
    def create_schema(self):
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def seed_if_empty(self):
        if self.query_one("SELECT COUNT(*) AS n FROM users")["n"] == 0:
            self._seed()

    # ------------------------------------------------------------------ backup / restore
    def backup(self, target: str | Path):
        self.conn.commit()
        target = Path(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.path, target)

    def restore(self, source: str | Path):
        src = Path(source)
        if not src.exists():
            raise ValueError("File backup tidak ditemukan.")
        probe = None
        try:
            probe = sqlite3.connect(str(src))
            probe.execute("SELECT COUNT(*) FROM users").fetchone()
        except sqlite3.Error as exc:
            raise ValueError("File tidak valid atau bukan database Klinika.") from exc
        finally:
            if probe is not None:
                probe.close()
        self.close()
        shutil.copy2(src, self.path)
        self.connect()

    def reset_demo(self):
        self.close()
        try:
            if self.path.exists():
                self.path.unlink()
        except OSError as exc:
            self.connect()
            raise RuntimeError(f"Database tidak dapat dihapus: {exc}") from exc
        self.connect()
        self.create_schema()
        self._seed()

    # ------------------------------------------------------------------ data demo
    def _seed(self):
        rnd = random.Random(42)
        now = datetime.now()
        today = now.date()
        ts = now.strftime("%Y-%m-%d %H:%M:%S")
        conn = self.conn

        # 1) Pengguna demo (password di-hash dengan PBKDF2 + salt acak)
        user_rows = [
            ("admin", "admin123", "Rina Kartika", "admin"),
            ("dokter", "dokter123", "dr. Ayu Lestari", "dokter"),
            ("dokter2", "dokter123", "dr. Bima Prakoso", "dokter"),
            ("perawat", "perawat123", "Ns. Sari Wulandari", "perawat"),
            ("apoteker", "apoteker123", "Apt. Dwi Handayani", "apoteker"),
            ("kasir", "kasir123", "Maya Putri", "kasir"),
        ]
        for username, password, full_name, role in user_rows:
            digest, salt = hash_password(password)
            conn.execute(
                "INSERT INTO users(username, password_hash, salt, full_name, role, is_active, created_at) "
                "VALUES(?,?,?,?,?,1,?)",
                (username, digest, salt, full_name, role, ts),
            )
        doc_ayu = conn.execute("SELECT id FROM users WHERE username = 'dokter'").fetchone()["id"]
        doc_bima = conn.execute("SELECT id FROM users WHERE username = 'dokter2'").fetchone()["id"]
        kasir_id = conn.execute("SELECT id FROM users WHERE username = 'kasir'").fetchone()["id"]

        # 2) Master obat (exp_offset = selisih hari dari hari ini)
        med_rows = [
            ("OB-001", "Paracetamol 500 mg", "Analgesik", "Tablet", 500, 140, 20, 540),
            ("OB-002", "Amoxicillin 500 mg", "Antibiotik", "Kapsul", 1500, 8, 15, 45),
            ("OB-003", "Ibuprofen 400 mg", "Analgesik", "Tablet", 800, 60, 15, 400),
            ("OB-004", "Cetirizine 10 mg", "Antihistamin", "Tablet", 700, 75, 15, 365),
            ("OB-005", "Omeprazole 20 mg", "Saluran Cerna", "Kapsul", 1200, 95, 12, 300),
            ("OB-006", "Antasida Doen", "Saluran Cerna", "Tablet", 400, 165, 20, 420),
            ("OB-007", "Oralit", "Elektrolit", "Sachet", 1500, 5, 10, -20),
            ("OB-008", "Ambroxol Sirup 60 ml", "Saluran Napas", "Botol", 18000, 14, 6, 25),
            ("OB-009", "Vitamin C 500 mg", "Vitamin", "Tablet", 600, 110, 20, 500),
            ("OB-010", "Metformin 500 mg", "Kardio-Metabolik", "Tablet", 900, 135, 15, 350),
            ("OB-011", "Amlodipine 5 mg", "Kardio-Metabolik", "Tablet", 1000, 58, 15, 330),
            ("OB-012", "Povidone Iodine 60 ml", "Alkes", "Botol", 22000, 62, 5, 600),
        ]
        for code, name, category, unit, price, stock, min_stock, exp_offset in med_rows:
            expiry = (today + timedelta(days=exp_offset)).strftime("%Y-%m-%d")
            conn.execute(
                "INSERT INTO medicines(code, name, category, unit, price, stock, min_stock, expiry_date, created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (code, name, category, unit, price, stock, min_stock, expiry, ts),
            )

        def add_rx(visit_id, med_code, qty, dosage):
            med = conn.execute("SELECT id, name, price FROM medicines WHERE code = ?", (med_code,)).fetchone()
            subtotal = med["price"] * qty
            conn.execute(
                "INSERT INTO prescriptions(visit_id, medicine_id, medicine_name, qty, dosage, price, subtotal, created_at) "
                "VALUES(?,?,?,?,?,?,?,?)",
                (visit_id, med["id"], med["name"], qty, dosage, med["price"], subtotal, ts),
            )
            conn.execute("UPDATE medicines SET stock = MAX(stock - ?, 0) WHERE id = ?", (qty, med["id"]))
            return subtotal

        # 3) Pasien
        patient_rows = [
            ("Budi Santoso", "Laki-laki", "1985-04-12", "0812-3456-7801", "Jl. Merdeka No. 10, Bandung", "O", "-", "BPJS Kesehatan", 2),
            ("Siti Aminah", "Perempuan", "1972-09-03", "0813-2211-4455", "Jl. Melati No. 4, Bandung", "A", "Udang", "BPJS Kesehatan", 4),
            ("Andi Wijaya", "Laki-laki", "1990-01-25", "0857-8899-1122", "Jl. Kenanga No. 7, Cimahi", "B", "-", "Umum", 1),
            ("Dewi Lestari", "Perempuan", "2016-06-18", "0821-3344-5566", "Jl. Anggrek No. 2, Bandung", "AB", "Debu", "BPJS Kesehatan", 3),
            ("Rudi Hartono", "Laki-laki", "1965-11-30", "0811-2233-4455", "Jl. Sukajadi No. 21, Bandung", "O", "Penisilin", "Asuransi Swasta", 9),
            ("Rina Marlina", "Perempuan", "1995-08-08", "0812-9988-7766", "Jl. Cendana No. 15, Bandung", "B", "-", "Umum", 6),
            ("Agus Setiawan", "Laki-laki", "1978-03-14", "0856-1234-9876", "Jl. Dahlia No. 9, Bandung", "A", "-", "BPJS Kesehatan", 15),
            ("Maya Sari", "Perempuan", "1988-12-05", "0819-7766-5544", "Jl. Flamboyan No. 3, Bandung", "O", "-", "Umum", 20),
            ("Hendra Gunawan", "Laki-laki", "2001-07-21", "0838-4455-6677", "Jl. Mawar No. 11, Bandung", "B", "Seafood", "Asuransi Swasta", 12),
            ("Lina Permata", "Perempuan", "2019-02-17", "0813-5566-7788", "Jl. Teratai No. 6, Bandung", "A", "-", "BPJS Kesehatan", 26),
        ]
        patient_ids = []
        year = today.year
        for i, (name, gender, birth, phone, address, blood, allergy, insurance, created_days_ago) in enumerate(patient_rows, start=1):
            created = (now - timedelta(days=created_days_ago)).strftime("%Y-%m-%d %H:%M:%S")
            nik = f"327301{1985 + i:04d}{i:08d}"[:16]
            cur = conn.execute(
                "INSERT INTO patients(rm_number, nik, full_name, gender, birth_date, phone, address, blood_type, allergy, insurance, created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (f"RM-{year}-{i:04d}", nik, name, gender, birth, phone, address, blood, allergy, insurance, created),
            )
            patient_ids.append(cur.lastrowid)

        # 4) Riwayat kunjungan & pembayaran 9 hari terakhir
        safe_rx = [
            ("OB-001", "3x1 sesudah makan"), ("OB-003", "3x1 sesudah makan"), ("OB-004", "1x1 malam hari"),
            ("OB-005", "1x1 sebelum makan"), ("OB-006", "3x1 sebelum makan"), ("OB-009", "1x1 pagi hari"),
            ("OB-010", "2x1 sesudah makan"), ("OB-011", "1x1 pagi hari"), ("OB-012", "2x sehari (luar)"),
        ]
        poli_choices = ["Poli Umum", "Poli Umum", "Poli Umum", "Poli Gigi", "Poli KIA", "Poli Anak"]
        inv_counter: dict[str, int] = {}

        def next_invoice(day):
            key = day.strftime("%Y%m%d")
            inv_counter[key] = inv_counter.get(key, 0) + 1
            return f"INV-{key}-{inv_counter[key]:03d}"

        visit_sql = (
            "INSERT INTO visits(patient_id, visit_date, visit_time, queue_number, poli, doctor_id, complaint, objective, status, "
            "blood_pressure, temperature, pulse, weight, height, diagnosis_code, diagnosis_name, notes, created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        )

        def insert_visit(pid, vdate, vtime, queue, poli, doctor, complaint, objective, status, bp, temp, pulse, weight, height, code, dname, notes):
            cur = conn.execute(visit_sql, (
                pid, vdate, vtime, queue, poli, doctor, complaint, objective, status,
                bp, temp, pulse, weight, height, code, dname, notes, ts,
            ))
            return cur.lastrowid

        for offset in range(9, 0, -1):
            day = today - timedelta(days=offset)
            ds = day.strftime("%Y-%m-%d")
            qcount: dict[str, int] = {}
            for _ in range(rnd.randint(2, 4)):
                pid = rnd.choice(patient_ids)
                poli = rnd.choice(poli_choices)
                if poli == "Poli Gigi":
                    doctor = doc_bima
                elif poli in ("Poli KIA", "Poli Anak"):
                    doctor = doc_ayu
                else:
                    doctor = rnd.choice([doc_ayu, doc_bima])
                qcount[poli] = qcount.get(poli, 0) + 1
                queue = f"{POLI_PREFIX[poli]}-{qcount[poli]:03d}"
                vtime = f"{rnd.randint(8, 15):02d}:{rnd.choice(['00', '15', '30', '45'])}"
                code, dname = rnd.choice(ICD_LIST)
                vid = insert_visit(
                    pid, ds, vtime, queue, poli, doctor,
                    "Keluhan disampaikan saat pendaftaran.", "Pemeriksaan fisik dalam batas normal.", "Selesai",
                    f"{rnd.choice([110, 120, 120, 130, 140])}/{rnd.choice([70, 80, 80, 90])}",
                    f"{rnd.choice([36.5, 36.8, 37.2, 38.1])}", str(rnd.randint(70, 95)),
                    str(rnd.randint(45, 85)), str(rnd.randint(150, 175)),
                    code, dname, "Terapi medikamentosa, edukasi pasien, kontrol bila keluhan berlanjut.",
                )
                med_total = 0
                for mcode, dosage in rnd.sample(safe_rx, rnd.randint(1, 2)):
                    med_total += add_rx(vid, mcode, rnd.choice([6, 10, 10, 12]), dosage)
                fee = POLI_FEES[poli]
                subtotal = fee + med_total
                method = rnd.choice(["Tunai", "Tunai", "QRIS", "Kartu Debit", "BPJS / Asuransi"])
                if method == "BPJS / Asuransi":
                    total_paid = cash_rec = change = 0
                elif method == "Tunai":
                    total_paid = subtotal
                    cash_rec = ((subtotal + 49999) // 50000) * 50000
                    change = cash_rec - total_paid
                else:
                    total_paid = subtotal
                    cash_rec = subtotal
                    change = 0
                conn.execute(
                    "INSERT INTO payments(visit_id, invoice_no, method, consultation_fee, medicine_total, discount, total, cash_received, change_amount, status, paid_at, cashier_id) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (vid, next_invoice(day), method, fee, med_total, 0, total_paid, cash_rec, change, "Lunas", f"{ds} {vtime}", kasir_id),
                )

        # 5) Kunjungan hari ini (supaya dashboard, antrean, dan kasir langsung hidup)
        ds = today.strftime("%Y-%m-%d")
        insert_visit(patient_ids[0], ds, "08:15", "U-001", "Poli Umum", doc_ayu,
                     "Demam dan batuk sejak 3 hari yang lalu.", "", "Menunggu", "", "", "", "", "", "", "", "")
        insert_visit(patient_ids[1], ds, "08:40", "U-002", "Poli Umum", doc_ayu,
                     "Kontrol rutin tekanan darah.", "", "Menunggu", "", "", "", "", "", "", "", "")
        v3 = insert_visit(
            patient_ids[2], ds, "09:05", "G-001", "Poli Gigi", doc_bima,
            "Nyeri gigi geraham kanan bawah sejak 2 hari.",
            "Gigi molar kanan bawah tampak berlubang (karies). Gingiva tidak bengkak.", "Farmasi",
            "120/80", "36.8", "82", "70", "172", "K08.8", "Nyeri gigi / gangguan gigi lainnya",
            "Pembersihan kavitas, rencana tambal sementara. Antibiotik 3x1 habiskan.",
        )
        add_rx(v3, "OB-002", 6, "3x1 habiskan")
        add_rx(v3, "OB-001", 10, "3x1 sesudah makan")

        v4 = insert_visit(
            patient_ids[3], ds, "09:30", "A-001", "Poli Anak", doc_ayu,
            "Demam dan pilek sejak kemarin.",
            "Faring hiperemis ringan, tonsil T1-T1, tidak ada sesak.", "Selesai",
            "100/70", "38.2", "104", "24", "128", "J06.9", "Infeksi saluran napas atas akut",
            "Terapi simtomatik, banyak minum air putih, kontrol bila demam menetap > 3 hari.",
        )
        med_total = add_rx(v4, "OB-008", 1, "3x1 sendok teh sesudah makan")
        fee = POLI_FEES["Poli Anak"]
        total = fee + med_total
        conn.execute(
            "INSERT INTO payments(visit_id, invoice_no, method, consultation_fee, medicine_total, discount, total, cash_received, change_amount, status, paid_at, cashier_id) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (v4, next_invoice(today), "QRIS", fee, med_total, 0, total, total, 0, "Lunas", f"{ds} 09:55", kasir_id),
        )

        # 6) Pengaturan default
        for key, value in DEFAULT_SETTINGS.items():
            conn.execute("INSERT OR REPLACE INTO settings(key, value) VALUES(?, ?)", (key, value))
        conn.commit()
