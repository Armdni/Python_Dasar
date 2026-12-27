"""Service layer — logika bisnis, validasi, dan orkestrasi SIPETA."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from . import config
from .database import DatabaseManager
from .models import Umkm, User
from .repositories import (KategoriRepository, LogRepository, PengaturanRepository,
                           UmkmRepository, UserRepository, WilayahRepository)
from .security import hash_password, verify_password

USERNAME_RE = re.compile(r"^[a-z0-9_]{3,20}$")


class AuthError(Exception):
    """Kesalahan saat autentikasi."""


class ValidationError(Exception):
    """Kesalahan validasi input; menyimpan daftar pesan."""

    def __init__(self, errors: list[str] | str) -> None:
        if isinstance(errors, str):
            errors = [errors]
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


class AppContext:
    """Wadah dependensi aplikasi (repositori + service)."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db = DatabaseManager(db_path)
        self.users = UserRepository(self.db)
        self.wilayah_repo = WilayahRepository(self.db)
        self.kategori_repo = KategoriRepository(self.db)
        self.umkm_repo = UmkmRepository(self.db)
        self.log_repo = LogRepository(self.db)
        self.settings_repo = PengaturanRepository(self.db)

        self.auth = AuthService(self)
        self.umkm = UmkmService(self)
        self.dashboard = DashboardService(self)
        self.laporan = LaporanService(self)
        self.settings = SettingsService(self)

    def close(self) -> None:
        self.db.close()


# ---------------------------------------------------------------------------
# Autentikasi & pengguna
# ---------------------------------------------------------------------------
class AuthService:
    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx

    def login(self, username: str, password: str) -> User:
        username = (username or "").strip().lower()
        if not username or not password:
            raise AuthError("Username dan password wajib diisi.")
        row = self.ctx.users.get_auth_row(username)
        if row is None or not verify_password(password, row["password_hash"]):
            raise AuthError("Username atau password salah. Silakan coba lagi.")
        if not int(row["aktif"]):
            raise AuthError("Akun ini sedang dinonaktifkan. Hubungi administrator.")
        user = User.from_row(row)
        self.ctx.log_repo.add(user.username, "Login", f"{user.nama} masuk ke aplikasi", user.id)
        return user

    def logout(self, user: User) -> None:
        self.ctx.log_repo.add(user.username, "Logout", f"{user.nama} keluar dari aplikasi", user.id)

    def list_users(self) -> list[User]:
        return self.ctx.users.list_all()

    def _require_admin(self, actor: User) -> None:
        if actor.role != "admin":
            raise ValidationError("Hanya administrator yang dapat mengelola pengguna.")

    def create_user(self, actor: User, username: str, nama: str,
                    role: str, password: str) -> int:
        self._require_admin(actor)
        username = (username or "").strip().lower()
        nama = (nama or "").strip()
        errors: list[str] = []
        if not USERNAME_RE.match(username):
            errors.append("Username harus 3–20 karakter (huruf kecil, angka, underscore).")
        elif self.ctx.users.username_exists(username):
            errors.append("Username sudah digunakan.")
        if len(nama) < 3:
            errors.append("Nama lengkap wajib diisi (minimal 3 karakter).")
        if role not in config.ROLE_PILIHAN:
            errors.append("Peran pengguna tidak valid.")
        if len(password or "") < 6:
            errors.append("Password minimal 6 karakter.")
        if errors:
            raise ValidationError(errors)
        new_id = self.ctx.users.create(username, nama, role, hash_password(password))
        self.ctx.log_repo.add(actor.username, "Tambah Pengguna",
                              f"Menambahkan pengguna \"{nama}\" ({role})", actor.id)
        return new_id

    def reset_password(self, actor: User, target_id: int, new_password: str) -> None:
        self._require_admin(actor)
        if len(new_password or "") < 6:
            raise ValidationError("Password baru minimal 6 karakter.")
        target = self.ctx.users.get_by_id(target_id)
        if target is None:
            raise ValidationError("Pengguna tidak ditemukan.")
        self.ctx.users.update_password(target_id, hash_password(new_password))
        self.ctx.log_repo.add(actor.username, "Reset Password",
                              f"Mereset password pengguna \"{target['username']}\"", actor.id)

    def set_active(self, actor: User, target_id: int, aktif: bool) -> None:
        self._require_admin(actor)
        target = self.ctx.users.get_by_id(target_id)
        if target is None:
            raise ValidationError("Pengguna tidak ditemukan.")
        if target["username"] == actor.username and not aktif:
            raise ValidationError("Anda tidak dapat menonaktifkan akun yang sedang digunakan.")
        if target["role"] == "admin" and not aktif and self.ctx.users.count_active_admins() <= 1:
            raise ValidationError("Minimal harus ada satu administrator aktif.")
        self.ctx.users.set_active(target_id, aktif)
        status = "mengaktifkan" if aktif else "menonaktifkan"
        self.ctx.log_repo.add(actor.username, "Ubah Pengguna",
                              f"Upaya {status} pengguna \"{target['username']}\"", actor.id)

    def delete_user(self, actor: User, target_id: int) -> None:
        self._require_admin(actor)
        target = self.ctx.users.get_by_id(target_id)
        if target is None:
            raise ValidationError("Pengguna tidak ditemukan.")
        if target["username"] == actor.username:
            raise ValidationError("Anda tidak dapat menghapus akun yang sedang digunakan.")
        if target["role"] == "admin" and self.ctx.users.count_active_admins() <= 1:
            raise ValidationError("Minimal harus ada satu administrator aktif.")
        self.ctx.users.delete(target_id)
        self.ctx.log_repo.add(actor.username, "Hapus Pengguna",
                              f"Menghapus pengguna \"{target['username']}\"", actor.id)


# ---------------------------------------------------------------------------
# Data UMKM
# ---------------------------------------------------------------------------
class UmkmService:
    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx

    # -------------------------------------------------------------- validasi
    def validate(self, data: dict[str, Any]) -> list[str]:
        errors: list[str] = []
        nama = str(data.get("nama_usaha") or "").strip()
        if len(nama) < 3:
            errors.append("Nama usaha wajib diisi (minimal 3 karakter).")
        if not str(data.get("pemilik") or "").strip():
            errors.append("Nama pemilik wajib diisi.")

        nik = str(data.get("nik") or "").strip()
        if nik and (not nik.isdigit() or len(nik) != 16):
            errors.append("NIK harus terdiri dari 16 digit angka.")

        hp = str(data.get("no_hp") or "").strip()
        hp_digits = hp.replace("-", "").replace(" ", "")
        if hp and (not hp_digits.isdigit() or not (10 <= len(hp_digits) <= 14)
                   or not (hp_digits.startswith("08") or hp_digits.startswith("628"))):
            errors.append("Nomor HP tidak valid (contoh: 081234567890).")

        if not data.get("kategori_id"):
            errors.append("Kategori usaha wajib dipilih.")
        if not data.get("kecamatan_id"):
            errors.append("Kecamatan wajib dipilih.")
        if not data.get("kelurahan_id"):
            errors.append("Kelurahan wajib dipilih.")
        elif data.get("kecamatan_id"):
            kelurahan = self.ctx.wilayah_repo.get_kelurahan(int(data["kelurahan_id"]))
            if kelurahan is None or kelurahan.kecamatan_id != int(data["kecamatan_id"]):
                errors.append("Kelurahan tidak sesuai dengan kecamatan yang dipilih.")

        if data.get("skala") not in config.SKALA_USAHA:
            errors.append("Skala usaha tidak valid.")
        if data.get("status") not in config.STATUS_USAHA:
            errors.append("Status usaha tidak valid.")

        lat, lon = data.get("latitude"), data.get("longitude")
        if lat is None or lon is None:
            errors.append("Koordinat lokasi (latitude & longitude) wajib diisi.")
        else:
            if not (config.VALID_LAT[0] <= lat <= config.VALID_LAT[1]
                    and config.VALID_LON[0] <= lon <= config.VALID_LON[1]):
                errors.append("Koordinat berada di luar wilayah Kota Pematangsiantar.")

        tahun = data.get("tahun_berdiri")
        if not isinstance(tahun, int) or not (1900 <= tahun <= datetime.now().year):
            errors.append(f"Tahun berdiri harus antara 1900–{datetime.now().year}.")
        if not isinstance(data.get("jumlah_karyawan"), int) or data["jumlah_karyawan"] < 0:
            errors.append("Jumlah karyawan harus berupa angka ≥ 0.")
        if not isinstance(data.get("omzet"), (int, float)) or data["omzet"] < 0:
            errors.append("Omzet per bulan harus berupa angka ≥ 0.")
        return errors

    @staticmethod
    def _payload(data: dict[str, Any]) -> dict[str, Any]:
        return {
            "nama_usaha": str(data["nama_usaha"]).strip(),
            "pemilik": str(data["pemilik"]).strip(),
            "nik": str(data.get("nik") or "").strip(),
            "no_hp": str(data.get("no_hp") or "").strip(),
            "kategori_id": int(data["kategori_id"]),
            "kecamatan_id": int(data["kecamatan_id"]),
            "kelurahan_id": int(data["kelurahan_id"]),
            "alamat": str(data.get("alamat") or "").strip(),
            "latitude": float(data["latitude"]),
            "longitude": float(data["longitude"]),
            "skala": data["skala"],
            "status": data["status"],
            "tahun_berdiri": int(data["tahun_berdiri"]),
            "jumlah_karyawan": int(data["jumlah_karyawan"]),
            "omzet": float(data["omzet"]),
            "produk_unggulan": str(data.get("produk_unggulan") or "").strip(),
            "deskripsi": str(data.get("deskripsi") or "").strip(),
        }

    # ------------------------------------------------------------------ CRUD
    def save(self, data: dict[str, Any], user: User, umkm_id: Optional[int] = None) -> int:
        errors = self.validate(data)
        if errors:
            raise ValidationError(errors)
        payload = self._payload(data)
        if umkm_id:
            self.ctx.umkm_repo.update(umkm_id, payload)
            self.ctx.log_repo.add(user.username, "Memperbarui UMKM",
                                  f"Memperbarui data \"{payload['nama_usaha']}\"", user.id)
            return int(umkm_id)
        new_id = self.ctx.umkm_repo.create(payload)
        self.ctx.log_repo.add(user.username, "Menambah UMKM",
                              f"Menambahkan UMKM \"{payload['nama_usaha']}\"", user.id)
        return new_id

    def delete(self, umkm_id: int, user: User) -> None:
        umkm = self.ctx.umkm_repo.get(umkm_id)
        if umkm is None:
            raise ValidationError("Data UMKM tidak ditemukan.")
        self.ctx.umkm_repo.delete(umkm_id)
        self.ctx.log_repo.add(user.username, "Menghapus UMKM",
                              f"Menghapus data \"{umkm.nama_usaha}\"", user.id)

    def get(self, umkm_id: int) -> Optional[Umkm]:
        return self.ctx.umkm_repo.get(umkm_id)

    def list(self, filters: Optional[dict] = None, order: str = "nama",
             limit: Optional[int] = None, offset: int = 0) -> list[Umkm]:
        return self.ctx.umkm_repo.list(filters, order=order, limit=limit, offset=offset)

    def count(self, filters: Optional[dict] = None) -> int:
        return self.ctx.umkm_repo.count(filters)


# ---------------------------------------------------------------------------
# Dashboard & laporan
# ---------------------------------------------------------------------------
class DashboardService:
    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx

    def ringkasan(self, kecamatan_id: Optional[int] = None) -> dict[str, Any]:
        repo = self.ctx.umkm_repo
        filters: dict[str, Any] = {"kecamatan_id": kecamatan_id} if kecamatan_id else {}
        now = datetime.now()

        agg = repo.ringkas(filters)
        baru = repo.count_tahun(now.year, filters)
        baru_sebelumnya = repo.count_tahun(now.year - 1, filters)
        if baru_sebelumnya:
            delta = round((baru - baru_sebelumnya) / baru_sebelumnya * 100, 1)
        else:
            delta = 100.0 if baru else 0.0

        per_kecamatan = repo.per_kecamatan()
        per_kategori = [k for k in repo.per_kategori(filters) if k["jumlah"] > 0]
        per_skala = repo.per_skala(filters)

        tren_map = repo.tren_tahunan(filters)
        tahun_list = list(range(now.year - 4, now.year + 1))
        tren = [(tahun, tren_map.get(tahun, 0)) for tahun in tahun_list]
        sparkline = repo.tren_bulanan(8, filters)

        terbaru = repo.list(filters, order="terbaru", limit=5)
        unggulan = repo.list({**filters, "status": "Aktif"}, order="omzet", limit=5)
        logs = self.ctx.log_repo.recent(5)

        kecamatan_terdata = sum(1 for k in per_kecamatan if k["jumlah"] > 0)
        kecamatan_terpilih = None
        if kecamatan_id:
            kec = self.ctx.wilayah_repo.get_kecamatan(int(kecamatan_id))
            kecamatan_terpilih = kec.nama if kec else None

        return {
            "total": agg["total"],
            "aktif": agg["aktif"],
            "nonaktif": max(0, agg["total"] - agg["aktif"]),
            "omzet": agg["omzet"],
            "karyawan": agg["karyawan"],
            "baru": baru,
            "baru_sebelumnya": baru_sebelumnya,
            "delta": delta,
            "tahun": now.year,
            "kecamatan_terdata": kecamatan_terdata,
            "total_kecamatan": len(per_kecamatan),
            "total_kelurahan": self.ctx.wilayah_repo.count_kelurahan(),
            "kategori_terdata": len(per_kategori),
            "total_kategori": len(self.ctx.kategori_repo.list_all()),
            "per_kecamatan": per_kecamatan,
            "per_kategori": per_kategori,
            "per_skala": per_skala,
            "tren": tren,
            "sparkline": sparkline,
            "terbaru": terbaru,
            "unggulan": unggulan,
            "logs": logs,
            "kecamatan_terpilih": kecamatan_terpilih,
        }


class LaporanService:
    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx

    def rekap(self, kecamatan_id: Optional[int] = None,
              kategori_id: Optional[int] = None) -> dict[str, Any]:
        repo = self.ctx.umkm_repo
        filters: dict[str, Any] = {}
        if kecamatan_id:
            filters["kecamatan_id"] = int(kecamatan_id)
        if kategori_id:
            filters["kategori_id"] = int(kategori_id)
        agg = repo.ringkas(filters)
        rekap_kec = repo.rekap_per_kecamatan(kecamatan_id, kategori_id)
        rekap_kat = repo.rekap_per_kategori(kecamatan_id)
        skala_map = repo.per_skala(filters)
        rekap_skala = [(nama, skala_map.get(nama, 0)) for nama in config.SKALA_USAHA]
        detail = repo.list(filters, order="kecamatan")
        return {
            "total": agg["total"],
            "aktif": agg["aktif"],
            "omzet": agg["omzet"],
            "karyawan": agg["karyawan"],
            "rekap_kecamatan": rekap_kec,
            "rekap_kategori": rekap_kat,
            "rekap_skala": rekap_skala,
            "detail": detail,
            "kecamatan_id": kecamatan_id,
            "kategori_id": kategori_id,
        }


class SettingsService:
    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx

    def profil(self) -> dict[str, str]:
        return self.ctx.settings_repo.get_all()

    def simpan_profil(self, actor: User, nama_instansi: str, alamat: str,
                      kepala_dinas: str) -> None:
        if actor.role != "admin":
            raise ValidationError("Hanya administrator yang dapat mengubah profil instansi.")
        if len(nama_instansi.strip()) < 3:
            raise ValidationError("Nama instansi minimal 3 karakter.")
        self.ctx.settings_repo.set_many({
            "nama_instansi": nama_instansi.strip(),
            "alamat_instansi": alamat.strip(),
            "kepala_dinas": kepala_dinas.strip(),
        })
        self.ctx.log_repo.add(actor.username, "Ubah Pengaturan",
                              "Memperbarui profil instansi", actor.id)

    def backup(self, actor: User, destination: str | Path) -> Path:
        path = self.ctx.db.backup_to(destination)
        self.ctx.log_repo.add(actor.username, "Backup Database",
                              f"Mencadangkan database ke {Path(destination).name}", actor.id)
        return path

    def ukuran_database(self) -> int:
        try:
            return self.ctx.db.db_path.stat().st_size
        except OSError:
            return 0
