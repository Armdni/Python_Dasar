"""Lapisan akses data SQLite (Data Access Layer)."""

import hashlib
import hmac
import os
import sqlite3
from datetime import datetime

from .config import DATA_DIR, DB_NAME


class Database:
    """Mengelola koneksi dan operasi database aplikasi."""

    def __init__(self, db_path=DB_NAME):
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _hash_password(password, salt=None):
        salt = salt or os.urandom(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, 200_000
        )
        return salt.hex() + "$" + digest.hex()

    @staticmethod
    def _verify_password(password, stored_hash):
        try:
            salt_hex, digest_hex = stored_hash.split("$", 1)
            salt = bytes.fromhex(salt_hex)
        except (ValueError, AttributeError):
            return False
        candidate = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, 200_000
        ).hex()
        return hmac.compare_digest(candidate, digest_hex)

    def initialize(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        with self.connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            con.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    user_name TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    address TEXT NOT NULL,
                    shipping TEXT NOT NULL,
                    payment TEXT NOT NULL,
                    subtotal INTEGER NOT NULL,
                    shipping_cost INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            """)
            con.execute("""
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    product_name TEXT NOT NULL,
                    author TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    FOREIGN KEY(order_id) REFERENCES orders(id)
                )
            """)

    def register_user(self, name, email, password):
        password_hash = self._hash_password(password)
        try:
            with self.connect() as con:
                con.execute(
                    """INSERT INTO users(name, email, password_hash, created_at)
                       VALUES (?, ?, ?, ?)""",
                    (name, email.lower(), password_hash,
                     datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
            return True, "Akun berhasil dibuat. Silakan masuk."
        except sqlite3.IntegrityError:
            return False, "Email tersebut sudah terdaftar."

    def authenticate(self, email, password):
        with self.connect() as con:
            user = con.execute(
                "SELECT id, name, email, password_hash FROM users WHERE email = ?",
                (email.lower(),)
            ).fetchone()
        if user and self._verify_password(password, user["password_hash"]):
            return {"id": user["id"], "name": user["name"], "email": user["email"]}
        return None

    def create_order(self, user, recipient, phone, address, shipping,
                     payment, shipping_cost, cart_items):
        subtotal = sum(item["product"].price * item["quantity"]
                       for item in cart_items.values())
        total = subtotal + shipping_cost
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with self.connect() as con:
            cursor = con.execute(
                """INSERT INTO orders
                   (user_id, user_name, recipient, phone, address, shipping,
                    payment, subtotal, shipping_cost, total, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (user["id"], user["name"], recipient, phone, address, shipping,
                 payment, subtotal, shipping_cost, total, "Pesanan dibuat", created_at)
            )
            order_id = cursor.lastrowid
            for item in cart_items.values():
                product = item["product"]
                con.execute(
                    """INSERT INTO order_items
                       (order_id, product_id, product_name, author, category,
                        price, quantity)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (order_id, product.product_id, product.name, product.author,
                     product.category, product.price, item["quantity"])
                )
        return order_id, subtotal, total
