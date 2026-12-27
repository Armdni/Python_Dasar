"""Utilitas keamanan kata sandi (hash PBKDF2-SHA256 + salt)."""

from __future__ import annotations

import hashlib
import hmac
import secrets

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 120_000


def hash_password(password: str, salt_hex: str | None = None,
                  iterations: int = ITERATIONS) -> str:
    """Hasilkan hash kata sandi yang aman."""
    salt_hex = salt_hex or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), iterations
    )
    return f"{ALGORITHM}${iterations}${salt_hex}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Verifikasi kata sandi terhadap hash tersimpan."""
    try:
        algorithm, iterations, salt_hex, hash_hex = stored.split("$")
        if algorithm != ALGORITHM:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
        return hmac.compare_digest(digest.hex(), hash_hex)
    except (ValueError, AttributeError):
        return False
