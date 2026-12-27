"""Lapisan logika bisnis (Service Layer) aplikasi Klinika.

Semua aturan bisnis, validasi, dan orkestrasi antar-repository berada di sini
sehingga lapisan UI cukup memanggil method service dan menangani ServiceError.
"""
from __future__ import annotations

import sqlite3
from abc import ABC, abstractmethod
from datetime import date, datetime, timedelta

from ..config import (
    DAY_SHORT, PAYMENT_METHODS, POLI_FEES, POLI_PREFIX, ROLES,
    parse_date, rupiah, tanggal_singkat,
)
from .errors import ServiceError
from .models import User
from .repositories import (
    MedicineRepository, PatientRepository, PaymentRepository, PrescriptionRepository,
    SettingRepository, UserRepository, VisitRepository,
)
from .security import hash_password, verify_password

PERIODS = {"Hari Ini": 0, "7 Hari Terakhir": 6, "30 Hari Terakhir": 29, "Semua Waktu": None}


# ====================================================================== AUTH & USER
class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    def login(self, username: str, password: str) -> User:
        row = self.users.get_credentials(username)
        if row is None or not verify_password(password, row["password_hash"], row["salt"]):
            raise ServiceError("Username atau password salah. Silakan coba lagi.")
        if not row["is_active"]:
            raise ServiceError("Akun Anda sedang dinonaktifkan. Hubungi administrator klinik.")
        return self.users.get(row["id"])


class UserService:
    def __init__(self, users: UserRepository):
        self.users = users

    def list(self, search=""):
        return self.users.list(search)

    def get(self, user_id):
        return self.users.get(user_id)

    def doctors(self):
        return self.users.list_doctors()

    def _validate(self, data, user_id=None):
        full_name = (data.get("full_name") or "").strip()
        username = (data.get("username") or "").strip().lower()
        role = data.get("role") or ""
        if not full_name:
            raise ServiceError("Nama lengkap wajib diisi.")
        if len(username) < 3:
            raise ServiceError("Username minimal 3 karakter.")
        if " " in username:
            raise ServiceError("Username tidak boleh mengandung spasi.")
        if role not in ROLES:
            raise ServiceError("Peran pengguna tidak valid.")
        if self.users.username_exists(username, exclude_id=user_id):
            raise ServiceError(f"Username '{username}' sudah digunakan.")
        return full_name, username, role

    def create(self, data) -> User:
        full_name, username, role = self._validate(data)
        password = data.get("password") or ""
        if len(password) < 5:
            raise ServiceError("Password minimal 5 karakter.")
        digest, salt = hash_password(password)
        uid = self.users.create(username, digest, salt, full_name, role, data.get("is_active", True))
        return self.users.get(uid)

    def update(self, user_id, data, actor_id=None):
        user = self.users.get(user_id)
        if user is None:
            raise ServiceError("Pengguna tidak ditemukan.")
        full_name, username, role = self._validate(data, user_id=user_id)
        is_active = bool(data.get("is_active", True))
        password = data.get("password") or ""
        if password and len(password) < 5:
            raise ServiceError("Password baru minimal 5 karakter.")
        if user_id == actor_id:
            if not is_active:
                raise ServiceError("Anda tidak dapat menonaktifkan akun Anda sendiri.")
            if role != "admin":
                raise ServiceError("Anda tidak dapat mengubah peran akun Anda sendiri.")
        self.users.update(user_id, full_name, username, role, is_active)
        if password:
            digest, salt = hash_password(password)
            self.users.set_password(user_id, digest, salt)

    def set_active(self, user_id, active, actor_id=None):
        if user_id == actor_id and not active:
            raise ServiceError("Anda tidak dapat menonaktifkan akun Anda sendiri.")
        self.users.set_active(user_id, active)

    def delete(self, user_id, actor_id=None):
        if user_id == actor_id:
            raise ServiceError("Anda tidak dapat menghapus akun Anda sendiri.")
        user = self.users.get(user_id)
        if user is None:
            raise ServiceError("Pengguna tidak ditemukan.")
        if user.role == "admin":
            admins = [u for u in self.users.list() if u.role == "admin" and u.is_active]
            if len(admins) <= 1:
                raise ServiceError("Administrator terakhir tidak dapat dihapus.")
        try:
            self.users.delete(user_id)
        except sqlite3.IntegrityError as exc:
            raise ServiceError(
                "Pengguna memiliki riwayat kunjungan atau transaksi sehingga tidak dapat dihapus. "
                "Nonaktifkan akun ini sebagai gantinya."
            ) from exc


# ====================================================================== PASIEN
class PatientService:
    def __init__(self, patients: PatientRepository, visits: VisitRepository):
        self.patients = patients
        self.visits = visits

    def list(self, search=""):
        return self.patients.list(search)

    def list_names(self):
        return self.patients.list_all_by_name()

    def get(self, patient_id):
        return self.patients.get(patient_id)

    def count(self):
        return self.patients.count()

    def _validate(self, data):
        full_name = (data.get("full_name") or "").strip()
        nik = (data.get("nik") or "").strip()
        birth_date = (data.get("birth_date") or "").strip()
        if not full_name:
            raise ServiceError("Nama lengkap pasien wajib diisi.")
        if nik and (not nik.isdigit() or len(nik) != 16):
            raise ServiceError("NIK harus terdiri dari 16 digit angka.")
        if birth_date and parse_date(birth_date) is None:
            raise ServiceError("Format tanggal lahir harus YYYY-MM-DD, misalnya 1990-05-17.")
        return {
            "full_name": full_name,
            "nik": nik,
            "gender": data.get("gender") or "Laki-laki",
            "birth_date": birth_date,
            "phone": (data.get("phone") or "").strip(),
            "address": (data.get("address") or "").strip(),
            "blood_type": data.get("blood_type") or "-",
            "allergy": (data.get("allergy") or "").strip() or "-",
            "insurance": data.get("insurance") or "Umum",
        }

    def save(self, data, patient_id=None):
        clean = self._validate(data)
        if patient_id:
            if self.patients.get(patient_id) is None:
                raise ServiceError("Pasien tidak ditemukan.")
            self.patients.update(patient_id, clean)
            return self.patients.get(patient_id)
        clean["rm_number"] = self.patients.next_rm_number(date.today().year)
        new_id = self.patients.create(clean)
        return self.patients.get(new_id)

    def delete(self, patient_id):
        if self.patients.get(patient_id) is None:
            raise ServiceError("Pasien tidak ditemukan.")
        try:
            self.patients.delete(patient_id)
        except sqlite3.IntegrityError as exc:
            raise ServiceError("Pasien memiliki riwayat kunjungan sehingga tidak dapat dihapus.") from exc


# ====================================================================== KUNJUNGAN & PEMERIKSAAN
class VisitService:
    def __init__(self, db, visits: VisitRepository, patients: PatientRepository,
                 medicines: MedicineRepository, prescriptions: PrescriptionRepository,
                 users: UserRepository):
        self.db = db
        self.visits = visits
        self.patients = patients
        self.medicines = medicines
        self.prescriptions = prescriptions
        self.users = users

    # ---------------------------------------------------------------- pendaftaran
    def register(self, patient_id, poli, doctor_id, complaint) -> object:
        patient = self.patients.get(patient_id) if patient_id else None
        if patient is None:
            raise ServiceError("Silakan pilih pasien terlebih dahulu.")
        if poli not in POLI_FEES:
            raise ServiceError("Poli tujuan tidak valid.")
        doctor = self.users.get(doctor_id) if doctor_id else None
        if doctor is None or doctor.role != "dokter" or not doctor.is_active:
            raise ServiceError("Silakan pilih dokter pemeriksa yang aktif.")
        now = datetime.now()
        day = now.strftime("%Y-%m-%d")
        seq = self.visits.queue_count(day, poli) + 1
        queue = f"{POLI_PREFIX[poli]}-{seq:03d}"
        vid = self.visits.create(patient_id, day, now.strftime("%H:%M"), queue, poli, doctor_id,
                                 (complaint or "").strip(), "Menunggu")
        return self.visits.get_detailed(vid)

    def cancel(self, visit_id):
        visit = self.visits.get(visit_id)
        if visit is None:
            raise ServiceError("Kunjungan tidak ditemukan.")
        if visit.status != "Menunggu":
            raise ServiceError("Hanya kunjungan berstatus 'Menunggu' yang dapat dibatalkan.")
        with self.db.transaction():
            for old in self.prescriptions.list_by_visit(visit_id):
                self.medicines.increase_stock(old.medicine_id, old.qty)
            self.prescriptions.delete_by_visit(visit_id)
            self.visits.set_status(visit_id, "Batal")

    # ---------------------------------------------------------------- data kunjungan
    def get(self, visit_id):
        return self.visits.get_detailed(visit_id)

    def list_today(self):
        return self.visits.list_today()

    def list_active_today(self):
        return self.visits.list_active_today()

    def stats_today(self):
        return self.visits.stats_today()

    def prescriptions_of(self, visit_id):
        return self.prescriptions.list_by_visit(visit_id)

    # ---------------------------------------------------------------- pemeriksaan SOAP
    def save_examination(self, visit_id, data: dict, items: list[dict]):
        visit = self.visits.get(visit_id)
        if visit is None:
            raise ServiceError("Kunjungan tidak ditemukan.")
        if visit.status not in ("Menunggu", "Diperiksa", "Farmasi"):
            raise ServiceError("Kunjungan yang sudah selesai atau dibatalkan tidak dapat diubah.")
        if not (data.get("diagnosis_code") or "").strip():
            raise ServiceError("Diagnosis (A) wajib dipilih.")
        with self.db.transaction():
            # Kembalikan stok dari resep lama (jika dokter mengedit pemeriksaan)
            for old in self.prescriptions.list_by_visit(visit_id):
                self.medicines.increase_stock(old.medicine_id, old.qty)
            self.prescriptions.delete_by_visit(visit_id)
            for item in items:
                med = self.medicines.get(item["medicine_id"])
                if med is None:
                    raise ServiceError("Obat pada resep tidak ditemukan.")
                qty = int(item.get("qty", 0))
                if qty <= 0:
                    raise ServiceError("Jumlah obat harus lebih dari 0.")
                if med.stock < qty:
                    raise ServiceError(f"Stok {med.name} tidak cukup. Tersisa {med.stock} {med.unit}.")
                self.medicines.decrease_stock(med.id, qty)
                self.prescriptions.add(
                    visit_id, med.id, med.name, qty, item.get("dosage") or "-", med.price, med.price * qty,
                )
            self.visits.update_exam(visit_id, data, "Farmasi")


# ====================================================================== FARMASI
class PharmacyService:
    def __init__(self, medicines: MedicineRepository):
        self.medicines = medicines

    def list(self, search=""):
        return self.medicines.list(search)

    def get(self, med_id):
        return self.medicines.get(med_id)

    def save(self, data: dict, med_id=None):
        name = (data.get("name") or "").strip()
        if not name:
            raise ServiceError("Nama obat wajib diisi.")
        try:
            price = max(int(data.get("price") or 0), 0)
            stock = max(int(data.get("stock") or 0), 0)
            min_stock = max(int(data.get("min_stock") or 0), 0)
        except (TypeError, ValueError) as exc:
            raise ServiceError("Harga, stok, dan stok minimum harus berupa angka.") from exc
        expiry = (data.get("expiry_date") or "").strip()
        if expiry and parse_date(expiry) is None:
            raise ServiceError("Format tanggal kedaluwarsa harus YYYY-MM-DD, misalnya 2027-12-31.")
        code = (data.get("code") or "").strip().upper()
        if not code:
            if med_id:
                code = self.medicines.get(med_id).code
            else:
                code = self.medicines.next_code()
        if self.medicines.code_exists(code, exclude_id=med_id):
            raise ServiceError(f"Kode obat '{code}' sudah digunakan.")
        clean = {
            "code": code, "name": name, "category": data.get("category") or "Analgesik",
            "unit": data.get("unit") or "Tablet", "price": price, "stock": stock,
            "min_stock": min_stock, "expiry_date": expiry,
        }
        if med_id:
            if self.medicines.get(med_id) is None:
                raise ServiceError("Obat tidak ditemukan.")
            self.medicines.update(med_id, clean)
        else:
            self.medicines.create(clean)

    def delete(self, med_id):
        try:
            self.medicines.delete(med_id)
        except sqlite3.IntegrityError as exc:
            raise ServiceError("Obat sudah tercatat pada resep pasien sehingga tidak dapat dihapus.") from exc

    def add_stock(self, med_id, qty_value):
        med = self.medicines.get(med_id)
        if med is None:
            raise ServiceError("Obat tidak ditemukan.")
        try:
            qty = int(qty_value)
        except (TypeError, ValueError) as exc:
            raise ServiceError("Jumlah stok harus berupa angka bulat.") from exc
        if qty <= 0:
            raise ServiceError("Jumlah stok harus lebih dari 0.")
        self.medicines.increase_stock(med_id, qty)

    def summary(self) -> dict:
        meds = self.medicines.all()
        today = date.today()
        low = expiring = value = 0
        for m in meds:
            value += m.price * m.stock
            exp = parse_date(m.expiry_date)
            if exp and exp < today:
                expiring += 1
            elif m.stock <= m.min_stock:
                low += 1
            elif exp and (exp - today).days <= 60:
                expiring += 1
        return {"total": len(meds), "low": low, "expiring": expiring, "value": value}

    def attention(self, days: int = 60) -> list[dict]:
        """Daftar obat yang butuh perhatian: kedaluwarsa, stok menipis, atau segera kedaluwarsa."""
        today = date.today()
        expired, low, soon = [], [], []
        for m in self.medicines.all():
            exp = parse_date(m.expiry_date)
            if exp and exp < today:
                expired.append({
                    "medicine": m, "kind": "expired", "label": "Kedaluwarsa",
                    "note": f"Kedaluwarsa {tanggal_singkat(m.expiry_date)} · stok {m.stock} {m.unit}",
                })
            elif m.stock <= m.min_stock:
                low.append({
                    "medicine": m, "kind": "low", "label": "Stok menipis",
                    "note": f"Stok {m.stock} {m.unit} · minimum {m.min_stock}",
                })
            elif exp and (exp - today).days <= days:
                soon.append({
                    "medicine": m, "kind": "soon", "label": "Segera kedaluwarsa",
                    "note": f"Kedaluwarsa {tanggal_singkat(m.expiry_date)} · {(exp - today).days} hari lagi",
                })
        return expired + low + soon


# ====================================================================== KASIR (STRATEGY PATTERN)
class PaymentStrategy(ABC):
    """Strategy Pattern: setiap metode pembayaran punya aturan penyelesaian sendiri."""

    label = ""

    @abstractmethod
    def settle(self, total: int, cash_received: int) -> tuple[int, int, int, str]:
        """Mengembalikan (total_dibayar, uang_diterima, kembalian, catatan)."""


class CashStrategy(PaymentStrategy):
    label = "Tunai"

    def settle(self, total, cash_received):
        if cash_received < total:
            raise ServiceError(f"Uang diterima kurang {rupiah(total - cash_received)} dari total tagihan.")
        return total, cash_received, cash_received - total, "Pembayaran tunai diterima."


class QrisStrategy(PaymentStrategy):
    label = "QRIS"

    def settle(self, total, cash_received):
        return total, total, 0, "Pembayaran QRIS berhasil dikonfirmasi."


class DebitStrategy(PaymentStrategy):
    label = "Kartu Debit"

    def settle(self, total, cash_received):
        return total, total, 0, "Pembayaran kartu debit berhasil."


class InsuranceStrategy(PaymentStrategy):
    label = "BPJS / Asuransi"

    def settle(self, total, cash_received):
        return 0, 0, 0, "Seluruh biaya ditanggung oleh BPJS / asuransi. Pasien tidak dikenakan biaya."


PAYMENT_STRATEGIES: dict[str, PaymentStrategy] = {
    "Tunai": CashStrategy(),
    "QRIS": QrisStrategy(),
    "Kartu Debit": DebitStrategy(),
    "BPJS / Asuransi": InsuranceStrategy(),
}


class BillingService:
    def __init__(self, db, visits: VisitRepository, prescriptions: PrescriptionRepository,
                 payments: PaymentRepository):
        self.db = db
        self.visits = visits
        self.prescriptions = prescriptions
        self.payments = payments

    def pending_visits(self):
        return self.visits.list_pending_payment()

    def get_bill(self, visit_id):
        visit = self.visits.get_detailed(visit_id)
        if visit is None:
            return None
        fee = POLI_FEES.get(visit.poli, 50000)
        items = self.prescriptions.list_by_visit(visit_id)
        medicine_total = sum(i.subtotal for i in items)
        return {
            "visit": visit,
            "fee": fee,
            "items": items,
            "medicine_total": medicine_total,
            "subtotal": fee + medicine_total,
            "payment": self.payments.get_by_visit(visit_id),
        }

    def _next_invoice(self, now: datetime) -> str:
        key = now.strftime("%Y%m%d")
        seq = self.payments.count_by_date(now.strftime("%Y-%m-%d")) + 1
        while True:
            invoice = f"INV-{key}-{seq:03d}"
            if not self.payments.invoice_exists(invoice):
                return invoice
            seq += 1

    def pay(self, visit_id, method, discount, cash_received, cashier_id):
        strategy = PAYMENT_STRATEGIES.get(method)
        if strategy is None:
            raise ServiceError("Metode pembayaran tidak dikenal.")
        bill = self.get_bill(visit_id)
        if bill is None:
            raise ServiceError("Kunjungan tidak ditemukan.")
        if bill["payment"] is not None:
            raise ServiceError("Kunjungan ini sudah dibayar.")
        if bill["visit"].status != "Farmasi":
            raise ServiceError("Kunjungan belum siap dibayar atau sudah tidak aktif.")
        discount = max(int(discount or 0), 0)
        if discount > bill["subtotal"]:
            raise ServiceError("Diskon tidak boleh melebihi subtotal tagihan.")
        total = bill["subtotal"] - discount
        total_paid, cash_recorded, change, note = strategy.settle(total, int(cash_received or 0))
        now = datetime.now()
        with self.db.transaction():
            invoice = self._next_invoice(now)
            payment_id = self.payments.add(
                visit_id, invoice, method, bill["fee"], bill["medicine_total"], discount,
                total_paid, cash_recorded, change, "Lunas", now.strftime("%Y-%m-%d %H:%M"), cashier_id,
            )
            self.visits.set_status(visit_id, "Selesai")
        return self.payments.get_detailed(payment_id), note

    def payments_today(self):
        return self.payments.list_by_date(date.today().isoformat())


# ====================================================================== LAPORAN
class ReportService:
    def __init__(self, db):
        self.db = db

    def _range(self, period):
        today = date.today()
        offset = PERIODS.get(period, 6)
        start = date(2000, 1, 1) if offset is None else today - timedelta(days=offset)
        return start.isoformat(), today.isoformat()

    def summary(self, period="7 Hari Terakhir") -> dict:
        start, end = self._range(period)
        v = self.db.query_one(
            "SELECT COUNT(*) AS total, COALESCE(SUM(CASE WHEN status = 'Selesai' THEN 1 ELSE 0 END), 0) AS done "
            "FROM visits WHERE status != 'Batal' AND visit_date BETWEEN ? AND ?",
            (start, end),
        )
        pay = self.db.query_one(
            "SELECT COALESCE(SUM(total), 0) AS revenue, COUNT(*) AS n FROM payments WHERE date(paid_at) BETWEEN ? AND ?",
            (start, end),
        )
        np_ = self.db.query_one(
            "SELECT COUNT(*) AS n FROM patients WHERE date(created_at) BETWEEN ? AND ?", (start, end),
        )
        by_poli = self.db.query(
            "SELECT v.poli AS poli, COUNT(DISTINCT v.id) AS visits, COALESCE(SUM(pay.total), 0) AS revenue "
            "FROM visits v LEFT JOIN payments pay ON pay.visit_id = v.id "
            "WHERE v.status != 'Batal' AND v.visit_date BETWEEN ? AND ? "
            "GROUP BY v.poli ORDER BY visits DESC",
            (start, end),
        )
        top_diag = self.db.query(
            "SELECT diagnosis_code AS code, diagnosis_name AS name, COUNT(*) AS n FROM visits "
            "WHERE status != 'Batal' AND diagnosis_code != '' AND visit_date BETWEEN ? AND ? "
            "GROUP BY diagnosis_code, diagnosis_name ORDER BY n DESC, diagnosis_name ASC LIMIT 5",
            (start, end),
        )
        total = v["total"]
        revenue = pay["revenue"]
        return {
            "visits": total,
            "completed": v["done"],
            "revenue": revenue,
            "payments": pay["n"],
            "avg": (revenue / total) if total else 0,
            "new_patients": np_["n"],
            "by_poli": [dict(r) for r in by_poli],
            "top_diag": [dict(r) for r in top_diag],
        }

    def weekly_series(self) -> list[dict]:
        today = date.today()
        series = []
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            ds = day.isoformat()
            row = self.db.query_one(
                "SELECT (SELECT COUNT(*) FROM visits WHERE visit_date = ? AND status != 'Batal') AS visits, "
                "(SELECT COALESCE(SUM(total), 0) FROM payments WHERE date(paid_at) = ?) AS revenue",
                (ds, ds),
            )
            series.append({
                "date": ds, "day_name": DAY_SHORT[day.weekday()], "day_num": day.day,
                "visits": row["visits"], "revenue": row["revenue"],
            })
        return series

    def visit_rows(self, period) -> tuple[list[str], list[list]]:
        start, end = self._range(period)
        rows = self.db.query(
            "SELECT v.visit_date AS visit_date, v.visit_time AS visit_time, v.queue_number AS queue_number, "
            "p.rm_number AS rm_number, p.full_name AS patient_name, v.poli AS poli, "
            "COALESCE(u.full_name, '-') AS doctor_name, v.diagnosis_code AS diagnosis_code, "
            "v.diagnosis_name AS diagnosis_name, v.status AS status, COALESCE(pay.total, 0) AS paid "
            "FROM visits v JOIN patients p ON p.id = v.patient_id "
            "LEFT JOIN users u ON u.id = v.doctor_id LEFT JOIN payments pay ON pay.visit_id = v.id "
            "WHERE v.visit_date BETWEEN ? AND ? ORDER BY v.visit_date, v.id",
            (start, end),
        )
        headers = ["Tanggal", "Jam", "No. Antrean", "No. RM", "Nama Pasien", "Poli", "Dokter", "Kode ICD", "Diagnosis", "Status", "Dibayar (Rp)"]
        data = [[
            r["visit_date"], r["visit_time"], r["queue_number"], r["rm_number"], r["patient_name"], r["poli"],
            r["doctor_name"], r["diagnosis_code"] or "-", r["diagnosis_name"] or "-", r["status"], r["paid"],
        ] for r in rows]
        return headers, data

    def payment_rows(self, period) -> tuple[list[str], list[list]]:
        start, end = self._range(period)
        rows = self.db.query(
            "SELECT pay.paid_at AS paid_at, pay.invoice_no AS invoice_no, p.full_name AS patient_name, "
            "pay.method AS method, pay.consultation_fee AS consultation_fee, pay.medicine_total AS medicine_total, "
            "pay.discount AS discount, pay.total AS total, pay.status AS status "
            "FROM payments pay JOIN visits v ON v.id = pay.visit_id JOIN patients p ON p.id = v.patient_id "
            "WHERE date(pay.paid_at) BETWEEN ? AND ? ORDER BY pay.paid_at, pay.id",
            (start, end),
        )
        headers = ["Waktu Bayar", "No. Invoice", "Nama Pasien", "Metode", "Konsultasi (Rp)", "Obat (Rp)", "Diskon (Rp)", "Total (Rp)", "Status"]
        data = [[
            r["paid_at"], r["invoice_no"], r["patient_name"], r["method"], r["consultation_fee"],
            r["medicine_total"], r["discount"], r["total"], r["status"],
        ] for r in rows]
        return headers, data


# ====================================================================== PENGATURAN
class SettingsService:
    def __init__(self, settings: SettingRepository):
        self.settings = settings

    def get_all(self) -> dict:
        return self.settings.get_all()

    def save_profile(self, data: dict):
        for key, value in data.items():
            self.settings.set(key, (value or "").strip())


# ====================================================================== SERVICE CONTAINER
class Services:
    """Container sederhana yang merakit seluruh repository dan service."""

    def __init__(self, db):
        self.db = db
        self.users_repo = UserRepository(db)
        self.patients_repo = PatientRepository(db)
        self.visits_repo = VisitRepository(db)
        self.medicines_repo = MedicineRepository(db)
        self.prescriptions_repo = PrescriptionRepository(db)
        self.payments_repo = PaymentRepository(db)
        self.settings_repo = SettingRepository(db)

        self.auth = AuthService(self.users_repo)
        self.users = UserService(self.users_repo)
        self.patients = PatientService(self.patients_repo, self.visits_repo)
        self.visits = VisitService(db, self.visits_repo, self.patients_repo, self.medicines_repo,
                                   self.prescriptions_repo, self.users_repo)
        self.pharmacy = PharmacyService(self.medicines_repo)
        self.billing = BillingService(db, self.visits_repo, self.prescriptions_repo, self.payments_repo)
        self.reports = ReportService(db)
        self.settings = SettingsService(self.settings_repo)

    @property
    def payment_methods(self) -> list[str]:
        return list(PAYMENT_METHODS)
