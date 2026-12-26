"""Layanan autentikasi pengguna dan manajemen akun LuluCraft."""
from __future__ import annotations

from datetime import datetime
import hashlib
import hmac
from typing import List, Optional

from database.db_manager import DatabaseManager
from database.seeder import hash_password
from models.user import Pengguna, buat_pengguna


class AuthService:
    """Mengelola login aman (PBKDF2-HMAC-SHA256), sesi aktif, dan CRUD akun."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db
        self._current_user: Optional[Pengguna] = None

    @property
    def current_user(self) -> Optional[Pengguna]:
        return self._current_user

    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        try:
            salt_hex, hash_hex = stored_hash.split(":", 1)
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(hash_hex)
            actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
            return hmac.compare_digest(actual, expected)
        except (ValueError, TypeError):
            return False

    def login(self, username: str, password: str) -> Pengguna:
        uname = str(username or "").strip().lower()
        if not uname or not password:
            raise ValueError("Username dan password wajib diisi.")
        row = self._db.fetch_one("SELECT * FROM users WHERE username = ?", (uname,))
        if not row:
            raise ValueError("Username tidak ditemukan.")
        if not row["aktif"]:
            raise ValueError("Akun ini sedang dinonaktifkan. Hubungi pemilik toko.")
        if not self.verify_password(password, row["password_hash"]):
            raise ValueError("Password yang Anda masukkan salah.")
        user = buat_pengguna(row)
        self._current_user = user
        return user

    def logout(self) -> None:
        self._current_user = None

    def list_users(self) -> List[Pengguna]:
        rows = self._db.fetch_all("SELECT * FROM users ORDER BY peran ASC, username ASC")
        return [buat_pengguna(r) for r in rows]

    def create_user(self, username: str, nama_lengkap: str, password: str, peran: str = "kasir") -> Pengguna:
        if len(password) < 5:
            raise ValueError("Password minimal terdiri dari 5 karakter.")
        peran_norm = "admin" if peran.lower() == "admin" else "kasir"
        uname = username.strip().lower()
        if self._db.fetch_one("SELECT id FROM users WHERE username = ?", (uname,)):
            raise ValueError(f"Username '{uname}' sudah digunakan.")
        pw_hash = hash_password(password)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        uid = self._db.execute(
            "INSERT INTO users (username, nama_lengkap, password_hash, peran, aktif, created_at) VALUES (?, ?, ?, ?, 1, ?)",
            (uname, nama_lengkap.strip(), pw_hash, peran_norm, now),
        )
        row = self._db.fetch_one("SELECT * FROM users WHERE id = ?", (uid,))
        assert row is not None
        return buat_pengguna(row)

    def toggle_active(self, user_id: int) -> None:
        if self._current_user and self._current_user.id == user_id:
            raise ValueError("Anda tidak dapat menonaktifkan akun yang sedang dipakai.")
        row = self._db.fetch_one("SELECT aktif FROM users WHERE id = ?", (user_id,))
        if not row:
            raise ValueError("Pengguna tidak ditemukan.")
        new_status = 0 if row["aktif"] else 1
        self._db.execute("UPDATE users SET aktif = ? WHERE id = ?", (new_status, user_id))

    def change_password(self, user_id: int, new_password: str) -> None:
        if len(new_password) < 5:
            raise ValueError("Password baru minimal 5 karakter.")
        self._db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_password), user_id))
