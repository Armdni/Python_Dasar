"""Halaman Pendaftaran & Antrean: formulir pendaftaran kunjungan dan daftar antrean hari ini."""
from datetime import date

import customtkinter as ctk

from ...config import POLI_FEES, POLI_PREFIX, rupiah, short_name
from ...core.errors import ServiceError
from ..theme import MUTED, PRIMARY, SOFT, TEXT, font, status_badge
from ..widgets import (
    BaseView, Card, DataTable, ask_confirm, combo, field_box, primary_button, show_error, textbox,
)


class RegistrationView(BaseView):
    page_key = "pendaftaran"

    def build(self, **kwargs):
        self._patients = self.svc.patients.list_names()
        self._doctors = self.svc.users.doctors()
        self._patient_map = {f"{p.rm_number}  ·  {p.full_name}": p.id for p in self._patients}
        self._doctor_map = {d.full_name: d.id for d in self._doctors}

        self._build_form()
        self._build_queue()

    # ---------------------------------------------------------------- formulir pendaftaran
    def _build_form(self):
        card = Card(self.body)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        body = card.body
        for col in range(3):
            body.grid_columnconfigure(col, weight=1)

        header = ctk.CTkFrame(body, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(header, text="Formulir Pendaftaran Pasien", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(header, text="Pilih pasien, poli tujuan, dan dokter pemeriksa. Nomor antrean dibuat otomatis.",
                     font=font(11), text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 0))

        patient_box = field_box(body, "Pasien *", row=1, col=0, colspan=2, padx=(0, 12))
        patient_values = list(self._patient_map.keys()) or ["Belum ada pasien terdaftar"]
        self.patient_cb = combo(patient_box, patient_values)
        self.patient_cb.grid(row=1, column=0, sticky="ew")

        poli_box = field_box(body, "Poli Tujuan *", row=1, col=2)
        self.poli_cb = combo(poli_box, list(POLI_FEES.keys()), command=self._on_poli)
        self.poli_cb.grid(row=1, column=0, sticky="ew")

        doctor_box = field_box(body, "Dokter Pemeriksa *", row=2, col=0, padx=(0, 12))
        doctor_values = [d.full_name for d in self._doctors] or ["Belum ada dokter aktif"]
        self.doctor_cb = combo(doctor_box, doctor_values)
        self.doctor_cb.grid(row=1, column=0, sticky="ew")

        complaint_box = field_box(body, "Keluhan Awal", row=2, col=1, colspan=2)
        self.complaint_tb = textbox(complaint_box, height=74)
        self.complaint_tb.grid(row=1, column=0, sticky="ew")

        strip = ctk.CTkFrame(body, fg_color=SOFT, corner_radius=12)
        strip.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 12))
        self.info_lbl = ctk.CTkLabel(strip, text="", font=font(12, "bold"), text_color=PRIMARY, anchor="w")
        self.info_lbl.pack(fill="x", padx=14, pady=10)

        footer = ctk.CTkFrame(body, fg_color="transparent")
        footer.grid(row=4, column=0, columnspan=3, sticky="ew")
        self.register_btn = primary_button(footer, "🎫  Daftarkan & Ambil Nomor Antrean", command=self._register,
                                           width=330, height=42)
        self.register_btn.pack(side="right")

        self._on_poli(self.poli_cb.get())

    def _on_poli(self, choice=None):
        poli = choice or self.poli_cb.get()
        fee = POLI_FEES.get(poli, 0)
        seq = self.svc.visits_repo.queue_count(date.today().isoformat(), poli) + 1
        example = f"{POLI_PREFIX.get(poli, 'X')}-{seq:03d}"
        self.info_lbl.configure(
            text=f"💡  Biaya konsultasi {poli}: {rupiah(fee)}   ·   Perkiraan nomor antrean berikutnya: {example}")

    def _register(self):
        patient_id = self._patient_map.get(self.patient_cb.get())
        doctor_id = self._doctor_map.get(self.doctor_cb.get())
        complaint = self.complaint_tb.get("1.0", "end").strip()
        try:
            visit = self.svc.visits.register(patient_id, self.poli_cb.get(), doctor_id, complaint)
        except ServiceError as exc:
            show_error(self.app, "Pendaftaran Gagal", str(exc))
            return
        self.toast(f"Pendaftaran berhasil! Nomor antrean {visit.queue_number} untuk {visit.patient_name}.")
        self.refresh()

    # ---------------------------------------------------------------- antrean hari ini
    def _build_queue(self):
        card = Card(self.body)
        card.grid(row=1, column=0, sticky="ew")
        header = ctk.CTkFrame(card.body, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(header, text="Antrean Hari Ini", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        visits = self.svc.visits.list_today()
        active = [v for v in visits if v.status != "Batal"]
        ctk.CTkLabel(header, text=f"{len(active)} kunjungan aktif", font=font(11), text_color=MUTED).pack(
            side="right")

        table = DataTable(
            card.body,
            [("Antrean", 0, "w"), ("Pasien", 3, "w"), ("Poli", 2, "w"), ("Dokter", 2, "w"),
             ("Keluhan", 3, "w"), ("Status", 0, "e")],
            empty_text="Belum ada antrean hari ini. Daftarkan pasien pertama Anda melalui formulir di atas.",
            has_actions=True,
        )
        table.pack(fill="x")
        for visit in visits:
            table.add_row(
                [
                    ("badge", visit.queue_number, PRIMARY, SOFT),
                    ("strong", short_name(visit.patient_name, 24)),
                    ("muted", visit.poli),
                    short_name(visit.doctor_name, 18),
                    ("muted", short_name(visit.complaint or "-", 30)),
                    status_badge(visit.status),
                ],
                actions=self._actions_for(visit),
            )

    def _actions_for(self, visit):
        actions = []
        if visit.status == "Menunggu":
            if self.app.can_access("pemeriksaan"):
                actions.append(("Periksa", "primary",
                                lambda v=visit: self.app.navigate("pemeriksaan", visit_id=v.id)))
            actions.append(("Batalkan", "danger", lambda v=visit: self._cancel(v)))
        elif visit.status == "Farmasi":
            if self.app.can_access("pemeriksaan"):
                actions.append(("Periksa", "purple",
                                lambda v=visit: self.app.navigate("pemeriksaan", visit_id=v.id)))
            if self.app.can_access("kasir"):
                actions.append(("Bayar", "success",
                                lambda v=visit: self.app.navigate("kasir", visit_id=v.id)))
        return actions

    def _cancel(self, visit):
        confirmed = ask_confirm(
            self.app, "Batalkan Kunjungan",
            f"Batalkan kunjungan {visit.patient_name} (antrean {visit.queue_number})?", confirm_text="Ya, batalkan",
            danger=True,
        )
        if not confirmed:
            return
        try:
            self.svc.visits.cancel(visit.id)
        except ServiceError as exc:
            show_error(self.app, "Tidak Dapat Membatalkan", str(exc))
            return
        self.toast(f"Kunjungan {visit.queue_number} telah dibatalkan.", "info")
        self.refresh()
