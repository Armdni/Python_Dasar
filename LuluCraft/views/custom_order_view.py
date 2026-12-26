"""Halaman Manajemen Pesanan Custom / Pre-Order (PO) LuluCraft."""
from __future__ import annotations

from datetime import datetime, timedelta
from tkinter import messagebox, simpledialog
from typing import Callable, Optional

import customtkinter as ctk

from config.theme import Theme, font_sans, font_serif
from models.order import PesananCustom, STATUS_PO_LIST
from models.product import KATEGORI_LIST
from models.user import Pengguna
from services.order_service import OrderService
from utils.formatters import days_until, format_rupiah, parse_float, parse_int, short_date_id
from views.components import (
    Card,
    Debouncer,
    PillBadge,
    SectionHeader,
    SmoothScrollFrame,
    danger_button,
    make_modal,
    olive_button,
    outline_button,
    primary_button,
    styled_entry,
    styled_option_menu,
)

STATUS_COLORS = {
    "Antrean": (Theme.INFO_BG, Theme.INFO),
    "Proses Pembuatan": (Theme.WARNING_BG, Theme.WARNING),
    "Finishing & Packing": (Theme.TERRACOTTA_SOFT, Theme.TERRACOTTA),
    "Siap Kirim": (Theme.OLIVE_SOFT, Theme.OLIVE),
    "Selesai": (Theme.SUCCESS_BG, Theme.SUCCESS),
}


class CustomOrderView(ctk.CTkFrame):
    """Pengelolaan pesanan custom (warna, inisial, aroma, ukuran), DP, dan status produksi."""

    def __init__(
        self,
        master,
        order_service: OrderService,
        user: Pengguna,
        on_data_changed: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, fg_color=Theme.BG_CREAM, corner_radius=0)
        self._orders = order_service
        self._user = user
        self._on_changed = on_data_changed
        self._status_filter = "Aktif"
        self._search_debouncer = Debouncer(self, delay_ms=160)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        SectionHeader(
            self,
            title="Pesanan Custom & Pre-Order (PO)",
            subtitle="Pantau catatan kustomisasi, pembayaran DP/pelunasan, deadline, dan tahapan produksi",
            action_text="+ Tambah PO Custom",
            action_cmd=self._open_add_modal,
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(14, 8))

        self._build_filter_bar()

        self.scroll = SmoothScrollFrame(self, fg_color=Theme.BG_CREAM)
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=18, pady=(4, 12))
        self.scroll.grid_columnconfigure(0, weight=1)

        self.refresh()

    def refresh_scrollregion(self) -> None:
        self.scroll.refresh_scrollregion()

    def _build_filter_bar(self) -> None:
        card = Card(self, corner_radius=10)
        card.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 8))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=10, pady=8)
        inner.grid_columnconfigure(0, weight=1)

        btns_row = ctk.CTkFrame(inner, fg_color="transparent")
        btns_row.grid(row=0, column=0, sticky="w")

        self._btns: dict[str, ctk.CTkButton] = {}
        # Label ringkas agar semua status muat rapi tanpa terpotong
        short_labels = {
            "Proses Pembuatan": "Proses",
            "Finishing & Packing": "Packing",
        }
        for st in ["Aktif", "Semua", *STATUS_PO_LIST]:
            btn = ctk.CTkButton(
                btns_row,
                text=f" {short_labels.get(st, st)} ",
                height=32,
                width=0,
                corner_radius=7,
                font=font_sans(10, "bold"),
                cursor="hand2",
                command=lambda s=st: self._set_filter(s),
            )
            btn.pack(side="left", padx=(0, 4))
            self._btns[st] = btn

        self.ent_search = styled_entry(inner, placeholder="Cari kode PO / pemesan...", width=200, height=32)
        self.ent_search.grid(row=0, column=1, sticky="e", padx=(8, 0))
        self.ent_search.bind("<KeyRelease>", lambda _e: self._search_debouncer.call(lambda: self.refresh(scroll_top=True)))
        self._update_filter_buttons()

    def _set_filter(self, st: str) -> None:
        self._status_filter = st
        self._update_filter_buttons()
        self.refresh(scroll_top=True)

    def _update_filter_buttons(self) -> None:
        for st, btn in self._btns.items():
            if st == self._status_filter:
                btn.configure(fg_color=Theme.TERRACOTTA, hover_color=Theme.TERRACOTTA_HOVER, text_color="#FFFFFF")
            else:
                btn.configure(fg_color=Theme.BG_WARM_ALT, hover_color=Theme.BORDER, text_color=Theme.TEXT_PRIMARY)

    def refresh(self, scroll_top: bool = False) -> None:
        for w in self.scroll.winfo_children():
            w.destroy()

        orders = self._orders.list_custom_orders(self._status_filter, self.ent_search.get())
        if not orders:
            c = Card(self.scroll)
            c.pack(fill="x", padx=6, pady=24)
            ctk.CTkLabel(c, text="Tidak ada pesanan custom pada filter ini.", font=font_sans(12), text_color=Theme.TEXT_SECONDARY).pack(pady=34)
            self.after(40, self.scroll.refresh_scrollregion)
            return

        for po in orders:
            self._render_po_card(po)

        if scroll_top:
            self.scroll.scroll_to_top()
        self.after(50, self.scroll.refresh_scrollregion)

    def _render_po_card(self, po: PesananCustom) -> None:
        card = Card(self.scroll, corner_radius=12)
        card.pack(fill="x", padx=4, pady=6)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(12, 4))

        ctk.CTkLabel(top, text=po.kode_po, font=font_sans(11, "bold"), text_color=Theme.TERRACOTTA).pack(side="left")
        ctk.CTkLabel(top, text=f"  •  {po.nama_produk} (×{po.jumlah})", font=font_serif(14, "bold"), text_color=Theme.TEXT_PRIMARY).pack(side="left")

        bg, fg = STATUS_COLORS.get(po.status, (Theme.INFO_BG, Theme.INFO))
        PillBadge(top, po.status.upper(), bg_color=bg, text_color=fg).pack(side="right")

        dl_days = days_until(po.deadline)
        dl_label = short_date_id(po.deadline)
        if dl_days is not None and po.status != "Selesai":
            if dl_days < 0:
                dl_label += " (Terlambat!)"
            elif dl_days == 0:
                dl_label += " (Hari Ini)"
            else:
                dl_label += f" (H-{dl_days})"

        ctk.CTkLabel(
            card,
            text=f"Pemesan: {po.nama_pelanggan} ({po.kontak or '-'})   •   Kategori: {po.kategori}   •   Deadline: {dl_label}",
            font=font_sans(11),
            text_color=Theme.TEXT_SECONDARY,
            wraplength=760,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=14)

        if po.detail_custom:
            note_box = ctk.CTkFrame(card, fg_color=Theme.BG_CARD_SOFT, corner_radius=8)
            note_box.pack(fill="x", padx=14, pady=(6, 4))
            ctk.CTkLabel(
                note_box,
                text=f"Catatan Custom: {po.detail_custom}",
                font=font_sans(11),
                text_color=Theme.TEXT_PRIMARY,
                wraplength=720,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=10, pady=6)

        foot = ctk.CTkFrame(card, fg_color="transparent")
        foot.pack(fill="x", padx=14, pady=(6, 12))
        foot.grid_columnconfigure(0, weight=1)

        money_wrap = ctk.CTkFrame(foot, fg_color="transparent")
        money_wrap.grid(row=0, column=0, sticky="w")

        lunas_badge = "LUNAS" if po.is_lunas else f"SISA {format_rupiah(po.sisa_tagihan)}"
        ctk.CTkLabel(
            money_wrap,
            text=f"Total: {format_rupiah(po.total_harga)}  •  DP: {format_rupiah(po.dp_dibayar)}  ",
            font=font_sans(11, "bold"),
            text_color=Theme.TEXT_PRIMARY,
        ).pack(side="left")
        PillBadge(
            money_wrap,
            lunas_badge,
            bg_color=Theme.SUCCESS_BG if po.is_lunas else Theme.WARNING_BG,
            text_color=Theme.SUCCESS if po.is_lunas else Theme.WARNING,
        ).pack(side="left")

        actions = ctk.CTkFrame(foot, fg_color="transparent")
        actions.grid(row=0, column=1, sticky="e", padx=(8, 0))

        opt_st = styled_option_menu(
            actions,
            values=STATUS_PO_LIST,
            width=155,
            height=32,
            fg_color=Theme.BG_WARM_ALT,
            button_color=Theme.OLIVE,
            button_hover_color=Theme.OLIVE_HOVER,
            command=lambda new_s, pid=po.id: self._change_status(pid, new_s),
        )
        opt_st.set(po.status)
        opt_st.pack(side="left", padx=(0, 6))

        if not po.is_lunas:
            olive_button(actions, "Bayar / Lunas", lambda p=po: self._pay_po(p), height=32).pack(side="left", padx=(0, 6))
        if self._user.boleh_kelola_sistem():
            danger_button(actions, "Hapus", lambda p=po: self._delete_po(p), height=32).pack(side="left")

    def _change_status(self, po_id: Optional[int], status: str) -> None:
        if po_id is None:
            return
        self._orders.update_po_status(po_id, status)
        if self._on_changed:
            self._on_changed()
        # Tunda rebuild agar dropdown CTkOptionMenu sempat menutup dengan aman (hindari freeze Windows!)
        self.after(60, self.refresh)

    def _pay_po(self, po: PesananCustom) -> None:
        if po.id is None:
            return
        ans = simpledialog.askstring(
            "Catat Pembayaran PO",
            f"Pesanan: {po.kode_po}\nSisa tagihan: {format_rupiah(po.sisa_tagihan)}\n\nMasukkan nominal pembayaran (Rp):",
            initialvalue=str(int(po.sisa_tagihan)),
            parent=self,
        )
        if not ans:
            return
        try:
            nominal = parse_float(ans, "Nominal pembayaran", allow_zero=False)
            self._orders.pay_po(po.id, nominal)
        except ValueError as err:
            messagebox.showerror("Validasi Gagal", str(err))
            return
        self.refresh()
        if self._on_changed:
            self._on_changed()
        messagebox.showinfo("Berhasil", f"Pembayaran {format_rupiah(nominal)} untuk {po.kode_po} berhasil dicatat.")

    def _delete_po(self, po: PesananCustom) -> None:
        if po.id is None:
            return
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus pesanan {po.kode_po}?"):
            self._orders.delete_custom_order(po.id)
            self.refresh()
            if self._on_changed:
                self._on_changed()

    def _open_add_modal(self) -> None:
        win = make_modal(self, "Tambah Pesanan Custom (PO)", width=520, height=620)
        body = SmoothScrollFrame(win, fg_color=Theme.BG_CREAM)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        ctk.CTkLabel(body, text="Catat Pesanan Custom Baru", font=font_serif(18, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(0, 8))

        def fld(lbl: str, default: str = "", ph: str = "") -> ctk.CTkEntry:
            ctk.CTkLabel(body, text=lbl, font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).pack(anchor="w", pady=(6, 2))
            e = styled_entry(body, placeholder=ph, height=36)
            e.pack(fill="x")
            if default:
                e.insert(0, default)
            return e

        e_kode = fld("Kode PO", self._orders.generate_kode_po())
        e_nama = fld("Nama Pelanggan *", "", "contoh: Maya Sari")
        e_kontak = fld("Nomor WA / Kontak", "", "0812-xxxx-xxxx")
        e_prod = fld("Nama Produk Custom *", "", "contoh: Selimut Rajut Patchwork")

        row_k = ctk.CTkFrame(body, fg_color="transparent")
        row_k.pack(fill="x", pady=(6, 0))
        row_k.grid_columnconfigure(0, weight=2)
        row_k.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row_k, text="Kategori", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row_k, text="Jumlah *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=1, sticky="w", padx=(10, 0))
        opt_kat = styled_option_menu(row_k, values=KATEGORI_LIST, height=36, fg_color=Theme.BG_CARD, button_color=Theme.OLIVE)
        opt_kat.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        e_qty = styled_entry(row_k, "1", height=36)
        e_qty.insert(0, "1")
        e_qty.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(2, 0))

        e_detail = fld("Detail Kustomisasi (Warna / Aroma / Inisial / Kartu)", "", "Dominan cream & sage, tambah kartu ucapan")

        row_h = ctk.CTkFrame(body, fg_color="transparent")
        row_h.pack(fill="x", pady=(6, 0))
        row_h.grid_columnconfigure(0, weight=1)
        row_h.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(row_h, text="Total Harga (Rp) *", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row_h, text="DP Dibayar (Rp)", font=font_sans(11, "bold"), text_color=Theme.TEXT_PRIMARY).grid(row=0, column=1, sticky="w", padx=(10, 0))
        e_tot = styled_entry(row_h, "250000", height=36)
        e_tot.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        e_dp = styled_entry(row_h, "100000", height=36)
        e_dp.insert(0, "0")
        e_dp.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(2, 0))

        default_dl = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d")
        e_dl = fld("Target Deadline (YYYY-MM-DD)", default_dl, "2026-12-31")

        lbl_err = ctk.CTkLabel(body, text="", font=font_sans(11), text_color=Theme.DANGER)
        lbl_err.pack(anchor="w", pady=(8, 2))

        def do_save() -> None:
            try:
                po = PesananCustom(
                    kode_po=e_kode.get().strip(),
                    nama_pelanggan=e_nama.get().strip(),
                    kontak=e_kontak.get().strip(),
                    nama_produk=e_prod.get().strip(),
                    kategori=opt_kat.get(),
                    jumlah=parse_int(e_qty.get(), "Jumlah", allow_zero=False),
                    detail_custom=e_detail.get().strip(),
                    total_harga=parse_float(e_tot.get(), "Total harga", allow_zero=False),
                    dp_dibayar=parse_float(e_dp.get() or "0", "DP dibayar"),
                    deadline=e_dl.get().strip(),
                )
                self._orders.create_custom_order(po)
            except Exception as err:
                lbl_err.configure(text=f"• {err}")
                return
            win.destroy()
            self.refresh()
            if self._on_changed:
                self._on_changed()

        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", pady=(8, 6))
        primary_button(btns, "Simpan Pesanan PO", do_save, height=40).pack(side="right", padx=(8, 0))
        outline_button(btns, "Batal", win.destroy, height=40).pack(side="right")
        win.after(60, body.refresh_scrollregion)
