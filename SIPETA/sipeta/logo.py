"""Pembuat logo SIPETA.

Logo: gulungan peta yang terbuka setengah dengan siluet perbukitan,
pin lokasi, dan garis rute berwarna emas lembut.
Dibuat secara prosedural dengan Pillow sehingga tidak membutuhkan file biner.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

# Palet emas lembut
GOLD_DEEP = (201, 154, 60, 255)
GOLD_MID = (226, 190, 106, 255)
GOLD_SOFT = (240, 214, 144, 255)
GOLD_LIGHT = (251, 231, 174, 255)
CREAM = (255, 252, 242, 255)
CREAM_LINE = (238, 220, 174, 255)
INK_SHADOW = (18, 38, 42, 70)


def _lerp(a: float, b: float, t: float) -> int:
    return max(0, min(255, int(round(a + (b - a) * t))))


def _gradient(size: tuple[int, int], top: tuple[int, int, int],
              bottom: tuple[int, int, int]) -> Image.Image:
    """Gradient vertikal RGBA."""
    w, h = size
    grad = Image.new("RGBA", (w, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        color = tuple(_lerp(top[i], bottom[i], t) for i in range(3)) + (255,)
        for x in range(w):
            px[x, y] = color
    return grad


def _wave_polygon() -> list[tuple[int, int]]:
    """Bentuk lembaran peta dengan tepi bawah bergelombang."""
    pts: list[tuple[int, int]] = [(222, 318), (808, 318), (826, 742)]
    left, right = 826, 196
    steps = 40
    for i in range(1, steps + 1):
        x = right + (left - right) * (i / steps)
        y = 782 + 22 * math.sin((x - 196) / 58.0) - 6 * math.sin((x - 196) / 23.0)
        pts.append((int(x), int(y)))
    pts.extend([(196, 742), (222, 318)])
    return pts


def _draw_pin(layer: Image.Image, cx: int, cy: int, radius: int) -> None:
    """Siluet pin lokasi dengan gradient emas."""
    mask = Image.new("L", layer.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=255)
    tip_y = cy + int(radius * 2.15)
    md.polygon(
        [(cx - int(radius * 0.86), cy + int(radius * 0.42)),
         (cx + int(radius * 0.86), cy + int(radius * 0.42)),
         (cx, tip_y)],
        fill=255,
    )
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    grad = _gradient(layer.size, (251, 230, 172), (186, 139, 46))
    layer.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(layer)
    inner = int(radius * 0.46)
    d.ellipse((cx - inner, cy - inner, cx + inner, cy + inner), fill=CREAM)
    dot = int(radius * 0.20)
    d.ellipse((cx - dot, cy - dot, cx + dot, cy + dot), fill=GOLD_DEEP)


def build_logo(size: int = 512) -> Image.Image:
    """Bangun logo SIPETA lalu perkecil ke ukuran yang diminta."""
    s = 1024  # kanvas kerja resolusi tinggi
    base = Image.new("RGBA", (s, s), (0, 0, 0, 0))

    sheet_pts = _wave_polygon()

    # Bayangan lembut di belakang gulungan & lembaran
    shadow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon(sheet_pts, fill=INK_SHADOW)
    sd.rounded_rectangle((150, 228, 874, 360), radius=66, fill=INK_SHADOW)
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))

    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    canvas.alpha_composite(shadow, (0, 20))

    d = ImageDraw.Draw(canvas)

    # Lembaran peta (krem) + garis tepi emas
    d.polygon(sheet_pts, fill=CREAM)
    d.line(sheet_pts + [sheet_pts[0]], fill=(226, 197, 130, 255), width=7, joint="curve")

    # Bingkai dalam lembaran
    inner_pts = [(246, 372), (790, 372), (800, 720)]
    for i in range(1, 25):
        x = 800 - (800 - 214) * (i / 25)
        y = 742 + 16 * math.sin((x - 214) / 58.0) - 4 * math.sin((x - 214) / 23.0)
        inner_pts.append((int(x), int(y)))
    inner_pts.extend([(214, 372)])
    d.line(inner_pts, fill=(243, 230, 196, 255), width=5, joint="curve")

    # Siluet perbukitan lembut di bagian bawah lembaran
    hill_layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hill_layer)
    hills = [
        (230, 760), (320, 664), (390, 708), (468, 610), (560, 700),
        (640, 640), (730, 706), (796, 660), (806, 760), (230, 760),
    ]
    hd.polygon(hills, fill=(238, 214, 158, 190))
    # Siluet gedung kota halus
    buildings = [
        (286, 692, 322, 760), (330, 708, 362, 760), (368, 676, 404, 760),
        (648, 700, 684, 760), (690, 686, 722, 760), (728, 712, 762, 760),
    ]
    for (x1, y1, x2, y2) in buildings:
        hd.rectangle((x1, y1, x2, y2), fill=(226, 198, 132, 170))
        hd.pieslice((x1 - 2, y1 - 14, x2 + 2, y1 + 16), 180, 360, fill=(226, 198, 132, 170))
    canvas.alpha_composite(hill_layer)

    # Garis rute putus-putus & titik tujuan
    dots = [(300, 640), (346, 604), (392, 586), (440, 600), (610, 678),
            (662, 690), (724, 700)]
    for i, (x, y) in enumerate(dots):
        r = 7 if i not in (0, len(dots) - 1) else 11
        d.ellipse((x - r, y - r, x + r, y + r), fill=(214, 178, 96, 255))
    d.ellipse((706, 681, 748, 723), outline=(214, 178, 96, 255), width=7)

    # Pin lokasi utama bergradasi emas
    _draw_pin(canvas, 508, 520, 92)

    # Gulungan peta di bagian atas
    d.rounded_rectangle((150, 226, 874, 358), radius=66, fill=GOLD_MID,
                        outline=GOLD_DEEP, width=7)
    d.rounded_rectangle((172, 240, 852, 288), radius=24, fill=GOLD_LIGHT)
    d.rounded_rectangle((172, 322, 852, 344), radius=11, fill=(220, 182, 96, 255))

    # Balutan pita emas halus pada gulungan
    d.rounded_rectangle((612, 218, 672, 366), radius=16, fill=(250, 233, 184, 255),
                        outline=(208, 168, 78, 255), width=6)
    d.line((632, 238, 632, 346), fill=(240, 214, 144, 255), width=5)
    d.line((652, 238, 652, 346), fill=(240, 214, 144, 255), width=5)

    # Ujung gulungan kiri (spiral)
    d.ellipse((128, 224, 224, 360), fill=GOLD_MID, outline=GOLD_DEEP, width=7)
    d.ellipse((146, 248, 206, 336), fill=GOLD_LIGHT)
    d.ellipse((160, 272, 192, 312), fill=(226, 190, 106, 255))
    d.ellipse((168, 284, 184, 300), fill=GOLD_LIGHT)

    # Ujung gulungan kanan
    d.ellipse((828, 224, 896, 360), fill=GOLD_MID, outline=GOLD_DEEP, width=7)
    d.ellipse((848, 266, 874, 318), fill=(214, 175, 86, 255))

    # Kilau kecil di sudut
    for (x, y, r) in [(872, 196, 13), (132, 452, 10), (890, 470, 8)]:
        d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=(246, 218, 146, 210))

    resample = getattr(Image, "Resampling", Image).LANCZOS
    return canvas.resize((size, size), resample)


def ensure_logo(assets_dir: Path, size: int = 512) -> Path:
    """Pastikan file logo tersedia di folder assets."""
    assets_dir.mkdir(parents=True, exist_ok=True)
    path = assets_dir / "logo.png"
    if not path.exists():
        build_logo(size).save(path)
    return path


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "logo.png"
    ensure_logo(out.parent)
    # Pratinjau di latar putih & teal
    logo = Image.open(out).convert("RGBA")
    preview = Image.new("RGBA", (1100, 560), (255, 255, 255, 255))
    preview.paste(logo, (20, 24), logo)
    teal = Image.new("RGBA", (540, 560), (32, 162, 160, 255))
    teal.paste(logo, (14, 24), logo)
    preview.paste(teal, (560, 0))
    preview.save(out.parent.parent / "screenshots" / "logo_preview.png")
    print("Logo dibuat:", out)
