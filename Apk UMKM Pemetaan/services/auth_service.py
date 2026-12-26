"""Layanan autentikasi pengguna berbasis PBKDF2-HMAC-SHA256 dengan salt acak."""

from __future__ import annotations

import hashlib
import hmac
import os
from typing import Optional

from database.repositories import ActivityLogRepository, UserRepository
from models.activity_log import ActivityLog
from models.user import Role, User


class AuthService:
    """Mengelola proses login, logout, hashing password, dan pencatatan sesi aktif."""

    ITERATIONS = 120_000

    def __init__(self, user_repo: UserRepository, log_repo: ActivityLogRepository) -> None:
        self._user_repo = user_repo
        self._log_repo = log_repo
        self._current_user: Optional[User] = None

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user

    @classmethod
    def hash_password(cls, password: str) -> str:
        if not password or len(password) < 4:
            raise ValueError("Password minimal 4 karakter.")
        salt = os.urandom(16).hex()
        dk = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            cls.ITERATIONS,
        )
        return f"pbkdf2_sha256${cls.ITERATIONS}${salt}${dk.hex()}"

    @classmethod
    def verify_password(cls, password: str, stored_hash: str) -> bool:
        try:
            algo, iter_str, salt, expected_hex = stored_hash.split("$")
            if algo != "pbkdf2_sha256":
                return False
            dk = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt.encode("utf-8"),
                int(iter_str),
            )
            return hmac.compare_digest(dk.hex(), expected_hex)
        except Exception:
            return False

    def login(self, username: str, password: str) -> tuple[bool, str, Optional[User]]:
        """Autentikasi pengguna berdasarkan username & password."""
        uname = (username or "").strip().lower()
        if not uname or not password:
            return False, "Username dan password wajib diisi.", None

        user = self._user_repo.get_by_username(uname)
        if user is None:
            return False, "Akun tidak ditemukan.", None
        if not user.aktif:
            return False, "Akun ini sedang dinonaktifkan oleh Admin.", None
        if not self.verify_password(password, user.password_hash):
            return False, "Password yang Anda masukkan salah.", None

        self._current_user = user
        if user.id is not None:
            self._user_repo.update_last_login(user.id)
        self.log_action("LOGIN", "Autentikasi", f"{user.nama_lengkap} ({user.role.value}) masuk ke sistem.")
        return True, f"Selamat datang, {user.nama_lengkap}!", user

    def logout(self) -> None:
        if self._current_user is not None:
            self.log_action("LOGOUT", "Autentikasi", f"{self._current_user.nama_lengkap} keluar dari sistem.")
        self._current_user = None

    def can(self, permission: str) -> bool:
        return self._current_user is not None and self._current_user.has_permission(permission)

    def create_user(
        self,
        username: str,
        nama_lengkap: str,
        role: Role,
        password: str,
        email: str = "",
        aktif: bool = True,
    ) -> User:
        user = User(
            username=username,
            nama_lengkap=nama_lengkap,
            role=role,
            password_hash=self.hash_password(password),
            email=email,
            aktif=aktif,
        )
        created = self._user_repo.create(user)
        self.log_action("CREATE", "Pengguna", f"Menambahkan pengguna baru @{created.username} ({created.role.value}).")
        return created

    def reset_password(self, user_id: int, new_password: str) -> User:
        user = self._user_repo.get_by_id(user_id)
        if user is None:
            raise ValueError("Pengguna tidak ditemukan.")
        user.set_password_hash(self.hash_password(new_password))
        updated = self._user_repo.update(user)
        self.log_action("UPDATE", "Pengguna", f"Mereset password pengguna @{updated.username}.")
        return updated

    def log_action(self, aksi: str, modul: str, keterangan: str) -> None:
        username = self._current_user.username if self._current_user else "system"
        self._log_repo.create(
            ActivityLog(username=username, aksi=aksi, modul=modul, keterangan=keterangan)
        )
