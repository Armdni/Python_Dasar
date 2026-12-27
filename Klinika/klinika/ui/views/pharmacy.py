"""Halaman Farmasi & Stok Obat: ringkasan persediaan, daftar obat, stok masuk, dan peringatan."""
from datetime import date

import customtkinter as ctk

from ...config import MEDICINE_CATEGORIES, MEDICINE_UNITS, parse_date, parse_int, rupiah, short_name, tanggal_singkat
from ...core.errors import ServiceError
from ..theme import (
    CARD, DANGER, DANGER_BG, MUTED, PRIMARY, SOFT, SUCCESS, SUCCESS_BG, TEXT, WARNING, WARNING_BG, font,
)
from ..widgets import (
    BaseView, Card, DataTable, FormDialog, StatCard, ask_confirm, combo, entry, field_box, primary_button,
    show_error, wrapped_label,
)


class PharmacyView(BaseView):
    page_key = "farmasi"

    def build(self, **kwargs):
        summary = self.svc.pharmacy.summary()

        # ------------------------------------------------------------ kartu statistik
        stats_row = ctk.CTkFrame(self.body, fg_color="transparent")
        stats_row.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        cards = [
            dict(icon="💊", icon_fg=PRIMARY, icon_bg=SOFT, title="Total Item Obat", value=str(summary["total"]),
                 caption="Jenis obat terdaftar"),
            dict(icon="⚠️", icon_fg=WARNING, icon_bg=WARNING_BG, title="Stok Menipis", value=str(summary["low"]),
                 caption="Mencapai batas minimum"),
            dict(icon="⏰", icon_fg=DANGER, icon_bg=DANGER_BG, title="Kedaluwarsa / Segera",
                 value=str(summary["expiring"]), caption="Dalam 60 hari atau sudah lewat"),
            dict(icon="💰", icon_fg=SUCCESS, icon_bg=SUCCESS_BG, title="Nilai Persediaan",
                 value=rupiah(summary["value"]), caption="Harga jual × stok saat ini"),
        ]
        for i, opts in enumerate(cards):
            stats_row.grid_columnconfigure(i, weight=1, uniform="stat")
            StatCard(stats_row, **opts).grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 12, 0))

        # ------------------------------------------------------------ toolbar
        toolbar = ctk.CTkFrame(self.body, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        toolbar.grid_columnconfigure(0, weight=1)
        self.search_entry = entry(toolbar, "🔍  Cari nama obat, kode, atau kategori...", width=400)
        self.search_entry.grid(row=0, column=0, sticky="w")
        self.search_entry.bind("<KeyRelease>", lambda event: self._load())
        primary_button(toolbar, "＋  Obat Baru", command=self._add, width=160).grid(row=0, column=1, sticky="e")

        card = Card(self.body)
        card.grid(row=2, column=0, sticky="ew")
        self.table = DataTable(
            card.body,
            [("Kode", 0, "w"), ("Nama Obat", 3, "w"), ("Kategori", 2, "w"), ("Harga", 0, "e"),
             ("Stok", 0, "w"), ("Kedaluwarsa", 0, "w")],
            empty_text="Tidak ada obat yang cocok dengan pencarian.", has_actions=True,
        )
        self.table.pack(fill="x")
        self._load()

    # ---------------------------------------------------------------- tabel
    def _load(self):
        self.table.clear()
        today = date.today()
        for med in self.svc.pharmacy.list(self.search_entry.get().strip()):
            self.table.add_row(
                [
                    ("badge", med.code, PRIMARY, SOFT),
                    ("strong", short_name(med.name, 24)),
                    ("muted", med.category),
                    rupiah(med.price),
                    self._stock_cell(med),
                    self._expiry_cell(med, today),
                ],
                actions=[
                    ("+ Stok", "success", lambda m=med: self._add_stock(m)),
                    ("Edit", "primary", lambda m=med: self._open_form(m)),
                    ("Hapus", "danger", lambda m=med: self._delete(m)),
                ],
            )

    @staticmethod
    def _stock_cell(med):
        if med.stock <= 0:
            return ("badge", f"0 {med.unit} · Habis", DANGER, DANGER_BG)
        if med.stock <= med.min_stock:
            return ("badge", f"{med.stock} {med.unit} · Menipis", WARNING, WARNING_BG)
        return ("badge", f"{med.stock} {med.unit}", SUCCESS, SUCCESS_BG)

    @staticmethod
    def _expiry_cell(med, today):
        expiry = parse_date(med.expiry_date)
        if expiry is None:
            return ("muted", "-")
        if expiry < today:
            return ("badge", f"Kedaluwarsa {tanggal_singkat(med.expiry_date)}", DANGER, DANGER_BG)
        days = (expiry - today).days
        if days <= 60:
            return ("badge", f"{tanggal_singkat(med.expiry_date)} · {days} hari lagi", WARNING, WARNING_BG)
        return ("muted", tanggal_singkat(med.expiry_date))

    # ---------------------------------------------------------------- tambah / edit
    def _add(self):
        self._open_form(None)

    def _open_form(self, med=None):
        editing = med is not None
        dialog = FormDialog(
            self.app,
            "Edit Data Obat" if editing else "Obat Baru",
            subtitle=(f"{med.code} · {med.name} — stok saat ini {med.stock} {med.unit}" if editing else
                      "Kode obat dikosongkan akan dibuat otomatis. Harga dalam Rupiah tanpa titik."),
            width=620, height=650, submit_text="Simpan Obat",
        )
        body = dialog.body

        name_box = field_box(body, "Nama Obat *", row=0, col=0, colspan=2)
        name_e = entry(name_box, "Contoh: Paracetamol 500 mg")
        name_e.grid(row=1, column=0, sticky="ew")

        code_box = field_box(body, "Kode Obat", row=1, col=0, padx=(0, 12))
        code_e = entry(code_box, "Otomatis, mis. OB-013")
        code_e.grid(row=1, column=0, sticky="ew")

        cat_box = field_box(body, "Kategori", row=1, col=1)
        cat_cb = combo(cat_box, MEDICINE_CATEGORIES)
        cat_cb.grid(row=1, column=0, sticky="ew")

        unit_box = field_box(body, "Satuan", row=2, col=0, padx=(0, 12))
        unit_cb = combo(unit_box, MEDICINE_UNITS)
        unit_cb.grid(row=1, column=0, sticky="ew")

        price_box = field_box(body, "Harga Jual (Rp)", row=2, col=1)
        price_e = entry(price_box, "Contoh: 1500")
        price_e.grid(row=1, column=0, sticky="ew")

        stock_box = field_box(body, "Stok Saat Ini", row=3, col=0, padx=(0, 12))
        stock_e = entry(stock_box, "0")
        stock_e.grid(row=1, column=0, sticky="ew")

        min_box = field_box(body, "Stok Minimum", row=3, col=1)
        min_e = entry(min_box, "10")
        min_e.grid(row=1, column=0, sticky="ew")

        exp_box = field_box(body, "Tanggal Kedaluwarsa", row=4, col=0, colspan=2)
        exp_e = entry(exp_box, "YYYY-MM-DD, mis. 2027-12-31")
        exp_e.grid(row=1, column=0, sticky="ew")

        if editing:
            name_e.insert(0, med.name)
            code_e.insert(0, med.code)
            cat_cb.set(med.category if med.category in MEDICINE_CATEGORIES else MEDICINE_CATEGORIES[0])
            unit_cb.set(med.unit if med.unit in MEDICINE_UNITS else MEDICINE_UNITS[0])
            price_e.insert(0, str(med.price))
            stock_e.insert(0, str(med.stock))
            min_e.insert(0, str(med.min_stock))
            exp_e.insert(0, med.expiry_date)
        else:
            stock_e.insert(0, "0")
            min_e.insert(0, "10")

        def save():
            try:
                price = parse_int(price_e.get())
                stock = parse_int(stock_e.get())
                min_stock = parse_int(min_e.get())
            except ValueError:
                dialog.set_error("Harga, stok, dan stok minimum harus berupa angka yang valid.")
                return
            data = {
                "code": code_e.get(), "name": name_e.get(), "category": cat_cb.get(), "unit": unit_cb.get(),
                "price": price, "stock": stock, "min_stock": min_stock, "expiry_date": exp_e.get(),
            }
            try:
                self.svc.pharmacy.save(data, med.id if editing else None)
            except ServiceError as exc:
                dialog.set_error(str(exc))
                return
            dialog.close()
            self.toast(f"Obat {data['name'].strip()} berhasil {'diperbarui' if editing else 'ditambahkan'}.")
            self.refresh()

        dialog._on_submit = save
        dialog.show_dialog(focus=name_e)

    # ---------------------------------------------------------------- stok masuk
    def _add_stock(self, med):
        dialog = FormDialog(
            self.app, "Tambah Stok Obat",
            subtitle=f"{med.name} ({med.code}) · stok saat ini {med.stock} {med.unit}",
            width=480, height=430, submit_text="Tambah Stok",
        )
        box = field_box(dialog.body, "Jumlah Masuk *", row=0, col=0, colspan=2, padx=(0, 0))
        qty_e = entry(box, "Contoh: 50")
        qty_e.grid(row=1, column=0, sticky="ew")
        wrapped_label(dialog.body, f"Stok setelah penambahan menjadi {med.stock} + jumlah masuk. Gunakan tombol "
                                   f"Edit bila perlu mengoreksi jumlah stok.", width=380, size=11, color=MUTED,
                      bg=CARD).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))

        def save():
            try:
                qty = parse_int(qty_e.get())
            except ValueError:
                dialog.set_error("Jumlah stok harus berupa angka bulat.")
                return
            try:
                self.svc.pharmacy.add_stock(med.id, qty)
            except ServiceError as exc:
                dialog.set_error(str(exc))
                return
            dialog.close()
            self.toast(f"Stok {short_name(med.name, 24)} bertambah {qty} {med.unit}.")
            self.refresh()

        dialog._on_submit = save
        dialog.show_dialog(focus=qty_e)

    # ---------------------------------------------------------------- hapus
    def _delete(self, med):
        confirmed = ask_confirm(
            self.app, "Hapus Data Obat",
            f"Obat {med.name} ({med.code}) akan dihapus dari master farmasi. Lanjutkan?",
            confirm_text="Ya, hapus", danger=True,
        )
        if not confirmed:
            return
        try:
            self.svc.pharmacy.delete(med.id)
        except ServiceError as exc:
            show_error(self.app, "Tidak Dapat Menghapus", str(exc))
            return
        self.toast(f"Obat {med.name} telah dihapus.", "info")
        self.refresh()
