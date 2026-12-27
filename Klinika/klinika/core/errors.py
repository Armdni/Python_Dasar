"""Kesalahan logika bisnis yang pesannya aman ditampilkan ke pengguna."""


class ServiceError(Exception):
    """Dilempar oleh lapisan service ketika aturan bisnis dilanggar."""
