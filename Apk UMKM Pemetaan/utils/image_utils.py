"""Utilitas pemrosesan gambar & pembuat aset visual (logo & placeholder) menggunakan Pillow."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image, ImageDraw, ImageOps

import config


def generate_app_assets() -> Tuple[Path, Path]:
    """Buat logo modern dan gambar placeholder UMKM jika belum tersedia."""
    logo_path = config.ASSETS_DIR / "logo.png"
    placeholder_path = config.ASSETS_DIR / "placeholder_umkm.png"

    if not logo_path.exists():
        size = 256
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Latar rounded square gradien emerald-teal
        draw.rounded_rectangle([8, 8, size - 8, size - 8], radius=56, fill=(13, 148, 136, 255))
        draw.rounded_rectangle([20, 20, size - 20, size - 20], radius=44, outline=(94, 234, 212, 120), width=4)

        # Bentuk pin peta modern
        pin_cx, pin_cy = size // 2, 108
        pin_r = 52
        draw.ellipse(
            [pin_cx - pin_r, pin_cy - pin_r, pin_cx + pin_r, pin_cy + pin_r],
            fill=(255, 255, 255, 255),
        )
        draw.polygon(
            [(pin_cx - 42, pin_cy + 26), (pin_cx + 42, pin_cy + 26), (pin_cx, 206)],
            fill=(255, 255, 255, 255),
        )
        # Ikon toko / titik dalam pin
        draw.ellipse(
            [pin_cx - 26, pin_cy - 26, pin_cx + 26, pin_cy + 26],
            fill=(15, 23, 42, 255),
        )
        draw.ellipse(
            [pin_cx - 10, pin_cy - 10, pin_cx + 10, pin_cy + 10],
            fill=(20, 184, 166, 255),
        )
        # Bayangan elips di bawah pin
        draw.ellipse([86, 204, 170, 222], fill=(15, 23, 42, 70))
        img.save(logo_path)

    if not placeholder_path.exists():
        w, h = 420, 260
        img = Image.new("RGBA", (w, h), (226, 232, 240, 255))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([14, 14, w - 14, h - 14], radius=18, fill=(241, 245, 249, 255), outline=(203, 213, 225, 255), width=2)
        # Siluet toko sederhana
        cx, cy = w // 2, h // 2 - 8
        draw.rectangle([cx - 56, cy - 10, cx + 56, cy + 44], fill=(148, 163, 184, 255))
        draw.polygon([(cx - 66, cy - 10), (cx + 66, cy - 10), (cx + 50, cy - 42), (cx - 50, cy - 42)], fill=(13, 148, 136, 255))
        draw.rectangle([cx - 18, cy + 8, cx + 18, cy + 44], fill=(241, 245, 249, 255))
        draw.rectangle([cx - 44, cy + 4, cx - 26, cy + 24], fill=(226, 232, 240, 255))
        draw.rectangle([cx + 26, cy + 4, cx + 44, cy + 24], fill=(226, 232, 240, 255))
        draw.text((w // 2 - 64, h - 52), "Belum ada foto usaha", fill=(100, 116, 139, 255))
        img.save(placeholder_path)

    return logo_path, placeholder_path


def save_umkm_photo(source_path: str | Path, kode_umkm: str) -> str:
    """Salin dan kompres foto usaha ke folder data/uploads agar portabel."""
    src = Path(source_path)
    if not src.exists():
        raise FileNotFoundError(f"File foto tidak ditemukan: {src}")
    safe_kode = "".join(ch for ch in kode_umkm if ch.isalnum() or ch in ("-", "_")) or "umkm"
    dest_name = f"{safe_kode}_{src.stem[:20]}.jpg"
    dest = config.UPLOADS_DIR / dest_name
    try:
        with Image.open(src) as img:
            rgb = img.convert("RGB")
            rgb.thumbnail((960, 720))
            rgb.save(dest, format="JPEG", quality=85, optimize=True)
    except Exception:
        shutil.copy2(src, dest)
    return str(dest.relative_to(config.BASE_DIR))


def load_resized_image(
    path: str | Path | None,
    size: Tuple[int, int],
    rounded: bool = False,
) -> Optional[Image.Image]:
    """Muat gambar (relatif ke BASE_DIR atau absolut) dan ubah ukurannya dengan rapi."""
    target: Optional[Path] = None
    if path:
        p = Path(path)
        if not p.is_absolute():
            p = config.BASE_DIR / p
        if p.exists():
            target = p
    if target is None:
        _, placeholder = generate_app_assets()
        target = placeholder

    try:
        with Image.open(target) as img:
            img = img.convert("RGBA")
            fitted = ImageOps.fit(img, size, method=Image.Resampling.LANCZOS)
            if rounded:
                mask = Image.new("L", size, 0)
                draw = ImageDraw.Draw(mask)
                draw.rounded_rectangle([0, 0, size[0], size[1]], radius=14, fill=255)
                fitted.putalpha(mask)
            return fitted
    except Exception:
        return None
