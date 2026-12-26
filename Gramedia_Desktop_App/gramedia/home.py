"""Halaman utama, katalog, kategori, dan tautan sosial Gramedia."""

import os
import tkinter as tk
import webbrowser

from .config import (
    BG, BLUE, BLUE_DARK, DARK, TEXT, MUTED, WHITE, BORDER,
    IMAGE_DIR, PRODUCTS, CATEGORIES, CATEGORY_LABELS
)
from .ui_components import ScrollableFrame
from .banner_files import PromoBanner


class HomeMixin:
    """Menyediakan tampilan halaman utama dan katalog produk."""

    def show_home(self):
        self.clear()
        self.configure(bg=BG)

        # Header utama
        header = tk.Frame(self, bg=WHITE, padx=20, pady=12)
        header.pack(fill="x")

        brand = tk.Frame(header, bg=WHITE)
        brand.pack(side="left")

        tk.Label(
            brand, text="G", bg=WHITE, fg=BLUE,
            font=("Arial", 29, "bold")
        ).pack(side="left")

        tk.Label(
            brand, text="Gramedia.com", bg=WHITE, fg=DARK,
            font=("Arial", 17, "bold")
        ).pack(side="left", padx=(7, 18))

        search_area = tk.Frame(header, bg=WHITE)
        search_area.pack(side="left", fill="x", expand=True, padx=10)

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_area, textvariable=self.search_var,
            font=("Arial", 11), relief="solid", bd=1
        )
        search_entry.pack(side="left", fill="x", expand=True, ipady=8)
        search_entry.bind("<Return>", lambda _event: self.search_products())

        tk.Button(
            search_area, text="Cari", command=self.search_products,
            bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
            relief="flat", padx=17, pady=8, cursor="hand2"
        ).pack(side="left", padx=(6, 0))

        actions = tk.Frame(header, bg=WHITE)
        actions.pack(side="right", padx=(8, 0))

        self.cart_button = tk.Button(
            actions, text=self.cart_button_text(),
            command=self.show_cart, bg=WHITE, fg=BLUE,
            relief="groove", padx=9, pady=7, cursor="hand2"
        )
        self.cart_button.pack(side="left", padx=3)

        tk.Label(
            actions, text=f"Hai, {self.user['name']}",
            bg=WHITE, fg=TEXT
        ).pack(side="left", padx=7)

        tk.Button(
            actions, text="Keluar", command=self.logout,
            bg=WHITE, fg="#B33A3A", relief="flat",
            cursor="hand2"
        ).pack(side="left", padx=3)

        # Navigasi kategori: nilai command memakai nama kategori asli,
        # bukan teks dekoratif yang mengandung emoji.
        nav = tk.Frame(self, bg="#EAF1F7", padx=24, pady=8)
        nav.pack(fill="x")

        for category in CATEGORIES:
            tk.Button(
                nav,
                text=CATEGORY_LABELS.get(category, category),
                command=lambda value=category: self.filter_category(value),
                bg="#EAF1F7", fg=TEXT, activebackground="#DCE8F2",
                relief="flat", padx=12, pady=5, cursor="hand2"
            ).pack(side="left", padx=5)

        # Satu area scroll untuk seluruh isi beranda sampai footer.
        self.home_scroll = ScrollableFrame(self, background=BG)
        self.home_scroll.pack(fill="both", expand=True)
        content = self.home_scroll.content
        self.content = content

        # Banner promosi dibuat sebagai komponen OOP terpisah.
        # Gambar memenuhi lebar halaman dengan tinggi tetap.
        self.promo_banner = PromoBanner(
            content,
            image_dir=IMAGE_DIR,
            height=260,
            auto_change_ms=5000
        )
        self.promo_banner.pack(
            fill="x",
            padx=24,
            pady=(18, 22)
        )
        

        # Kategori di dalam halaman
        self.section_title(content, "Kategori")
        category_frame = tk.Frame(content, bg=BG)
        category_frame.pack(fill="x", padx=24, pady=(0, 8))

        for category in CATEGORIES:
            tk.Button(
                category_frame,
                text=CATEGORY_LABELS.get(category, category),
                command=lambda value=category: self.filter_category(value),
                bg=WHITE, fg=BLUE, activebackground="#EAF1F7",
                relief="groove", padx=15, pady=9, cursor="hand2"
            ).pack(side="left", padx=4)

        # Pilihan Gramedia: setiap kategori memiliki bagian tersendiri.
        self.section_title(content, "Pilihan Gramedia")

        for category in ("Buku", "Alat Tulis", "Tas", "Mainan"):
            category_products = [
                product for product in PRODUCTS
                if product.category == category
            ]
            if category_products:
                self.subsection_title(
                    content, category, category=category
                )
                self.product_grid(content, category_products)

        # Sosial media
        self.section_title(content, "Ikuti Gramedia")

        social_frame = tk.Frame(content, bg=WHITE, padx=18, pady=16)
        social_frame.pack(fill="x", padx=24, pady=(0, 22))

        tk.Label(
            social_frame,
            text="Temukan informasi, rekomendasi bacaan, dan kabar terbaru.",
            bg=WHITE, fg=TEXT, font=("Arial", 10)
        ).pack(anchor="w", pady=(0, 10))

        socials = (
            ("Instagram", "https://www.instagram.com/gramedia/"),
            ("TikTok", "https://www.tiktok.com/@gramedia"),
            ("YouTube", "https://www.youtube.com/results?search_query=Gramedia+Official"),
            ("Facebook", "https://www.facebook.com/Gramedia"),
        )

        social_buttons = tk.Frame(social_frame, bg=WHITE)
        social_buttons.pack(anchor="w")

        for label, url in socials:
            tk.Button(
                social_buttons, text=label,
                command=lambda link=url: webbrowser.open(link),
                bg="#EAF1F7", fg=BLUE, relief="flat",
                padx=15, pady=8, cursor="hand2"
            ).pack(side="left", padx=(0, 8))

        # Footer
        footer = tk.Frame(content, bg="#12324A", padx=28, pady=20)
        footer.pack(fill="x")

        tk.Label(
            footer, text="Gramedia.com",
            bg="#12324A", fg=WHITE,
            font=("Arial", 16, "bold")
        ).pack(anchor="w")

        tk.Label(
            footer, text="Buku  •  Alat Tulis  •  Tas  •  Mainan",
            bg="#12324A", fg="#DCE5EE"
        ).pack(anchor="w", pady=(5, 0))

        tk.Label(
            footer,
            text="Aplikasi desktop simulasi untuk pembelajaran Pemrograman Berorientasi Objek.",
            bg="#12324A", fg="#DCE5EE",
            font=("Arial", 8)
        ).pack(anchor="w", pady=(8, 0))

    def cart_button_text(self):
        count = sum(item["quantity"] for item in self.cart.values())
        return f"🛒 Keranjang ({count})"

    def refresh_cart_button(self):
        if hasattr(self, "cart_button") and self.cart_button.winfo_exists():
            self.cart_button.config(text=self.cart_button_text())

    def logout(self):
        self.user = None
        self.cart.clear()
        self.show_auth("login")

    @staticmethod
    def section_title(parent, title):
        tk.Label(
            parent, text=title, bg=BG, fg=DARK,
            font=("Arial", 17, "bold")
        ).pack(anchor="w", padx=28, pady=(18, 9))

    def subsection_title(self, parent, title, category=None):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", padx=28, pady=(8, 5))

        tk.Label(
            row, text=title, bg=BG, fg=DARK,
            font=("Arial", 13, "bold")
        ).pack(side="left")

        if category:
            tk.Button(
                row, text="Lihat semua",
                command=lambda value=category: self.filter_category(value),
                bg=BG, fg=BLUE, relief="flat",
                cursor="hand2"
            ).pack(side="right")

    def product_grid(self, parent, products):
        grid = tk.Frame(parent, bg=BG)
        grid.pack(fill="x", padx=22, pady=(0, 14))

        columns = 4
        for column in range(columns):
            grid.grid_columnconfigure(column, weight=1, uniform="product")

        for index, product in enumerate(products):
            row_index, column_index = divmod(index, columns)
            card = tk.Frame(
                grid, bg=WHITE, padx=10, pady=10,
                highlightthickness=1, highlightbackground=BORDER
            )
            card.grid(
                row=row_index, column=column_index,
                sticky="nsew", padx=5, pady=5
            )

            image_label = self.show_product_image(card, product.image)

            name_label = tk.Label(
                card, text=product.name, bg=WHITE, fg=DARK,
                font=("Arial", 10, "bold"),
                wraplength=180, justify="left", cursor="hand2"
            )
            name_label.pack(anchor="w", pady=(8, 2))

            author_label = tk.Label(
                card,
                text=f"{product.author} • {product.category}",
                bg=WHITE, fg=MUTED, font=("Arial", 8),
                wraplength=180, justify="left", cursor="hand2"
            )
            author_label.pack(anchor="w")

            price_label = tk.Label(
                card, text=self.format_rupiah(product.price),
                bg=WHITE, fg=BLUE, font=("Arial", 11, "bold"),
                cursor="hand2"
            )
            price_label.pack(anchor="w", pady=7)

            # Kartu, gambar, nama, dan harga dapat diklik untuk membuka detail.
            for widget in (card, image_label, name_label, author_label, price_label):
                if widget is not None:
                    widget.bind(
                        "<Button-1>",
                        lambda _event, item=product: self.show_product_detail(item)
                    )

            tk.Button(
                card, text="Lihat Detail",
                command=lambda item=product: self.show_product_detail(item),
                bg="#EAF1F7", fg=BLUE, activebackground="#DCE8F2",
                relief="flat", cursor="hand2", pady=6
            ).pack(fill="x", pady=(2, 5))

            tk.Button(
                card, text="Tambah ke keranjang",
                command=lambda item=product: self.add_cart(item),
                bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
                relief="flat", cursor="hand2", pady=7
            ).pack(fill="x")

    def show_product_detail(self, product):
        """Membuka jendela detail berisi gambar dan informasi produk."""
        detail = tk.Toplevel(self)
        detail.title(f"Detail Produk - {product.name}")
        detail.geometry("760x620")
        detail.minsize(620, 500)
        detail.configure(bg=BG)
        detail.transient(self)

        heading = tk.Frame(detail, bg=WHITE, padx=20, pady=14)
        heading.pack(fill="x")
        tk.Label(
            heading, text="Detail Produk", bg=WHITE, fg=DARK,
            font=("Arial", 18, "bold")
        ).pack(anchor="w")

        scroll = ScrollableFrame(detail, background=BG)
        scroll.pack(fill="both", expand=True)
        body = scroll.content

        # Tata letak dua kolom: gambar di kiri, informasi di kanan.
        panel = tk.Frame(body, bg=WHITE, padx=18, pady=18)
        panel.pack(fill="x", padx=20, pady=20)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=2)

        image_area = tk.Frame(panel, bg=WHITE)
        image_area.grid(row=0, column=0, sticky="n", padx=(0, 18))
        self.show_product_image(image_area, product.image, size=(230, 270))

        info = tk.Frame(panel, bg=WHITE)
        info.grid(row=0, column=1, sticky="nsew")

        tk.Label(
            info, text=product.name, bg=WHITE, fg=DARK,
            font=("Arial", 17, "bold"), wraplength=390, justify="left"
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(
            info, text=f"Penulis / Merek: {product.author}",
            bg=WHITE, fg=TEXT, font=("Arial", 10),
            wraplength=390, justify="left"
        ).pack(anchor="w", pady=4)

        tk.Label(
            info, text=f"Kategori: {product.category}",
            bg=WHITE, fg=TEXT, font=("Arial", 10)
        ).pack(anchor="w", pady=4)

        tk.Label(
            info, text=self.format_rupiah(product.price),
            bg=WHITE, fg=BLUE, font=("Arial", 16, "bold")
        ).pack(anchor="w", pady=(10, 16))

        tk.Label(
            info, text="Deskripsi Produk", bg=WHITE, fg=DARK,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(2, 6))

        description = (getattr(product, "description", "") or "").strip()
        if not description:
            description = self.default_product_description(product)

        tk.Label(
            info, text=description, bg=WHITE, fg=TEXT,
            font=("Arial", 10), wraplength=390,
            justify="left", anchor="nw"
        ).pack(fill="x", anchor="w")

        tk.Button(
            info, text="Tambah ke Keranjang",
            command=lambda: self.add_cart_and_close(product, detail),
            bg=BLUE, fg=WHITE, activebackground=BLUE_DARK,
            relief="flat", cursor="hand2", padx=14, pady=9
        ).pack(anchor="w", pady=(22, 5))

    @staticmethod
    def default_product_description(product):
        """Deskripsi cadangan jika suatu produk belum diisi di config.py."""
        category_descriptions = {
            "Buku": "Bacaan pilihan untuk menambah wawasan, memperoleh inspirasi, dan menemani waktu luang.",
            "Alat Tulis": "Perlengkapan untuk membantu kegiatan belajar, menulis, menggambar, dan bekerja sehari-hari.",
            "Tas": "Tas praktis untuk membawa perlengkapan belajar maupun kebutuhan aktivitas harian.",
            "Mainan": "Produk permainan edukatif untuk mendukung kreativitas, eksplorasi, dan aktivitas bermain.",
        }
        return category_descriptions.get(
            product.category, "Produk pilihan Gramedia untuk melengkapi kebutuhan sehari-hari."
        )

    def add_cart_and_close(self, product, detail_window):
        """Tambahkan produk ke keranjang lalu tutup jendela detail."""
        self.add_cart(product)
        if detail_window.winfo_exists():
            detail_window.destroy()

    @staticmethod
    def show_product_image(parent, image_name, size=(170, 165)):
        image_path = os.path.join(IMAGE_DIR, image_name) if image_name else ""

        try:
            if not image_path or not os.path.isfile(image_path):
                raise FileNotFoundError(image_path)

            from PIL import Image, ImageTk
            image = Image.open(image_path).convert("RGB")
            image.thumbnail(size, Image.Resampling.LANCZOS)

            photo = ImageTk.PhotoImage(image)
            label = tk.Label(parent, image=photo, bg=WHITE, height=size[1])
            label.image = photo
            label.pack(fill="x")
            return label

        except (FileNotFoundError, OSError, ImportError):
            placeholder = tk.Frame(parent, bg="#EDF4FA", height=size[1])
            placeholder.pack(fill="x")
            placeholder.pack_propagate(False)

            tk.Label(
                placeholder, text="Gambar belum tersedia",
                bg="#EDF4FA", fg=BLUE, font=("Arial", 9)
            ).pack(expand=True)
            return placeholder

    def search_products(self):
        query = self.search_var.get().strip().casefold()
        if not query:
            self.show_home()
            return

        matches = [
            product for product in PRODUCTS
            if query in product.name.casefold()
            or query in product.author.casefold()
            or query in product.category.casefold()
            or query in product.description.casefold()
        ]
        self.show_product_results(f'Hasil pencarian: "{query}"', matches)

    def filter_category(self, category):
        if category == "Semua":
            matches = list(PRODUCTS)
        else:
            matches = [
                product for product in PRODUCTS
                if product.category == category
            ]
        self.show_product_results(f"Kategori: {category}", matches)

    def show_product_results(self, title, products):
        window = tk.Toplevel(self)
        window.title(title)
        window.geometry("1000x700")
        window.minsize(760, 520)
        window.configure(bg=BG)

        heading = tk.Frame(window, bg=BG, padx=24, pady=16)
        heading.pack(fill="x")

        tk.Label(
            heading, text=title, bg=BG, fg=DARK,
            font=("Arial", 18, "bold")
        ).pack(side="left")

        tk.Button(
            heading, text="Kembali ke Beranda",
            command=window.destroy, bg=WHITE, fg=BLUE,
            relief="groove", padx=10, pady=6
        ).pack(side="right")

        if not products:
            tk.Label(
                window, text="Produk tidak ditemukan.",
                bg=BG, fg=TEXT, font=("Arial", 11)
            ).pack(expand=True)
            return

        scroll = ScrollableFrame(window, background=BG)
        scroll.pack(fill="both", expand=True)
        self.product_grid(scroll.content, products)
