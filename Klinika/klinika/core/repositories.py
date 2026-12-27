"""Lapisan repository: satu-satunya tempat query SQL mentah ke database."""
from datetime import date

from ..config import timestamp
from .models import Medicine, Patient, Payment, Prescription, User, Visit


class BaseRepository:
    """Repository generik dengan operasi CRUD dasar untuk tabel ber-kolom `id`."""

    table = ""

    def __init__(self, db):
        self.db = db

    def _map(self, row):
        raise NotImplementedError

    def get(self, item_id):
        row = self.db.query_one(f"SELECT * FROM {self.table} WHERE id = ?", (item_id,))
        return self._map(row) if row else None

    def all(self, order_by="id"):
        return [self._map(r) for r in self.db.query(f"SELECT * FROM {self.table} ORDER BY {order_by}")]

    def delete(self, item_id):
        self.db.execute(f"DELETE FROM {self.table} WHERE id = ?", (item_id,))

    def count(self):
        return self.db.query_one(f"SELECT COUNT(*) AS n FROM {self.table}")["n"]


class UserRepository(BaseRepository):
    table = "users"

    def _map(self, row):
        return User(
            id=row["id"], username=row["username"], full_name=row["full_name"],
            role=row["role"], is_active=row["is_active"], created_at=row["created_at"],
        )

    def get_credentials(self, username):
        return self.db.query_one("SELECT * FROM users WHERE username = ? COLLATE NOCASE", (username,))

    def list(self, search=""):
        if search:
            like = f"%{search}%"
            rows = self.db.query(
                "SELECT * FROM users WHERE full_name LIKE ? OR username LIKE ? ORDER BY id",
                (like, like),
            )
        else:
            rows = self.db.query("SELECT * FROM users ORDER BY id")
        return [self._map(r) for r in rows]

    def list_doctors(self):
        rows = self.db.query("SELECT * FROM users WHERE role = 'dokter' AND is_active = 1 ORDER BY full_name")
        return [self._map(r) for r in rows]

    def username_exists(self, username, exclude_id=None):
        if exclude_id:
            row = self.db.query_one(
                "SELECT id FROM users WHERE username = ? COLLATE NOCASE AND id != ?",
                (username, exclude_id),
            )
        else:
            row = self.db.query_one("SELECT id FROM users WHERE username = ? COLLATE NOCASE", (username,))
        return row is not None

    def create(self, username, password_hash, salt, full_name, role, is_active=1):
        return self.db.execute(
            "INSERT INTO users(username, password_hash, salt, full_name, role, is_active, created_at) VALUES(?,?,?,?,?,?,?)",
            (username, password_hash, salt, full_name, role, 1 if is_active else 0, timestamp()),
        )

    def update(self, user_id, full_name, username, role, is_active):
        self.db.execute(
            "UPDATE users SET full_name=?, username=?, role=?, is_active=? WHERE id=?",
            (full_name, username, role, 1 if is_active else 0, user_id),
        )

    def set_password(self, user_id, password_hash, salt):
        self.db.execute(
            "UPDATE users SET password_hash=?, salt=? WHERE id=?",
            (password_hash, salt, user_id),
        )

    def set_active(self, user_id, is_active):
        self.db.execute("UPDATE users SET is_active=? WHERE id=?", (1 if is_active else 0, user_id))


class PatientRepository(BaseRepository):
    table = "patients"

    def _map(self, row):
        return Patient(
            id=row["id"], rm_number=row["rm_number"], nik=row["nik"], full_name=row["full_name"],
            gender=row["gender"], birth_date=row["birth_date"], phone=row["phone"], address=row["address"],
            blood_type=row["blood_type"], allergy=row["allergy"], insurance=row["insurance"],
            created_at=row["created_at"],
        )

    def list(self, search=""):
        if search:
            like = f"%{search}%"
            rows = self.db.query(
                "SELECT * FROM patients WHERE full_name LIKE ? OR nik LIKE ? OR rm_number LIKE ? OR phone LIKE ? "
                "ORDER BY id DESC",
                (like, like, like, like),
            )
        else:
            rows = self.db.query("SELECT * FROM patients ORDER BY id DESC")
        return [self._map(r) for r in rows]

    def list_all_by_name(self):
        return [self._map(r) for r in self.db.query("SELECT * FROM patients ORDER BY full_name")]

    def next_rm_number(self, year):
        prefix = f"RM-{year}-"
        row = self.db.query_one(
            "SELECT rm_number FROM patients WHERE rm_number LIKE ? ORDER BY rm_number DESC LIMIT 1",
            (prefix + "%",),
        )
        seq = 1
        if row:
            try:
                seq = int(row["rm_number"].rsplit("-", 1)[1]) + 1
            except (ValueError, IndexError):
                seq = 1
        return f"{prefix}{seq:04d}"

    def create(self, data):
        return self.db.execute(
            "INSERT INTO patients(rm_number, nik, full_name, gender, birth_date, phone, address, blood_type, allergy, insurance, created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (
                data["rm_number"], data["nik"], data["full_name"], data["gender"], data["birth_date"],
                data["phone"], data["address"], data["blood_type"], data["allergy"], data["insurance"], timestamp(),
            ),
        )

    def update(self, patient_id, data):
        self.db.execute(
            "UPDATE patients SET nik=?, full_name=?, gender=?, birth_date=?, phone=?, address=?, blood_type=?, allergy=?, insurance=? WHERE id=?",
            (
                data["nik"], data["full_name"], data["gender"], data["birth_date"], data["phone"],
                data["address"], data["blood_type"], data["allergy"], data["insurance"], patient_id,
            ),
        )


class VisitRepository(BaseRepository):
    table = "visits"

    BASE_SELECT = (
        "SELECT v.*, p.full_name AS patient_name, p.rm_number AS rm_number, p.allergy AS patient_allergy, "
        "p.gender AS patient_gender, p.birth_date AS patient_birth, COALESCE(u.full_name, '-') AS doctor_name "
        "FROM visits v JOIN patients p ON p.id = v.patient_id LEFT JOIN users u ON u.id = v.doctor_id "
    )

    def _map(self, row):
        keys = row.keys()
        return Visit(
            id=row["id"], patient_id=row["patient_id"], visit_date=row["visit_date"], visit_time=row["visit_time"],
            queue_number=row["queue_number"], poli=row["poli"], doctor_id=row["doctor_id"],
            complaint=row["complaint"], objective=row["objective"], status=row["status"],
            blood_pressure=row["blood_pressure"], temperature=row["temperature"], pulse=row["pulse"],
            weight=row["weight"], height=row["height"], diagnosis_code=row["diagnosis_code"],
            diagnosis_name=row["diagnosis_name"], notes=row["notes"], created_at=row["created_at"],
            patient_name=row["patient_name"] if "patient_name" in keys else "",
            rm_number=row["rm_number"] if "rm_number" in keys else "",
            doctor_name=row["doctor_name"] if "doctor_name" in keys else "",
            patient_allergy=row["patient_allergy"] if "patient_allergy" in keys else "-",
            patient_gender=row["patient_gender"] if "patient_gender" in keys else "",
            patient_birth=row["patient_birth"] if "patient_birth" in keys else "",
        )

    def get_detailed(self, visit_id):
        row = self.db.query_one(self.BASE_SELECT + "WHERE v.id = ?", (visit_id,))
        return self._map(row) if row else None

    def list_today(self):
        rows = self.db.query(self.BASE_SELECT + "WHERE v.visit_date = ? ORDER BY v.id", (date.today().isoformat(),))
        return [self._map(r) for r in rows]

    def list_active_today(self):
        rows = self.db.query(
            self.BASE_SELECT + "WHERE v.visit_date = ? AND v.status IN ('Menunggu','Diperiksa','Farmasi') ORDER BY v.id",
            (date.today().isoformat(),),
        )
        return [self._map(r) for r in rows]

    def list_pending_payment(self):
        rows = self.db.query(self.BASE_SELECT + "WHERE v.status = 'Farmasi' ORDER BY v.id")
        return [self._map(r) for r in rows]

    def queue_count(self, day, poli):
        row = self.db.query_one("SELECT COUNT(*) AS n FROM visits WHERE visit_date = ? AND poli = ?", (day, poli))
        return row["n"]

    def create(self, patient_id, visit_date, visit_time, queue_number, poli, doctor_id, complaint, status="Menunggu"):
        return self.db.execute(
            "INSERT INTO visits(patient_id, visit_date, visit_time, queue_number, poli, doctor_id, complaint, status, created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (patient_id, visit_date, visit_time, queue_number, poli, doctor_id, complaint, status, timestamp()),
        )

    def update_exam(self, visit_id, data, status):
        self.db.execute(
            "UPDATE visits SET blood_pressure=?, temperature=?, pulse=?, weight=?, height=?, complaint=?, objective=?, "
            "diagnosis_code=?, diagnosis_name=?, notes=?, status=? WHERE id=?",
            (
                data.get("blood_pressure", ""), data.get("temperature", ""), data.get("pulse", ""),
                data.get("weight", ""), data.get("height", ""), data.get("complaint", ""),
                data.get("objective", ""), data.get("diagnosis_code", ""), data.get("diagnosis_name", ""),
                data.get("notes", ""), status, visit_id,
            ),
        )

    def set_status(self, visit_id, status):
        self.db.execute("UPDATE visits SET status=? WHERE id=?", (status, visit_id))

    def stats_today(self):
        today = date.today().isoformat()
        v = self.db.query_one(
            "SELECT COUNT(*) AS total, "
            "COALESCE(SUM(CASE WHEN status IN ('Menunggu','Diperiksa') THEN 1 ELSE 0 END), 0) AS waiting, "
            "COALESCE(SUM(CASE WHEN status = 'Selesai' THEN 1 ELSE 0 END), 0) AS done "
            "FROM visits WHERE visit_date = ? AND status != 'Batal'",
            (today,),
        )
        pay = self.db.query_one(
            "SELECT COUNT(*) AS n, COALESCE(SUM(total), 0) AS revenue FROM payments WHERE date(paid_at) = ?",
            (today,),
        )
        return {
            "total": v["total"], "waiting": v["waiting"], "done": v["done"],
            "payments": pay["n"], "revenue": pay["revenue"],
        }


class MedicineRepository(BaseRepository):
    table = "medicines"

    def _map(self, row):
        return Medicine(
            id=row["id"], code=row["code"], name=row["name"], category=row["category"], unit=row["unit"],
            price=row["price"], stock=row["stock"], min_stock=row["min_stock"],
            expiry_date=row["expiry_date"], created_at=row["created_at"],
        )

    def list(self, search=""):
        if search:
            like = f"%{search}%"
            rows = self.db.query(
                "SELECT * FROM medicines WHERE name LIKE ? OR code LIKE ? OR category LIKE ? ORDER BY name",
                (like, like, like),
            )
        else:
            rows = self.db.query("SELECT * FROM medicines ORDER BY name")
        return [self._map(r) for r in rows]

    def code_exists(self, code, exclude_id=None):
        if exclude_id:
            row = self.db.query_one("SELECT id FROM medicines WHERE code = ? COLLATE NOCASE AND id != ?", (code, exclude_id))
        else:
            row = self.db.query_one("SELECT id FROM medicines WHERE code = ? COLLATE NOCASE", (code,))
        return row is not None

    def next_code(self):
        row = self.db.query_one("SELECT code FROM medicines WHERE code LIKE 'OB-%' ORDER BY code DESC LIMIT 1")
        seq = 1
        if row:
            try:
                seq = int(row["code"].split("-")[1]) + 1
            except (ValueError, IndexError):
                seq = 1
        return f"OB-{seq:03d}"

    def create(self, data):
        return self.db.execute(
            "INSERT INTO medicines(code, name, category, unit, price, stock, min_stock, expiry_date, created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (
                data["code"], data["name"], data["category"], data["unit"], data["price"],
                data["stock"], data["min_stock"], data["expiry_date"], timestamp(),
            ),
        )

    def update(self, med_id, data):
        self.db.execute(
            "UPDATE medicines SET code=?, name=?, category=?, unit=?, price=?, stock=?, min_stock=?, expiry_date=? WHERE id=?",
            (
                data["code"], data["name"], data["category"], data["unit"], data["price"],
                data["stock"], data["min_stock"], data["expiry_date"], med_id,
            ),
        )

    def increase_stock(self, med_id, qty):
        self.db.execute("UPDATE medicines SET stock = stock + ? WHERE id = ?", (int(qty), med_id))

    def decrease_stock(self, med_id, qty):
        self.db.execute("UPDATE medicines SET stock = MAX(stock - ?, 0) WHERE id = ?", (int(qty), med_id))


class PrescriptionRepository(BaseRepository):
    table = "prescriptions"

    def _map(self, row):
        return Prescription(
            id=row["id"], visit_id=row["visit_id"], medicine_id=row["medicine_id"],
            medicine_name=row["medicine_name"], qty=row["qty"], dosage=row["dosage"],
            price=row["price"], subtotal=row["subtotal"], created_at=row["created_at"],
        )

    def list_by_visit(self, visit_id):
        rows = self.db.query("SELECT * FROM prescriptions WHERE visit_id = ? ORDER BY id", (visit_id,))
        return [self._map(r) for r in rows]

    def add(self, visit_id, medicine_id, medicine_name, qty, dosage, price, subtotal):
        return self.db.execute(
            "INSERT INTO prescriptions(visit_id, medicine_id, medicine_name, qty, dosage, price, subtotal, created_at) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (visit_id, medicine_id, medicine_name, qty, dosage, price, subtotal, timestamp()),
        )

    def delete_by_visit(self, visit_id):
        self.db.execute("DELETE FROM prescriptions WHERE visit_id = ?", (visit_id,))


class PaymentRepository(BaseRepository):
    table = "payments"

    _SELECT = (
        "SELECT pay.*, p.full_name AS patient_name, v.queue_number AS queue_number "
        "FROM payments pay JOIN visits v ON v.id = pay.visit_id JOIN patients p ON p.id = v.patient_id "
    )

    def _map(self, row):
        keys = row.keys()
        return Payment(
            id=row["id"], visit_id=row["visit_id"], invoice_no=row["invoice_no"], method=row["method"],
            consultation_fee=row["consultation_fee"], medicine_total=row["medicine_total"],
            discount=row["discount"], total=row["total"], cash_received=row["cash_received"],
            change_amount=row["change_amount"], status=row["status"], paid_at=row["paid_at"],
            cashier_id=row["cashier_id"],
            patient_name=row["patient_name"] if "patient_name" in keys else "",
        )

    def get_by_visit(self, visit_id):
        row = self.db.query_one(self._SELECT + "WHERE pay.visit_id = ?", (visit_id,))
        return self._map(row) if row else None

    def get_detailed(self, payment_id):
        row = self.db.query_one(self._SELECT + "WHERE pay.id = ?", (payment_id,))
        return self._map(row) if row else None

    def add(self, visit_id, invoice_no, method, consultation_fee, medicine_total, discount, total,
            cash_received, change_amount, status, paid_at, cashier_id):
        return self.db.execute(
            "INSERT INTO payments(visit_id, invoice_no, method, consultation_fee, medicine_total, discount, total, "
            "cash_received, change_amount, status, paid_at, cashier_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (visit_id, invoice_no, method, consultation_fee, medicine_total, discount, total,
             cash_received, change_amount, status, paid_at, cashier_id),
        )

    def list_by_date(self, day):
        rows = self.db.query(self._SELECT + "WHERE date(pay.paid_at) = ? ORDER BY pay.id DESC", (day,))
        return [self._map(r) for r in rows]

    def count_by_date(self, day):
        row = self.db.query_one("SELECT COUNT(*) AS n FROM payments WHERE date(paid_at) = ?", (day,))
        return row["n"]

    def invoice_exists(self, invoice_no):
        return self.db.query_one("SELECT id FROM payments WHERE invoice_no = ?", (invoice_no,)) is not None


class SettingRepository:
    def __init__(self, db):
        self.db = db

    def get_all(self) -> dict:
        return {r["key"]: r["value"] for r in self.db.query("SELECT key, value FROM settings")}

    def get(self, key, default=""):
        row = self.db.query_one("SELECT value FROM settings WHERE key = ?", (key,))
        return row["value"] if row else default

    def set(self, key, value):
        self.db.execute("INSERT OR REPLACE INTO settings(key, value) VALUES(?, ?)", (key, str(value)))

    def set_many(self, values: dict):
        for key, value in values.items():
            self.set(key, value)
