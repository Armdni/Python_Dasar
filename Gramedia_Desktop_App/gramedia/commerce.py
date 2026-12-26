"""Fitur keranjang, checkout, dan pemesanan."""

import os
import tkinter as tk
from tkinter import messagebox

from .config import (
    BG, BLUE, BLUE_DARK, DARK, TEXT, WHITE, BORDER, IMAGE_DIR
)
from .ui_components import ScrollableFrame


class CommerceMixin:
    @staticmethod
    def format_rupiah(amount):
        return "Rp" + f"{int(amount):,}".replace(",", ".")

    def add_cart(self, product):
        item = self.cart.get(product.product_id)
        if item:
            item["quantity"] += 1
        else:
            self.cart[product.product_id] = {"product": product, "quantity": 1}
        self.refresh_cart_button()
        messagebox.showinfo(
            "Keranjang",
            f"{product.name} berhasil ditambahkan ke keranjang.",
            parent=self
        )

    def change_cart_quantity(self, product_id, change, window=None):
        item = self.cart.get(product_id)
        if not item:
            return
        item["quantity"] += change
        if item["quantity"] <= 0:
            self.cart.pop(product_id, None)
        self.refresh_cart_button()
        if window and window.winfo_exists():
            window.destroy()
            self.show_cart()

    def remove_cart_item(self, product_id, window):
        self.cart.pop(product_id, None)
        self.refresh_cart_button()
        if window.winfo_exists():
            window.destroy()
        self.show_cart()

    def show_cart(self):
        window = tk.Toplevel(self)
        window.title("Keranjang Belanja")
        window.geometry("760x620")
        window.minsize(600, 450)
        window.configure(bg=BG)

        tk.Label(
            window, text="Keranjang Belanja", bg=BG, fg=DARK,
            font=("Arial", 21, "bold")
        ).pack(anchor="w", padx=24, pady=(20, 12))

        if not self.cart:
            tk.Label(
                window, text="Keranjang kamu masih kosong.",
                bg=BG, fg=TEXT, font=("Arial", 11)
            ).pack(expand=True)
            tk.Button(
                window, text="Tutup", command=window.destroy,
                bg=BLUE, fg=WHITE, relief="flat", padx=20, pady=8
            ).pack(pady=20)
            return

        scroll = ScrollableFrame(window, background=BG)
        scroll.pack(fill="both", expand=True, padx=18)
        for product_id, item in list(self.cart.items()):
            product = item["product"]
            quantity = item["quantity"]
            row = tk.Frame(
                scroll.content, bg=WHITE, padx=16, pady=13,
                highlightthickness=1, highlightbackground=BORDER
            )
            row.pack(fill="x", pady=5)
            image_holder = tk.Frame(row, bg=WHITE, width=100, height=120)
            image_holder.pack(side="left", padx=(0, 14))
            image_holder.pack_propagate(False)
            self.show_product_image(
                image_holder, product.image, size=(90, 110)
            )

            details = tk.Frame(row, bg=WHITE)
            details.pack(side="left", fill="x", expand=True)
            tk.Label(
                details, text=product.name, bg=WHITE, fg=DARK,
                font=("Arial", 11, "bold")
            ).pack(anchor="w")
            tk.Label(
                details,
                text=f"{product.author}  •  {self.format_rupiah(product.price)}",
                bg=WHITE, fg=TEXT, font=("Arial", 9)
            ).pack(anchor="w", pady=(4, 0))
            
            

            controls = tk.Frame(row, bg=WHITE)
            controls.pack(side="right")
            tk.Button(
                controls, text="−",
                command=lambda pid=product_id: self.change_cart_quantity(pid, -1, window),
                width=3
            ).pack(side="left", padx=2)
            tk.Label(
                controls, text=str(quantity), bg=WHITE, width=3,
                font=("Arial", 10, "bold")
            ).pack(side="left")
            tk.Button(
                controls, text="+",
                command=lambda pid=product_id: self.change_cart_quantity(pid, 1, window),
                width=3
            ).pack(side="left", padx=2)
            tk.Button(
                controls, text="Hapus",
                command=lambda pid=product_id: self.remove_cart_item(pid, window),
                bg="#FCE8E8", fg="#A52A2A", relief="flat"
            ).pack(side="left", padx=(8, 0))

            line_total = product.price * quantity
            tk.Label(
                row, text=self.format_rupiah(line_total),
                bg=WHITE, fg=BLUE, font=("Arial", 10, "bold")
            ).pack(anchor="e", pady=(8, 0))

        subtotal = self.cart_subtotal()
        footer = tk.Frame(window, bg=WHITE, padx=22, pady=16)
        footer.pack(fill="x", padx=18, pady=14)
        tk.Label(
            footer, text=f"Subtotal: {self.format_rupiah(subtotal)}",
            bg=WHITE, fg=BLUE, font=("Arial", 15, "bold")
        ).pack(side="left")
        tk.Button(
            footer, text="Lanjut ke Checkout",
            command=lambda: self.show_checkout(window),
            bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
            relief="flat", padx=18, pady=10
        ).pack(side="right")

    def cart_subtotal(self):
        return sum(
            item["product"].price * item["quantity"]
            for item in self.cart.values()
        )

    def show_checkout(self, cart_window=None):
        if not self.cart:
            messagebox.showwarning(
                "Keranjang kosong", "Tambahkan produk sebelum checkout.", parent=self
            )
            return
        if cart_window and cart_window.winfo_exists():
            cart_window.destroy()

        window = tk.Toplevel(self)
        window.title("Checkout | Gramedia.com")
        window.geometry("780x760")
        window.minsize(620, 550)
        window.configure(bg=BG)

        scroll = ScrollableFrame(window, background=BG)
        scroll.pack(fill="both", expand=True)
        content = scroll.content

        tk.Label(
            content, text="Checkout", bg=BG, fg=DARK,
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=26, pady=(22, 4))
        tk.Label(
            content,
            text="Lengkapi data penerima dan pilih pengiriman serta pembayaran.",
            bg=BG, fg=TEXT
        ).pack(anchor="w", padx=26, pady=(0, 14))

        form = tk.Frame(content, bg=WHITE, padx=22, pady=18)
        form.pack(fill="x", padx=24, pady=7)
        tk.Label(
            form, text="Informasi penerima", bg=WHITE, fg=DARK,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 8))

        name_var = tk.StringVar(value=self.user["name"])
        phone_var = tk.StringVar()
        tk.Label(form, text="Nama penerima", bg=WHITE, fg=TEXT).pack(anchor="w")
        tk.Entry(form, textvariable=name_var, font=("Arial", 10)).pack(
            fill="x", ipady=6, pady=(3, 8)
        )
        tk.Label(form, text="Nomor telepon", bg=WHITE, fg=TEXT).pack(anchor="w")
        tk.Entry(form, textvariable=phone_var, font=("Arial", 10)).pack(
            fill="x", ipady=6, pady=(3, 8)
        )
        tk.Label(form, text="Alamat lengkap", bg=WHITE, fg=TEXT).pack(anchor="w")
        address_box = tk.Text(form, height=4, font=("Arial", 10), wrap="word")
        address_box.pack(fill="x", pady=(3, 0))

        options = tk.Frame(content, bg=WHITE, padx=22, pady=16)
        options.pack(fill="x", padx=24, pady=7)
        tk.Label(
            options, text="Pengiriman", bg=WHITE, fg=DARK,
            font=("Arial", 13, "bold")
        ).pack(anchor="w")
        shipping_var = tk.StringVar(value="Reguler")
        tk.Radiobutton(
            options, text="Reguler — Rp15.000", variable=shipping_var,
            value="Reguler", bg=WHITE, activebackground=WHITE
        ).pack(anchor="w", pady=2)
        tk.Radiobutton(
            options, text="Express — Rp30.000", variable=shipping_var,
            value="Express", bg=WHITE, activebackground=WHITE
        ).pack(anchor="w", pady=2)
        tk.Label(
            options, text="Metode pembayaran", bg=WHITE, fg=DARK,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(12, 4))
        payment_var = tk.StringVar(value="COD (simulasi)")
        for method in ("COD (simulasi)", "Transfer bank (simulasi)",
                       "E-Wallet (simulasi)"):
            tk.Radiobutton(
                options, text=method, variable=payment_var,
                value=method, bg=WHITE, activebackground=WHITE
            ).pack(anchor="w", pady=2)

        summary = tk.Frame(content, bg=WHITE, padx=22, pady=16)
        summary.pack(fill="x", padx=24, pady=7)
        tk.Label(
            summary, text="Ringkasan pesanan", bg=WHITE, fg=DARK,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 8))
        for item in self.cart.values():
            product = item["product"]
            quantity = item["quantity"]
            tk.Label(
                summary,
                text=f"{product.name}  × {quantity}  —  "
                     f"{self.format_rupiah(product.price * quantity)}",
                bg=WHITE, fg=TEXT
            ).pack(anchor="w", pady=2)

        subtotal = self.cart_subtotal()
        shipping_label = tk.Label(
            summary, bg=WHITE, fg=TEXT, text="Ongkos kirim: Rp15.000"
        )
        shipping_label.pack(anchor="w", pady=(10, 2))
        total_label = tk.Label(
            summary, bg=WHITE, fg=BLUE,
            text=f"Total: {self.format_rupiah(subtotal + 15000)}",
            font=("Arial", 15, "bold")
        )
        total_label.pack(anchor="w", pady=5)

        def update_total(*_args):
            cost = 15000 if shipping_var.get() == "Reguler" else 30000
            shipping_label.config(
                text=f"Ongkos kirim: {self.format_rupiah(cost)}"
            )
            total_label.config(
                text=f"Total: {self.format_rupiah(subtotal + cost)}"
            )

        shipping_var.trace_add("write", update_total)

        def place_order():
            recipient = name_var.get().strip()
            phone = phone_var.get().strip()
            address = address_box.get("1.0", "end").strip()
            normalized_phone = phone.replace("+", "").replace("-", "").replace(" ", "")
            if not recipient or not phone or not address:
                messagebox.showwarning(
                    "Data belum lengkap",
                    "Nama, nomor telepon, dan alamat wajib diisi.",
                    parent=window
                )
                return
            if not normalized_phone.isdigit() or len(normalized_phone) < 8:
                messagebox.showwarning(
                    "Nomor telepon tidak valid",
                    "Masukkan nomor telepon minimal 8 digit.",
                    parent=window
                )
                return

            shipping_cost = 15000 if shipping_var.get() == "Reguler" else 30000
            total = subtotal + shipping_cost
            confirmed = messagebox.askyesno(
                "Konfirmasi pesanan",
                f"Total pembayaran {self.format_rupiah(total)}.\n"
                "Lanjutkan? Pembayaran hanya simulasi.",
                parent=window
            )
            if not confirmed:
                return
            try:
                order_id, saved_subtotal, saved_total = self.db.create_order(
                    self.user, recipient, phone, address, shipping_var.get(),
                    payment_var.get(), shipping_cost, self.cart
                )
            except Exception as error:
                messagebox.showerror(
                    "Pesanan gagal", f"Data pesanan tidak dapat disimpan.\n{error}",
                    parent=window
                )
                return

            self.cart.clear()
            self.refresh_cart_button()
            window.destroy()
            messagebox.showinfo(
                "Pesanan berhasil",
                f"Pesanan berhasil disimpan.\nNomor pesanan: GRM-{order_id:06d}\n"
                f"Subtotal: {self.format_rupiah(saved_subtotal)}\n"
                f"Total: {self.format_rupiah(saved_total)}\n\n"
                "Ini adalah simulasi transaksi untuk pembelajaran.",
                parent=self
            )
            self.show_home()

        tk.Button(
            content, text="Buat Pesanan", command=place_order,
            bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
            relief="flat", cursor="hand2", font=("Arial", 11, "bold"),
            padx=24, pady=11
        ).pack(pady=18)
