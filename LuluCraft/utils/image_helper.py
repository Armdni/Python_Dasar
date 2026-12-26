"""Utilitas pemuatan gambar Pillow -> CustomTkinter dengan crop halus dan rounded corner."""
from __future__ import annotations

import os
from typing import Dict, Tuple

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps

_IMG_CACHE: Dict[Tuple, ctk.CTkImage] = {}


def _round_corners(img: Image.Image, radius: int) -> Image.Image:
    if radius <= 0:
        return img
    rgba = img.convert("RGBA")
    w, h = rgba.size
    scale = 2
    mask = Image.new("L", (w * scale, h * scale), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle(
        (0, 0, w * scale - 1, h * scale - 1),
        radius=radius * scale,
        fill=255,
    )
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)
    rgba.putalpha(mask)
    return rgba


def _placeholder(size: Tuple[int, int], color: Tuple[int, int, int] = (232, 224, 211)) -> Image.Image:
    return Image.new("RGBA", size, color + (255,))


def load_ctk_image(path: str, size: Tuple[int, int], radius: int = 0) -> ctk.CTkImage:
    """Memuat gambar persegi/fit dengan caching otomatis."""
    size = (max(1, int(size[0])), max(1, int(size[1])))
    key = ("fit", path, size, radius)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    if path and os.path.exists(path):
        with Image.open(path) as raw:
            im = raw.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
    else:
        im = _placeholder(size)
    if radius > 0:
        im = _round_corners(im, radius)
    ctk_img = ctk.CTkImage(light_image=im, dark_image=im, size=size)
    _IMG_CACHE[key] = ctk_img
    return ctk_img


def load_cover_ctk_image(
    path: str,
    size: Tuple[int, int],
    radius: int = 0,
    centering: Tuple[float, float] = (0.5, 0.5),
) -> ctk.CTkImage:
    """Memuat gambar menggunakan mode cover (crop proporsional tanpa distorsi)."""
    size = (max(1, int(size[0])), max(1, int(size[1])))
    key = ("cover", path, size, radius, centering)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    if path and os.path.exists(path):
        with Image.open(path) as raw:
            im = ImageOps.fit(
                raw.convert("RGBA"),
                size,
                method=Image.Resampling.LANCZOS,
                centering=centering,
            )
    else:
        im = _placeholder(size)
    if radius > 0:
        im = _round_corners(im, radius)
    ctk_img = ctk.CTkImage(light_image=im, dark_image=im, size=size)
    _IMG_CACHE[key] = ctk_img
    return ctk_img


def load_circle_ctk_image(
    path: str,
    diameter: int,
    border_color: str | None = None,
    border_width: int = 0,
) -> ctk.CTkImage:
    """Memuat gambar yang dipotong bulat sempurna dengan anti-aliasing."""
    diameter = max(1, int(diameter))
    key = ("circle", path, diameter, border_color, border_width)
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    scale = 2
    d = diameter * scale
    if path and os.path.exists(path):
        with Image.open(path) as raw:
            im = ImageOps.fit(raw.convert("RGBA"), (d, d), method=Image.Resampling.LANCZOS)
    else:
        im = _placeholder((d, d))
    mask = Image.new("L", (d, d), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    if border_color and border_width > 0:
        od = ImageDraw.Draw(out)
        bw = border_width * scale
        od.ellipse(
            (bw // 2, bw // 2, d - bw // 2 - 1, d - bw // 2 - 1),
            outline=border_color,
            width=bw,
        )
    out = out.resize((diameter, diameter), Image.Resampling.LANCZOS)
    ctk_img = ctk.CTkImage(light_image=out, dark_image=out, size=(diameter, diameter))
    _IMG_CACHE[key] = ctk_img
    return ctk_img
