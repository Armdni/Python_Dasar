"""Layanan Backup, Restore, dan Reset Database SQLite."""

from __future__ import annotations

import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

import config
from database.connection import DatabaseManager
from database.seed import seed_database


class BackupService:
    """Mengelola pencadangan dan pemulihan file database SQLite dengan aman."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def backup(self, destination_path: Optional[str | Path] = None) -> Path:
        """Buat salinan konsisten database menggunakan SQLite backup API."""
        if destination_path:
            dest = Path(destination_path)
        else:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dest = config.BACKUPS_DIR / f"backup_umkm_siantar_{stamp}.db"
        dest.parent.mkdir(parents=True, exist_ok=True)

        source_conn = self._db.get_connection()
        target_conn = sqlite3.connect(str(dest))
        try:
            with target_conn:
                source_conn.backup(target_conn)
        finally:
            target_conn.close()
        return dest

    def restore(self, backup_file: str | Path) -> Path:
        """Pulihkan database aktif dari file backup SQLite yang valid."""
        src = Path(backup_file)
        if not src.exists():
            raise FileNotFoundError(f"File backup tidak ditemukan: {src}")

        # Validasi cepat bahwa file adalah SQLite yang valid
        check_conn = sqlite3.connect(str(src))
        try:
            tables = {
                r[0]
                for r in check_conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            if "umkm" not in tables or "kategori" not in tables:
                raise ValueError("File backup tidak memiliki struktur tabel UMKM yang valid.")
        finally:
            check_conn.close()

        # Simpan cadangan darurat sebelum overwrite
        self.backup(config.BACKUPS_DIR / "pre_restore_snapshot.db")

        self._db.close()
        # Hapus WAL/SHM lama jika ada
        for suffix in ("-wal", "-shm"):
            side = Path(f"{self._db.db_path}{suffix}")
            if side.exists():
                side.unlink()
        shutil.copy2(src, self._db.db_path)
        self._db.reconnect()
        return self._db.db_path

    def reset_demo_data(self) -> None:
        """Kembalikan data UMKM ke 42 data awal Kota Pematangsiantar."""
        seed_database(self._db, force_reset_umkm=True)
