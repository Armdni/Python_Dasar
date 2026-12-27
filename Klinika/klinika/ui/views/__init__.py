from .cashier import CashierView
from .dashboard import DashboardView
from .examination import ExaminationView
from .patients import PatientsView
from .pharmacy import PharmacyView
from .registration import RegistrationView
from .reports import ReportsView
from .settings import SettingsView
from .users import UsersView

VIEWS = {
    "dashboard": DashboardView,
    "pasien": PatientsView,
    "pendaftaran": RegistrationView,
    "pemeriksaan": ExaminationView,
    "farmasi": PharmacyView,
    "kasir": CashierView,
    "laporan": ReportsView,
    "pengguna": UsersView,
    "pengaturan": SettingsView,
}
