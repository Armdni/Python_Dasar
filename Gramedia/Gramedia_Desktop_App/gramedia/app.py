"""Kelas aplikasi utama yang menggabungkan seluruh fitur."""

import tkinter as tk

from .auth import AuthMixin
from .commerce import CommerceMixin
from .config import APP_TITLE, BG, WINDOW_SIZE, MIN_WIDTH, MIN_HEIGHT
from .database import Database
from .home import HomeMixin


class GramediaApp(AuthMixin, HomeMixin, CommerceMixin, tk.Tk):
    """Controller utama aplikasi desktop."""

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(bg=BG)

        self.db = Database()
        self.user = None
        # Bentuk data: {product_id: {"product": Product, "quantity": int}}
        self.cart = {}

        self.show_auth("login")

    def clear(self):
        """Menghapus widget halaman aktif sebelum mengganti halaman."""
        for widget in self.winfo_children():
            widget.destroy()
