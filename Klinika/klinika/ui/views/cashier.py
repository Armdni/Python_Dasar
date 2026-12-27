"""Halaman Kasir & Pembayaran: daftar tagihan menunggu, rincian tagihan, proses bayar, riwayat hari ini."""
import customtkinter as ctk

from ...config import parse_int, rupiah, short_name
from ...core.errors import ServiceError
from ...core.models import initials_of
from ..theme import BORDER, CARD, DANGER, MUTED, PRIMARY, SOFT, SOFT_2, SUCCESS, SUCCESS_BG, TEXT, font, method_badge
from ..widgets import (
    BaseView, Card, DataTable, avatar, combo, entry, field_box, make_badge, primary_button, show_info,
)

METHOD_NOTES = {
    "Tunai": "Tunai — masukkan uang diterima, kembalian dihitung otomatis.",
    "QRIS": "QRIS — pasien membayar penuh, konfirmasi setelah notifikasi berhasil.",
    "Kartu Debit": "Kartu Debit — gesek kartu pasien, pembayaran dianggap berhasil.",
    "BPJS / Asuransi": "Ditanggung BPJS / asuransi — pasien tidak dikenakan biaya.",
}


class CashierView(BaseView):
    page_key = "kasir"

    def build(self, visit_id=None, **kwargs):
        self._pending = self.svc.billing.pending_visits()
        self._bill = None
        self.selected_id = None
        if visit_id is not None:
            self.selected_id = visit_id
        elif self._pending:
            self.selected_id = self._pending[0].id

        area = ctk.CTkFrame(self.body, fg_color="transparent")
        area.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        area.grid_columnconfigure(0, weight=2, uniform="cash")
        area.grid_columnconfigure(1, weight=3, uniform="cash")

        left = Card(area)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self._build_pending(left.body)

        right = Card(area)
        right.grid(row=0, column=1, sticky="nsew")
        self._build_bill(right.body)

        history = Card(self.body)
        history.grid(row=1, column=0, sticky="ew")
        self._build_history(history.body)

    # ---------------------------------------------------------------- daftar tagihan
    def _build_pending(self, body):
        header = ctk.CTkFrame(body, fg_color="transparent")
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Menunggu Pembayaran", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        make_badge(header, str(len(self._pending)), PRIMARY, SOFT).pack(side="right")
        ctk.CTkLabel(body, text="Kunjungan berstatus Farmasi — obat sudah disiapkan.", font=font(11),
                     text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 10))

        rows = list(self._pending)
        if self.selected_id is not None and all(v.id != self.selected_id for v in rows):
            selected_visit = self.svc.visits.get(self.selected_id)
            if selected_visit is not None:
                rows.insert(0, selected_visit)

        if not rows:
            box = ctk.CTkFrame(body, fg_color=SOFT_2, corner_radius=12)
            box.pack(fill="x")
            ctk.CTkLabel(box, text="✅", font=font(24)).pack(pady=(18, 2))
            ctk.CTkLabel(box, text="Tidak ada tagihan yang menunggu", font=font(12, "bold"),
                         text_color=TEXT).pack()
            ctk.CTkLabel(box, text="Tagihan muncul setelah dokter menyimpan pemeriksaan.", font=font(11),
                         text_color=MUTED).pack(pady=(2, 18))
            return

        for visit in rows:
            bill = self.svc.billing.get_bill(visit.id)
            selected = visit.id == self.selected_id
            row = ctk.CTkFrame(body, fg_color=SOFT if selected else SOFT_2, corner_radius=12, border_width=1,
                               border_color=PRIMARY if selected else BORDER)
            row.pack(fill="x", pady=4)
            top = ctk.CTkFrame(row, fg_color="transparent")
            top.pack(fill="x", padx=10, pady=(8, 3))
            make_badge(top, visit.queue_number, PRIMARY, SOFT).pack(side="left", padx=(0, 6))
            ctk.CTkLabel(top, text=short_name(visit.patient_name, 18), font=font(12, "bold"), text_color=TEXT,
                         anchor="w").pack(side="left")
            ctk.CTkLabel(top, text=rupiah(bill["subtotal"] if bill else 0), font=font(12, "bold"), text_color=TEXT,
                         anchor="e").pack(side="right")

            foot = ctk.CTkFrame(row, fg_color="transparent")
            foot.pack(fill="x", padx=10, pady=(0, 8))
            ctk.CTkLabel(foot, text=f"{visit.poli} · {short_name(visit.doctor_name, 14)}", font=font(11),
                         text_color=MUTED, anchor="w").pack(side="left")
            if selected:
                make_badge(foot, "Dipilih ✓", SUCCESS, SUCCESS_BG).pack(side="right")
            else:
                ctk.CTkButton(foot, text="Pilih", command=lambda vid=visit.id: self.app.navigate("kasir", visit_id=vid),
                              height=28, width=64, corner_radius=8, font=font(11, "bold"), fg_color=CARD,
                              hover_color=SOFT, text_color=PRIMARY, border_width=1,
                              border_color=BORDER).pack(side="right")

    # ---------------------------------------------------------------- rincian tagihan
    def _build_bill(self, body):
        ctk.CTkLabel(body, text="Rincian Tagihan", font=font(15, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(body, text="Periksa rincian biaya lalu proses pembayaran pasien.", font=font(11),
                     text_color=MUTED, anchor="w").pack(fill="x", pady=(2, 0))

        if self.selected_id is None:
            self._notice_box(body, "💳", "Belum ada tagihan yang dipilih",
                             "Pilih salah satu tagihan di daftar sebelah kiri untuk melihat rinciannya.")
            return
        bill = self.svc.billing.get_bill(self.selected_id)
        if bill is None:
            self._notice_box(body, "🔎", "Kunjungan tidak ditemukan",
                             "Data kunjungan yang dipilih tidak tersedia. Silakan pilih tagihan lain.")
            return
        self._bill = bill
        visit = bill["visit"]
        if bill["payment"] is not None:
            self._build_paid(body, bill)
        elif visit.status != "Farmasi":
            self._notice_box(
                body, "⏳", f"Kunjungan {visit.queue_number} belum siap dibayar",
                f"Status saat ini: {visit.status}. Tagihan dapat diproses setelah dokter menyimpan pemeriksaan.",
            )
        else:
            self._build_form(body, bill)

    def _notice_box(self, body, icon, title, message):
        box = ctk.CTkFrame(body, fg_color=SOFT_2, corner_radius=12)
        box.pack(fill="x", pady=(12, 0))
        ctk.CTkLabel(box, text=icon, font=font(26)).pack(pady=(18, 4))
        ctk.CTkLabel(box, text=title, font=font(13, "bold"), text_color=TEXT).pack()
        ctk.CTkLabel(box, text=message, font=font(11), text_color=MUTED, wraplength=420).pack(pady=(3, 18))

    def _build_form(self, body, bill):
        visit = bill["visit"]

        strip = ctk.CTkFrame(body, fg_color=SOFT_2, corner_radius=12)
        strip.pack(fill="x", pady=(12, 10))
        avatar(strip, initials_of(visit.patient_name), size=40, bg=CARD, fg=PRIMARY, font_size=13).pack(
            side="left", padx=(10, 10), pady=8)
        info = ctk.CTkFrame(strip, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, pady=8)
        ctk.CTkLabel(info, text=visit.patient_name, font=font(13, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(info, text=f"RM {visit.rm_number} · Antrean {visit.queue_number} · {visit.poli} · "
                                f"{visit.doctor_name}", font=font(11), text_color=MUTED, anchor="w").pack(fill="x")

        lines = ctk.CTkFrame(body, fg_color="transparent")
        lines.pack(fill="x")

        def add_line(label, value, bold=False, color=TEXT, pady=3):
            row = ctk.CTkFrame(lines, fg_color="transparent")
            row.pack(fill="x", pady=pady)
            weight = "bold" if bold else "normal"
            ctk.CTkLabel(row, text=label, font=font(12, weight), text_color=color, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=value, font=font(12, weight), text_color=color, anchor="e").pack(side="right")

        add_line(f"Konsultasi {visit.poli}", rupiah(bill["fee"]))
        for item in bill["items"]:
            add_line(f"{short_name(item.medicine_name, 26)}  ({item.qty} × {rupiah(item.price)})",
                     rupiah(item.subtotal))
            if item.dosage and item.dosage != "-":
                ctk.CTkLabel(lines, text=f"Aturan pakai: {item.dosage}", font=font(11), text_color=MUTED,
                             anchor="w").pack(fill="x")
        if not bill["items"]:
            add_line("Obat / resep", rupiah(0))
        ctk.CTkFrame(lines, height=1, fg_color=BORDER).pack(fill="x", pady=(8, 6))
        add_line("Subtotal", rupiah(bill["subtotal"]), bold=True)

        fields = ctk.CTkFrame(body, fg_color="transparent")
        fields.pack(fill="x", pady=(10, 0))
        fields.grid_columnconfigure(0, weight=1, uniform="pay")
        fields.grid_columnconfigure(1, weight=1, uniform="pay")

        disc_box = field_box(fields, "Diskon (Rp)", row=0, col=0, padx=(0, 10), pady=(0, 8))
        self.discount_e = entry(disc_box, "0")
        self.discount_e.grid(row=1, column=0, sticky="ew")
        self.discount_e.bind("<KeyRelease>", self._recalc)

        method_box = field_box(fields, "Metode Pembayaran", row=0, col=1, padx=(0, 0), pady=(0, 8))
        self.method_cb = combo(method_box, self.svc.payment_methods, command=self._on_method)
        self.method_cb.grid(row=1, column=0, sticky="ew")

        self.method_note_lbl = ctk.CTkLabel(body, text="", font=font(11), text_color=MUTED, anchor="w")
        self.method_note_lbl.pack(fill="x", pady=(0, 8))

        cash_head = ctk.CTkFrame(body, fg_color="transparent")
        cash_head.pack(fill="x", pady=(0, 5))
        ctk.CTkLabel(cash_head, text="Uang Diterima (Rp)", font=font(11, "bold"), text_color=MUTED).pack(side="left")
        self._quick_btns = []
        quick_frame = ctk.CTkFrame(cash_head, fg_color="transparent")
        quick_frame.pack(side="right")
        for text, value in (("Uang Pas", None), ("50 rb", 50000), ("100 rb", 100000), ("200 rb", 200000)):
            btn = ctk.CTkButton(quick_frame, text=text, height=24, width=len(text) * 7 + 20, corner_radius=7,
                                font=font(10, "bold"), fg_color=SOFT, hover_color="#D6E5FF", text_color=PRIMARY,
                                command=lambda v=value: self._quick_cash(v))
            btn.pack(side="left", padx=(6, 0))
            self._quick_btns.append(btn)
        self.cash_e = entry(body, "Contoh: 100000")
        self.cash_e.pack(fill="x")
        self.cash_e.bind("<KeyRelease>", self._recalc)

        total_box = ctk.CTkFrame(body, fg_color=PRIMARY, corner_radius=14)
        total_box.pack(fill="x", pady=(12, 8))
        left = ctk.CTkFrame(total_box, fg_color="transparent")
        left.pack(side="left", padx=16, pady=10)
        ctk.CTkLabel(left, text="TOTAL TAGIHAN", font=font(10, "bold"), text_color="#CFE0FF", anchor="w").pack(fill="x")
        self.total_lbl = ctk.CTkLabel(left, text=rupiah(0), font=font(22, "bold"), text_color="#FFFFFF", anchor="w")
        self.total_lbl.pack(fill="x")
        right = ctk.CTkFrame(total_box, fg_color="transparent")
        right.pack(side="right", padx=16, pady=10)
        self.change_lbl = ctk.CTkLabel(right, text="", font=font(12, "bold"), text_color="#FFFFFF", anchor="e")
        self.change_lbl.pack(anchor="e")

        self.pay_err = ctk.CTkLabel(body, text="", font=font(11, "bold"), text_color=DANGER, anchor="w", height=16)
        self.pay_err.pack(fill="x")
        primary_button(body, "💳  Proses Pembayaran", command=self._pay, height=46, corner_radius=12,
                       font=font(14, "bold")).pack(fill="x", pady=(2, 0))

        self.method_cb.set("Tunai")
        self._on_method("Tunai")

    def _on_method(self, choice=None):
        method = choice or self.method_cb.get()
        is_cash = method == "Tunai"
        if not is_cash:
            self.cash_e.configure(state="normal")
            self.cash_e.delete(0, "end")
        self.cash_e.configure(state="normal" if is_cash else "disabled",
                              placeholder_text="Contoh: 100000" if is_cash else "Otomatis")
        for btn in self._quick_btns:
            btn.configure(state="normal" if is_cash else "disabled")
        self._recalc()

    def _payable(self):
        method = self.method_cb.get()
        subtotal = self._bill["subtotal"]
        try:
            discount = max(parse_int(self.discount_e.get()), 0)
        except ValueError:
            discount = 0
        discount = min(discount, subtotal)
        if method == "BPJS / Asuransi":
            return discount, 0
        return discount, subtotal - discount

    def _quick_cash(self, value):
        if self._bill is None:
            return
        _, payable = self._payable()
        amount = payable if value is None else value
        self.cash_e.delete(0, "end")
        self.cash_e.insert(0, str(int(amount)))
        self._recalc()

    def _recalc(self, event=None):
        if self._bill is None or not hasattr(self, "total_lbl"):
            return
        method = self.method_cb.get()
        _, payable = self._payable()
        self.total_lbl.configure(text=rupiah(payable))
        self.method_note_lbl.configure(text=METHOD_NOTES.get(method, ""))
        if method == "Tunai":
            raw = self.cash_e.get().strip()
            if not raw:
                self.change_lbl.configure(text="Masukkan uang diterima")
                return
            try:
                cash = parse_int(raw)
            except ValueError:
                self.change_lbl.configure(text="Uang tidak valid")
                return
            if cash >= payable:
                self.change_lbl.configure(text=f"Kembalian: {rupiah(cash - payable)}")
            else:
                self.change_lbl.configure(text=f"Kurang: {rupiah(payable - cash)}")
        elif method == "BPJS / Asuransi":
            self.change_lbl.configure(text="Ditanggung penuh ✓")
        else:
            self.change_lbl.configure(text="Pembayaran pasien penuh")

    def _pay(self):
        if self._bill is None:
            return
        visit = self._bill["visit"]
        method = self.method_cb.get()
        try:
            discount = max(parse_int(self.discount_e.get()), 0)
        except ValueError:
            self.pay_err.configure(text="Diskon harus berupa angka yang valid.")
            return
        discount = min(discount, self._bill["subtotal"])
        cash = 0
        if method == "Tunai":
            raw = self.cash_e.get().strip()
            if not raw:
                self.pay_err.configure(text="Isi uang diterima terlebih dahulu.")
                return
            try:
                cash = parse_int(raw)
            except ValueError:
                self.pay_err.configure(text="Uang diterima harus berupa angka yang valid.")
                return
        try:
            payment, note = self.svc.billing.pay(visit.id, method, discount, cash, self.app.user.id)
        except ServiceError as exc:
            self.pay_err.configure(text=str(exc))
            return
        lines = [
            f"No. Invoice    : {payment.invoice_no}",
            f"Pasien         : {payment.patient_name}",
            f"Metode         : {payment.method}",
            f"Konsultasi     : {rupiah(payment.consultation_fee)}",
            f"Obat           : {rupiah(payment.medicine_total)}",
            f"Diskon         : {rupiah(payment.discount)}",
            f"Total Dibayar  : {rupiah(payment.total)}",
        ]
        if payment.method == "Tunai":
            lines.append(f"Uang Diterima  : {rupiah(payment.cash_received)}")
            lines.append(f"Kembalian      : {rupiah(payment.change_amount)}")
        lines.append("")
        lines.append(note)
        show_info(self.app, "Pembayaran Berhasil", "\n".join(lines), kind="success", icon="✓", preformatted=True)
        self.toast(f"Pembayaran {payment.invoice_no} berhasil diproses.")
        self.refresh()

    # ---------------------------------------------------------------- sudah dibayar
    def _build_paid(self, body, bill):
        payment = bill["payment"]
        box = ctk.CTkFrame(body, fg_color=SOFT_2, corner_radius=12)
        box.pack(fill="x", pady=(12, 0))
        top = ctk.CTkFrame(box, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(12, 8))
        ctk.CTkLabel(top, text="✅  Tagihan ini sudah dibayar", font=font(13, "bold"), text_color=SUCCESS,
                     anchor="w").pack(side="left")
        make_badge(top, payment.status, SUCCESS, SUCCESS_BG).pack(side="right")

        def add_line(label, value, bold=False):
            row = ctk.CTkFrame(box, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=3)
            weight = "bold" if bold else "normal"
            ctk.CTkLabel(row, text=label, font=font(12, weight), text_color=MUTED, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=value, font=font(12, weight), text_color=TEXT, anchor="e").pack(side="right")

        add_line("No. Invoice", payment.invoice_no)
        add_line("Metode", payment.method)
        add_line("Waktu bayar", payment.paid_at)
        if payment.discount:
            add_line("Diskon", rupiah(payment.discount))
        add_line("Total dibayar", rupiah(payment.total), bold=True)
        if payment.method == "Tunai":
            add_line("Uang diterima", rupiah(payment.cash_received))
            add_line("Kembalian", rupiah(payment.change_amount))
        ctk.CTkFrame(box, fg_color="transparent", height=8).pack()

    # ---------------------------------------------------------------- riwayat hari ini
    def _build_history(self, body):
        header = ctk.CTkFrame(body, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(header, text="Transaksi Hari Ini", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        payments = self.svc.billing.payments_today()
        make_badge(header, str(len(payments)), PRIMARY, SOFT).pack(side="right")

        table = DataTable(
            body,
            [("No. Invoice", 2, "w"), ("Waktu", 0, "w"), ("Pasien", 3, "w"), ("Metode", 0, "w"),
             ("Total", 0, "e"), ("Status", 0, "e")],
            empty_text="Belum ada transaksi pembayaran hari ini.",
        )
        table.pack(fill="x")
        for payment in payments:
            time_part = payment.paid_at[11:16] if len(payment.paid_at) >= 16 else payment.paid_at
            table.add_row([
                ("strong", payment.invoice_no),
                ("muted", time_part),
                short_name(payment.patient_name, 24),
                method_badge(payment.method),
                rupiah(payment.total),
                ("badge", payment.status, SUCCESS, SUCCESS_BG),
            ])
