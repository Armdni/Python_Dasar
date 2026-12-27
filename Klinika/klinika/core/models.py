"""Model domain (dataclass) yang merepresentasikan entitas Klinika."""
from dataclasses import dataclass
from datetime import date

from ..config import ROLES, parse_date


def initials_of(name: str) -> str:
    parts = [p for p in (name or "").replace(".", " ").split() if p.lower() not in ("dr", "ns", "apt", "hj", "h")]
    if not parts:
        parts = (name or "?").split()[:2]
    return "".join(p[0].upper() for p in parts[:2]) or "?"


def _age_of(birth_iso: str):
    birth = parse_date(birth_iso)
    if birth is None:
        return "-"
    today = date.today()
    years = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
    return max(years, 0)


@dataclass
class User:
    id: int | None = None
    username: str = ""
    full_name: str = ""
    role: str = ""
    is_active: int = 1
    created_at: str = ""

    @property
    def role_label(self) -> str:
        return ROLES.get(self.role, self.role)

    @property
    def initials(self) -> str:
        return initials_of(self.full_name)


@dataclass
class Patient:
    id: int | None = None
    rm_number: str = ""
    nik: str = ""
    full_name: str = ""
    gender: str = "Laki-laki"
    birth_date: str = ""
    phone: str = ""
    address: str = ""
    blood_type: str = "-"
    allergy: str = "-"
    insurance: str = "Umum"
    created_at: str = ""

    @property
    def age(self):
        return _age_of(self.birth_date)

    @property
    def initials(self) -> str:
        return initials_of(self.full_name)


@dataclass
class Visit:
    id: int | None = None
    patient_id: int = 0
    visit_date: str = ""
    visit_time: str = ""
    queue_number: str = ""
    poli: str = ""
    doctor_id: int | None = None
    complaint: str = ""
    objective: str = ""
    status: str = "Menunggu"
    blood_pressure: str = ""
    temperature: str = ""
    pulse: str = ""
    weight: str = ""
    height: str = ""
    diagnosis_code: str = ""
    diagnosis_name: str = ""
    notes: str = ""
    created_at: str = ""
    # kolom hasil JOIN (opsional, diisi oleh repository)
    patient_name: str = ""
    rm_number: str = ""
    doctor_name: str = ""
    patient_allergy: str = "-"
    patient_gender: str = ""
    patient_birth: str = ""

    @property
    def patient_age(self):
        return _age_of(self.patient_birth)


@dataclass
class Medicine:
    id: int | None = None
    code: str = ""
    name: str = ""
    category: str = ""
    unit: str = ""
    price: int = 0
    stock: int = 0
    min_stock: int = 0
    expiry_date: str = ""
    created_at: str = ""


@dataclass
class Prescription:
    id: int | None = None
    visit_id: int = 0
    medicine_id: int = 0
    medicine_name: str = ""
    qty: int = 0
    dosage: str = ""
    price: int = 0
    subtotal: int = 0
    created_at: str = ""


@dataclass
class Payment:
    id: int | None = None
    visit_id: int = 0
    invoice_no: str = ""
    method: str = ""
    consultation_fee: int = 0
    medicine_total: int = 0
    discount: int = 0
    total: int = 0
    cash_received: int = 0
    change_amount: int = 0
    status: str = "Lunas"
    paid_at: str = ""
    cashier_id: int | None = None
    patient_name: str = ""
