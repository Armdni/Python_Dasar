"""Halaman Pemeriksaan Pasien: catatan SOAP, diagnosis ICD, dan resep obat."""
import customtkinter as ctk

from ...config import ICD_LIST, rupiah, short_name, tanggal_singkat
from ...core.errors import ServiceError
from ..theme import (
    BORDER, CARD, DANGER, DANGER_BG, DANGER_HOVER, MUTED, PRIMARY, SOFT, SOFT_2, TEXT, font, status_badge,
)
from ..widgets import (
    BaseView, Card, DataTable, avatar, combo, entry, field_box, ghost_button, make_badge, primary_button,
    show_error, textbox, wrapped_label,
)


class ExaminationView(BaseView):
    page_key = "pemeriksaan"

    def build(self, visit_id=None, **kwargs):
        self._items = []          # resep yang sedang disusun (staged)
        self._original_qty = {}   # jumlah resep lama per obat (untuk hitung stok tersedia)
        self.visit = None
        self._visit_map = {}

        active = self.svc.visits.list_active_today()
        if visit_id is not None:
            found = self.svc.visits.get(visit_id)
            if found is not None:
                self.visit = found
        if self.visit is None and active:
            self.visit = active[0]

        # ------------------------------------------------------------ pemilih kunjungan
        selector = ctk.CTkFrame(self.body, fg_color="transparent")
        selector.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(selector, text="Kunjungan aktif", font=font(11, "bold"), text_color=MUTED).pack(
            side="left", padx=(0, 10))
        choices = []
        if self.visit is not None and all(v.id != self.visit.id for v in active):
            choices.append(self._display(self.visit))
        choices.extend(self._display(v) for v in active)
        self._visit_map = {self._display(v): v.id for v in active}
        if self.visit is not None:
            self._visit_map[self._display(self.visit)] = self.visit.id
        self.visit_cb = combo(selector, choices or ["Tidak ada kunjungan aktif"], width=480,
                              command=self._on_pick)
        self.visit_cb.pack(side="left")
        ctk.CTkLabel(selector, text=f"{len(active)} antrean aktif hari ini", font=font(11),
                     text_color=MUTED).pack(side="left", padx=(12, 0))

        if self.visit is None:
            self._build_empty()
            return

        self._build_banner(self.visit)
        if self.visit.status in ("Selesai", "Batal"):
            self._build_summary(self.visit)
            return
        self._prepare_state(self.visit)
        self._build_work_area(self.visit)

    @staticmethod
    def _display(visit):
        return f"{visit.queue_number}  ·  {short_name(visit.patient_name, 22)}  ·  {visit.poli}  ·  {visit.status}"

    def _on_pick(self, choice):
        target = self._visit_map.get(choice)
        if target and (self.visit is None or target != self.visit.id):
            self.app.navigate("pemeriksaan", visit_id=target)

    # ---------------------------------------------------------------- kondisi kosong
    def _build_empty(self):
        card = Card(self.body)
        card.grid(row=1, column=0, sticky="ew")
        inner = ctk.CTkFrame(card.body, fg_color=SOFT_2, corner_radius=14)
        inner.pack(fill="x")
        ctk.CTkLabel(inner, text="🩺", font=font(34)).pack(pady=(26, 4))
        ctk.CTkLabel(inner, text="Belum ada kunjungan yang menunggu pemeriksaan", font=font(15, "bold"),
                     text_color=TEXT).pack()
        ctk.CTkLabel(inner, text="Daftarkan pasien terlebih dahulu di halaman Pendaftaran, lalu pilih kunjungan di sini.",
                     font=font(12), text_color=MUTED).pack(pady=(4, 14))
        if self.app.can_access("pendaftaran"):
            ghost_button(inner, "📝  Ke Halaman Pendaftaran", command=lambda: self.app.navigate("pendaftaran"),
                         width=230).pack(pady=(0, 24))

    # ---------------------------------------------------------------- banner pasien
    def _build_banner(self, visit):
        card = Card(self.body, padding=14)
        card.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        row = ctk.CTkFrame(card.body, fg_color="transparent")
        row.pack(fill="x")
        avatar(row, self._initials(visit.patient_name), size=46, bg=SOFT, fg=PRIMARY, font_size=15).pack(
            side="left", padx=(4, 0))
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", padx=(12, 8), fill="x", expand=True)
        ctk.CTkLabel(info, text=visit.patient_name, font=font(17, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        sub = (f"RM {visit.rm_number}  ·  {visit.patient_age} th  ·  {visit.patient_gender}  ·  "
               f"{tanggal_singkat(visit.visit_date)} {visit.visit_time}")
        ctk.CTkLabel(info, text=sub, font=font(11), text_color=MUTED, anchor="w").pack(fill="x")
        ctk.CTkLabel(info, text=f"Keluhan: {short_name(visit.complaint, 72) or '-'}", font=font(11),
                     text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 0))

        badges = ctk.CTkFrame(row, fg_color="transparent")
        badges.pack(side="right")
        allergy = visit.patient_allergy or "-"
        if allergy not in ("-", "", "Tidak ada"):
            make_badge(badges, f"⚠  Alergi: {allergy}", DANGER, DANGER_BG).pack(side="right", padx=(6, 0))
        else:
            make_badge(badges, "Tidak ada alergi", MUTED, "#EEF2F8").pack(side="right", padx=(6, 0))
        fg, bg = status_badge(visit.status)[2], status_badge(visit.status)[3]
        make_badge(badges, visit.status, fg, bg).pack(side="right", padx=(6, 0))
        make_badge(badges, visit.poli, PRIMARY, SOFT).pack(side="right", padx=(6, 0))
        make_badge(badges, visit.queue_number, TEXT, "#EEF2F8").pack(side="right", padx=(6, 0))

    @staticmethod
    def _initials(name):
        parts = [p for p in (name or "").replace(".", " ").split() if p.lower() not in ("dr", "ns", "apt", "hj", "h")]
        return "".join(p[0].upper() for p in (parts or ["?"])[:2])

    # ---------------------------------------------------------------- status resep
    def _prepare_state(self, visit):
        self._meds = self.svc.pharmacy.list()
        self._med_map = {f"{m.code} · {m.name}": m for m in self._meds}
        self._med_by_id = {m.id: m for m in self._meds}
        for rx in self.svc.visits.prescriptions_of(visit.id):
            med = self._med_by_id.get(rx.medicine_id)
            self._items.append({
                "medicine_id": rx.medicine_id, "name": rx.medicine_name, "unit": med.unit if med else "",
                "price": rx.price, "qty": rx.qty, "dosage": rx.dosage,
            })
            self._original_qty[rx.medicine_id] = self._original_qty.get(rx.medicine_id, 0) + rx.qty

    def _build_work_area(self, visit):
        area = ctk.CTkFrame(self.body, fg_color="transparent")
        area.grid(row=2, column=0, sticky="ew")
        area.grid_columnconfigure(0, weight=3, uniform="exam")
        area.grid_columnconfigure(1, weight=2, uniform="exam")

        self._build_soap_card(area, visit)
        self._build_rx_card(area)

    # ---------------------------------------------------------------- kartu SOAP
    def _build_soap_card(self, area, visit):
        card = Card(area)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        body = card.body
        ctk.CTkLabel(body, text="🩺  Pemeriksaan SOAP", font=font(15, "bold"), text_color=TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(body, text="Subjektif · Objektif · Assessment · Plan", font=font(11), text_color=MUTED,
                     anchor="w").pack(fill="x", pady=(2, 12))

        vitals = ctk.CTkFrame(body, fg_color="transparent")
        vitals.pack(fill="x", pady=(0, 2))
        for col in range(5):
            vitals.grid_columnconfigure(col, weight=1, uniform="vital")

        def vital(col, label, placeholder, value):
            box = field_box(vitals, label, row=0, col=col, padx=(0, 8) if col < 4 else (0, 0), pady=(0, 10))
            widget = entry(box, placeholder, height=38)
            if value:
                widget.insert(0, str(value))
            widget.grid(row=1, column=0, sticky="ew")
            return widget

        self.bp_e = vital(0, "TD (mmHg)", "120/80", visit.blood_pressure)
        self.temp_e = vital(1, "Suhu (°C)", "36.8", visit.temperature)
        self.pulse_e = vital(2, "Nadi (/mnt)", "80", visit.pulse)
        self.weight_e = vital(3, "Berat (kg)", "60", visit.weight)
        self.height_e = vital(4, "Tinggi (cm)", "165", visit.height)

        self.complaint_tb = self._labelled_textbox(body, "S — Keluhan Utama (Subjektif)", visit.complaint, 64)
        self.objective_tb = self._labelled_textbox(body, "O — Pemeriksaan Fisik (Objektif)", visit.objective, 64)

        diag_box = ctk.CTkFrame(body, fg_color="transparent")
        diag_box.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(diag_box, text="A — Diagnosis (Assessment) *", font=font(11, "bold"), text_color=MUTED,
                     anchor="w").pack(fill="x", pady=(0, 5))
        self._diag_values = ["— Pilih diagnosis —"] + [f"{code} · {name}" for code, name in ICD_LIST]
        self.diag_cb = combo(diag_box, self._diag_values)
        self.diag_cb.pack(fill="x")
        if visit.diagnosis_code:
            for option in self._diag_values:
                if option.startswith(visit.diagnosis_code + " · "):
                    self.diag_cb.set(option)
                    break

        self.notes_tb = self._labelled_textbox(body, "P — Rencana & Terapi (Plan)", visit.notes, 64)

        buttons = ctk.CTkFrame(body, fg_color="transparent")
        buttons.pack(fill="x", pady=(2, 0))
        primary_button(buttons, "💾  Simpan Pemeriksaan", command=self._save, width=220).pack(side="left")
        ghost_button(buttons, "↺  Reset Form", command=lambda: self.reload(visit_id=self.visit.id),
                     width=130).pack(side="left", padx=(10, 0))

    def _labelled_textbox(self, parent, label, value, height):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        box.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(box, text=label, font=font(11, "bold"), text_color=MUTED, anchor="w").pack(
            fill="x", pady=(0, 5))
        widget = textbox(box, height=height)
        widget.pack(fill="x")
        if value:
            widget.insert("1.0", value)
        return widget

    # ---------------------------------------------------------------- kartu resep
    def _build_rx_card(self, area):
        card = Card(area)
        card.grid(row=0, column=1, sticky="nsew")
        body = card.body
        ctk.CTkLabel(body, text="💊  Resep Obat", font=font(15, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(body, text="Tambahkan obat yang diresepkan. Stok berkurang otomatis saat disimpan.",
                     font=font(11), text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 10))

        ctk.CTkLabel(body, text="Pilih Obat", font=font(11, "bold"), text_color=MUTED, anchor="w").pack(
            fill="x", pady=(0, 5))
        med_values = list(self._med_map.keys()) or ["Belum ada data obat"]
        self.med_cb = combo(body, med_values)
        self.med_cb.pack(fill="x")

        add_row = ctk.CTkFrame(body, fg_color="transparent")
        add_row.pack(fill="x", pady=(8, 0))
        self.qty_e = entry(add_row, "Qty", width=64, height=38)
        self.qty_e.pack(side="left")
        ghost_button(add_row, "＋ Tambah", command=self._add_item, width=98, height=38,
                     font=font(12, "bold")).pack(side="right")
        self.dosage_e = entry(add_row, "Aturan pakai, mis. 3x1 sesudah makan", height=38)
        self.dosage_e.pack(side="left", fill="x", expand=True, padx=(8, 8))
        self.dosage_e.bind("<Return>", lambda event: self._add_item())

        self.rx_err = ctk.CTkLabel(body, text="", font=font(11, "bold"), text_color=DANGER, anchor="w", height=16)
        self.rx_err.pack(fill="x", pady=(4, 0))

        self.rx_box = ctk.CTkFrame(body, fg_color="transparent")
        self.rx_box.pack(fill="x", pady=(4, 0))
        ctk.CTkFrame(body, height=1, fg_color=BORDER).pack(fill="x", pady=(8, 8))
        total_row = ctk.CTkFrame(body, fg_color="transparent")
        total_row.pack(fill="x")
        ctk.CTkLabel(total_row, text="Estimasi biaya obat", font=font(12, "bold"), text_color=TEXT).pack(side="left")
        self.rx_total_lbl = ctk.CTkLabel(total_row, text=rupiah(0), font=font(16, "bold"), text_color=PRIMARY)
        self.rx_total_lbl.pack(side="right")
        self._render_rx()

    def _set_rx_error(self, message):
        self.rx_err.configure(text=message)

    def _add_item(self):
        med = self._med_map.get(self.med_cb.get())
        if med is None:
            self._set_rx_error("Pilih obat terlebih dahulu.")
            return
        try:
            qty = int(float(self.qty_e.get().strip().replace(".", "").replace(",", ".")))
        except ValueError:
            self._set_rx_error("Jumlah obat harus berupa angka bulat.")
            return
        if qty <= 0:
            self._set_rx_error("Jumlah obat harus lebih dari 0.")
            return
        dosage = self.dosage_e.get().strip() or "-"
        used = sum(item["qty"] for item in self._items if item["medicine_id"] == med.id)
        available = med.stock + self._original_qty.get(med.id, 0)
        if used + qty > available:
            self._set_rx_error(f"Stok {short_name(med.name, 24)} tidak cukup. Tersedia {available} {med.unit}.")
            return
        for item in self._items:
            if item["medicine_id"] == med.id:
                item["qty"] += qty
                if dosage != "-":
                    item["dosage"] = dosage
                break
        else:
            self._items.append({"medicine_id": med.id, "name": med.name, "unit": med.unit,
                                "price": med.price, "qty": qty, "dosage": dosage})
        self._set_rx_error("")
        self.qty_e.delete(0, "end")
        self.dosage_e.delete(0, "end")
        self._render_rx()

    def _remove_item(self, index):
        if 0 <= index < len(self._items):
            self._items.pop(index)
            self._set_rx_error("")
            self._render_rx()

    def _render_rx(self):
        for child in self.rx_box.winfo_children():
            child.destroy()
        if not self._items:
            ctk.CTkLabel(self.rx_box, text="Belum ada obat dalam resep (opsional).", font=font(11),
                         text_color=MUTED, anchor="w").pack(fill="x", pady=4)
        total = 0
        for index, item in enumerate(self._items):
            subtotal = item["price"] * item["qty"]
            total += subtotal
            row = ctk.CTkFrame(self.rx_box, fg_color=SOFT_2, corner_radius=10)
            row.pack(fill="x", pady=3)
            ctk.CTkButton(row, text="✕", width=30, height=28, corner_radius=8, font=font(11, "bold"),
                          fg_color=DANGER_BG, hover_color=DANGER_HOVER, text_color=DANGER,
                          command=lambda i=index: self._remove_item(i)).pack(side="right", padx=(0, 8))
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=(10, 6), pady=6)
            ctk.CTkLabel(info, text=f"{short_name(item['name'], 26)}  ·  {item['qty']} {item['unit']}",
                         font=font(12, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
            ctk.CTkLabel(info, text=f"{item['dosage']}  ·  {rupiah(subtotal)}", font=font(11), text_color=MUTED,
                         anchor="w").pack(fill="x")
        self.rx_total_lbl.configure(text=rupiah(total))

    # ---------------------------------------------------------------- simpan
    def _save(self):
        choice = self.diag_cb.get()
        if choice.startswith("—") or " · " not in choice:
            show_error(self.app, "Diagnosis Belum Dipilih",
                       "Silakan pilih diagnosis (Assessment) terlebih dahulu sebelum menyimpan pemeriksaan.")
            return
        code, name = choice.split(" · ", 1)
        data = {
            "blood_pressure": self.bp_e.get().strip(), "temperature": self.temp_e.get().strip(),
            "pulse": self.pulse_e.get().strip(), "weight": self.weight_e.get().strip(),
            "height": self.height_e.get().strip(),
            "complaint": self.complaint_tb.get("1.0", "end").strip(),
            "objective": self.objective_tb.get("1.0", "end").strip(),
            "diagnosis_code": code, "diagnosis_name": name,
            "notes": self.notes_tb.get("1.0", "end").strip(),
        }
        items = [{"medicine_id": i["medicine_id"], "qty": i["qty"], "dosage": i["dosage"]} for i in self._items]
        try:
            self.svc.visits.save_examination(self.visit.id, data, items)
        except ServiceError as exc:
            show_error(self.app, "Pemeriksaan Gagal Disimpan", str(exc))
            return
        self.toast(f"Pemeriksaan {short_name(self.visit.patient_name, 24)} tersimpan. Status: menunggu pembayaran.")
        self.app.navigate("pendaftaran" if self.app.can_access("pendaftaran") else "pemeriksaan")

    # ---------------------------------------------------------------- ringkasan (read-only)
    def _build_summary(self, visit):
        card = Card(self.body)
        card.grid(row=2, column=0, sticky="ew")
        body = card.body

        header = ctk.CTkFrame(body, fg_color="transparent")
        header.pack(fill="x")
        ctk.CTkLabel(header, text="📋  Ringkasan Rekam Medis", font=font(15, "bold"), text_color=TEXT).pack(
            side="left")
        sb = status_badge(visit.status)
        make_badge(header, sb[1], sb[2], sb[3]).pack(side="right")
        ctk.CTkLabel(body, text=f"{visit.poli} · {visit.doctor_name} · {tanggal_singkat(visit.visit_date)} "
                                f"pukul {visit.visit_time}", font=font(11), text_color=MUTED,
                     anchor="w").pack(fill="x", pady=(2, 12))
        ctk.CTkLabel(body, text="Kunjungan ini sudah selesai atau dibatalkan sehingga catatan bersifat read-only.",
                     font=font(11), text_color=MUTED, anchor="w").pack(fill="x", pady=(0, 12))

        vitals = ctk.CTkFrame(body, fg_color=SOFT_2, corner_radius=12)
        vitals.pack(fill="x", pady=(0, 12))
        items = [("Tekanan Darah", visit.blood_pressure or "-"), ("Suhu", (visit.temperature or "-") + (" °C" if visit.temperature else "")),
                 ("Nadi", (visit.pulse or "-") + (" /mnt" if visit.pulse else "")),
                 ("Berat", (visit.weight or "-") + (" kg" if visit.weight else "")),
                 ("Tinggi", (visit.height or "-") + (" cm" if visit.height else ""))]
        for col, (label, value) in enumerate(items):
            vitals.grid_columnconfigure(col, weight=1, uniform="sv")
            cell = ctk.CTkFrame(vitals, fg_color="transparent")
            cell.grid(row=0, column=col, sticky="w", padx=14, pady=10)
            ctk.CTkLabel(cell, text=label.upper(), font=font(10, "bold"), text_color=MUTED, anchor="w").pack(fill="x")
            ctk.CTkLabel(cell, text=value, font=font(13, "bold"), text_color=TEXT, anchor="w").pack(fill="x")

        texts = ctk.CTkFrame(body, fg_color="transparent")
        texts.pack(fill="x", pady=(0, 12))
        texts.grid_columnconfigure(0, weight=1, uniform="txt")
        texts.grid_columnconfigure(1, weight=1, uniform="txt")
        for col, (label, value) in enumerate((("S — Keluhan Utama", visit.complaint), ("O — Pemeriksaan Fisik", visit.objective))):
            cell = ctk.CTkFrame(texts, fg_color="transparent")
            cell.grid(row=0, column=col, sticky="nw", padx=(0, 12) if col == 0 else (12, 0))
            ctk.CTkLabel(cell, text=label, font=font(11, "bold"), text_color=MUTED, anchor="w").pack(fill="x", pady=(0, 4))
            wrapped_label(cell, value or "-", width=330, size=12, color=TEXT, bg=CARD).pack(fill="x")

        ctk.CTkLabel(body, text="A — Diagnosis (Assessment)", font=font(11, "bold"), text_color=MUTED,
                     anchor="w").pack(fill="x", pady=(0, 4))
        diag = ctk.CTkFrame(body, fg_color="transparent")
        diag.pack(fill="x", pady=(0, 12))
        if visit.diagnosis_code:
            make_badge(diag, visit.diagnosis_code, PRIMARY, SOFT).pack(side="left", padx=(0, 8))
            ctk.CTkLabel(diag, text=visit.diagnosis_name or "-", font=font(13, "bold"), text_color=TEXT).pack(side="left")
        else:
            ctk.CTkLabel(diag, text="-", font=font(12), text_color=MUTED).pack(side="left")

        ctk.CTkLabel(body, text="P — Rencana & Terapi (Plan)", font=font(11, "bold"), text_color=MUTED,
                     anchor="w").pack(fill="x", pady=(0, 4))
        wrapped_label(body, visit.notes or "-", width=640, size=12, color=TEXT, bg=CARD).pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(body, text="💊  Resep Obat", font=font(12, "bold"), text_color=TEXT, anchor="w").pack(
            fill="x", pady=(0, 8))
        table = DataTable(body, [("Obat", 3, "w"), ("Jumlah", 1, "w"), ("Aturan Pakai", 2, "w"), ("Subtotal", 0, "e")],
                          empty_text="Tidak ada resep obat pada kunjungan ini.")
        table.pack(fill="x")
        for rx in self.svc.visits.prescriptions_of(visit.id):
            table.add_row([("strong", rx.medicine_name), f"{rx.qty}", ("muted", rx.dosage), rupiah(rx.subtotal)])
