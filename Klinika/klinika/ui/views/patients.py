"""Halaman Data Pasien: pencarian, tabel pasien, tambah/edit, dan hapus."""
import customtkinter as ctk

from ...config import BLOOD_TYPES, GENDERS, INSURANCE_TYPES
from ...core.errors import ServiceError
from ..theme import BORDER, MUTED, PRIMARY, SOFT, TEAL, TEAL_BG, TEXT, PURPLE, PURPLE_BG, font
from ..widgets import (
    BaseView, Card, DataTable, FormDialog, ask_confirm, combo, entry, field_box, primary_button,
    show_error,
)


def insurance_badge(insurance):
    if insurance == "BPJS Kesehatan":
        return ("badge", insurance, TEAL, TEAL_BG)
    if insurance == "Asuransi Swasta":
        return ("badge", insurance, PURPLE, PURPLE_BG)
    return ("badge", insurance, MUTED, "#EEF2F8")


class PatientsView(BaseView):
    page_key = "pasien"

    def build(self, **kwargs):
        toolbar = ctk.CTkFrame(self.body, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        toolbar.grid_columnconfigure(0, weight=1)
        self.search_entry = entry(toolbar, "🔍  Cari nama, No. RM, NIK, atau telepon...", width=400)
        self.search_entry.grid(row=0, column=0, sticky="w")
        self.search_entry.bind("<KeyRelease>", lambda event: self._load())
        primary_button(toolbar, "＋  Pasien Baru", command=self._add, width=170).grid(row=0, column=1, sticky="e")

        card = Card(self.body)
        card.grid(row=1, column=0, sticky="ew")
        self.table = DataTable(
            card.body,
            [("No. RM", 0, "w"), ("Nama Pasien", 3, "w"), ("NIK", 2, "w"), ("JK", 0, "w"),
             ("Umur", 0, "w"), ("Telepon", 2, "w"), ("Asuransi", 0, "w")],
            empty_text="Tidak ada data pasien yang cocok.", has_actions=True,
        )
        self.table.pack(fill="x")
        self._load()

    def _load(self):
        self.table.clear()
        patients = self.svc.patients.list(self.search_entry.get().strip())
        if not patients:
            return
        for patient in patients:
            gender = "L" if patient.gender == "Laki-laki" else "P"
            self.table.add_row(
                [
                    ("badge", patient.rm_number, PRIMARY, SOFT),
                    ("strong", patient.full_name),
                    ("muted", patient.nik or "-"),
                    gender,
                    f"{patient.age} th" if patient.age != "-" else "-",
                    patient.phone or "-",
                    insurance_badge(patient.insurance),
                ],
                actions=[
                    ("Edit", "primary", lambda p=patient: self._open_form(p)),
                    ("Hapus", "danger", lambda p=patient: self._delete(p)),
                ],
            )

    def _add(self):
        self._open_form(None)

    def _open_form(self, patient=None):
        editing = patient is not None
        dialog = FormDialog(
            self.app,
            "Edit Data Pasien" if editing else "Pasien Baru",
            subtitle=(f"No. RM {patient.rm_number} · {patient.full_name}" if editing else
                      "Lengkapi identitas pasien. Nomor rekam medis (RM) dibuat otomatis oleh sistem."),
            width=640, height=660, submit_text="Simpan Pasien",
        )
        body = dialog.body

        name_box = field_box(body, "Nama Lengkap *", row=0, col=0, colspan=2, padx=(0, 12))
        name_e = entry(name_box, "Contoh: Budi Santoso")
        name_e.grid(row=1, column=0, sticky="ew")

        nik_box = field_box(body, "NIK (16 digit)", row=1, col=0, padx=(0, 12))
        nik_e = entry(nik_box, "Opsional, angka saja")
        nik_e.grid(row=1, column=0, sticky="ew")

        birth_box = field_box(body, "Tanggal Lahir", row=1, col=1)
        birth_e = entry(birth_box, "YYYY-MM-DD, mis. 1990-05-17")
        birth_e.grid(row=1, column=0, sticky="ew")

        gender_box = field_box(body, "Jenis Kelamin", row=2, col=0, padx=(0, 12))
        gender_cb = combo(gender_box, GENDERS)
        gender_cb.grid(row=1, column=0, sticky="ew")

        blood_box = field_box(body, "Golongan Darah", row=2, col=1)
        blood_cb = combo(blood_box, BLOOD_TYPES)
        blood_cb.grid(row=1, column=0, sticky="ew")

        phone_box = field_box(body, "No. Telepon", row=3, col=0, padx=(0, 12))
        phone_e = entry(phone_box, "Contoh: 0812-3456-7890")
        phone_e.grid(row=1, column=0, sticky="ew")

        insurance_box = field_box(body, "Penjamin", row=3, col=1)
        insurance_cb = combo(insurance_box, INSURANCE_TYPES)
        insurance_cb.grid(row=1, column=0, sticky="ew")

        address_box = field_box(body, "Alamat", row=4, col=0, colspan=2, padx=(0, 12))
        address_e = entry(address_box, "Nama jalan, nomor, kota")
        address_e.grid(row=1, column=0, sticky="ew")

        allergy_box = field_box(body, "Riwayat Alergi", row=5, col=0, colspan=2, padx=(0, 12))
        allergy_e = entry(allergy_box, "Contoh: Udang, Debu, atau '-' bila tidak ada")
        allergy_e.grid(row=1, column=0, sticky="ew")

        if editing:
            name_e.insert(0, patient.full_name)
            nik_e.insert(0, patient.nik)
            birth_e.insert(0, patient.birth_date)
            gender_cb.set(patient.gender if patient.gender in GENDERS else GENDERS[0])
            blood_cb.set(patient.blood_type if patient.blood_type in BLOOD_TYPES else "-")
            phone_e.insert(0, patient.phone)
            insurance_cb.set(patient.insurance if patient.insurance in INSURANCE_TYPES else INSURANCE_TYPES[0])
            address_e.insert(0, patient.address)
            allergy_e.insert(0, "" if patient.allergy == "-" else patient.allergy)

        def save():
            data = {
                "full_name": name_e.get(), "nik": nik_e.get(), "birth_date": birth_e.get(),
                "gender": gender_cb.get(), "blood_type": blood_cb.get(), "phone": phone_e.get(),
                "insurance": insurance_cb.get(), "address": address_e.get(), "allergy": allergy_e.get(),
            }
            try:
                saved = self.svc.patients.save(data, patient.id if editing else None)
            except ServiceError as exc:
                dialog.set_error(str(exc))
                return
            dialog.close()
            self.toast(f"Pasien {saved.full_name} berhasil {'diperbarui' if editing else 'ditambahkan'} "
                       f"({saved.rm_number}).")
            self._load()

        dialog._on_submit = save
        dialog.show_dialog(focus=name_e)

    def _delete(self, patient):
        confirmed = ask_confirm(
            self.app, "Hapus Data Pasien",
            f"Data pasien {patient.full_name} ({patient.rm_number}) akan dihapus permanen. Lanjutkan?",
            confirm_text="Ya, hapus", danger=True,
        )
        if not confirmed:
            return
        try:
            self.svc.patients.delete(patient.id)
        except ServiceError as exc:
            show_error(self.app, "Tidak Dapat Menghapus", str(exc))
            return
        self.toast(f"Pasien {patient.full_name} telah dihapus.", "info")
        self._load()
