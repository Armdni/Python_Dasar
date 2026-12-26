"""Komponen peta interaktif cerdas (tkintermapview + fallback canvas offline).

Fitur:
- Menggunakan tkintermapview (OpenStreetMap / Google Peta / Satelit / CartoDB) jika tersedia.
- Otomatis fallback ke Peta Skematik Interaktif Kota Pematangsiantar bila offline / library tidak ada.
- Marker lingkaran berwarna sesuai kategori usaha (di-cache dengan Pillow agar tajam & ringan).
- Mendukung klik peta untuk memilih koordinat, fokus lokasi, dan menggambar lingkaran radius Haversine.
"""

from __future__ import annotations

import math
import tkinter as tk
from typing import Callable, Dict, List, Optional, Tuple

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

import config
from models.umkm import UMKM
from utils.theme import ThemeManager

try:
    import tkintermapview

    HAS_MAPVIEW = True
except Exception:
    tkintermapview = None  # type: ignore[assignment]
    HAS_MAPVIEW = False


class SmartMapPanel(ctk.CTkFrame):
    """Panel peta interaktif serbaguna untuk Dashboard, Halaman Peta, dan Map Picker."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        theme: ThemeManager,
        height: int = 380,
        interactive: bool = True,
        tile_name: str = "OpenStreetMap",
        on_marker_click: Optional[Callable[[UMKM], None]] = None,
        on_map_click: Optional[Callable[[float, float], None]] = None,
        show_badge: bool = True,
        force_offline: bool = False,
    ) -> None:
        super().__init__(master, fg_color="transparent", height=height)
        self._theme = theme
        self._interactive = interactive
        self._on_marker_click = on_marker_click
        self._on_map_click = on_map_click
        self._tile_name = tile_name
        self._icon_cache: Dict[str, ImageTk.PhotoImage] = {}
        self._markers: List[object] = []
        self._items: List[UMKM] = []
        self._radius_circle: Optional[Tuple[float, float, float]] = None
        self._radius_polygon: Optional[object] = None
        self._pick_marker: Optional[object] = None
        self._pick_coords: Optional[Tuple[float, float]] = None
        self._center: Tuple[float, float] = (config.DEFAULT_LAT, config.DEFAULT_LNG)
        self._zoom: int = config.DEFAULT_ZOOM
        self._using_mapview: bool = False
        self._is_map_widget: bool = True  # Dipakai SmoothScrollController

        self._map_widget: Optional[object] = None
        self._canvas: Optional[tk.Canvas] = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        if HAS_MAPVIEW and not force_offline:
            try:
                self._map_widget = tkintermapview.TkinterMapView(
                    self,
                    corner_radius=12,
                    height=height,
                )
                self._map_widget._is_map_widget = True  # type: ignore[attr-defined]
                self._map_widget.grid(row=0, column=0, sticky="nsew")
                url = config.TILE_SERVERS.get(tile_name, config.TILE_SERVERS["OpenStreetMap"])
                self._map_widget.set_tile_server(url, max_zoom=19)
                self._map_widget.set_position(self._center[0], self._center[1])
                self._map_widget.set_zoom(self._zoom)
                if self._on_map_click:
                    self._map_widget.add_left_click_map_command(self._handle_map_click)
                self._using_mapview = True
            except Exception:
                self._using_mapview = False

        if not self._using_mapview:
            c = self._theme.colors
            self._canvas = tk.Canvas(
                self,
                height=height,
                bg=c["map_land"],
                highlightthickness=1,
                highlightbackground=c["border"],
                cursor="crosshair" if on_map_click else "arrow",
            )
            self._canvas._is_map_widget = True  # type: ignore[attr-defined]
            self._canvas.grid(row=0, column=0, sticky="nsew")
            self._canvas.bind("<Configure>", lambda _e: self._redraw_canvas())
            if self._on_map_click:
                self._canvas.bind("<Button-1>", self._handle_canvas_click)

        if show_badge:
            mode_text = "Peta Live • OpenStreetMap" if self._using_mapview else "Mode Peta Skematik Offline"
            self._badge = ctk.CTkLabel(
                self,
                text=f"  {mode_text}  ",
                font=(config.FONT_FAMILY, 9, "bold"),
                fg_color="#0F172A",
                text_color="#FFFFFF",
                corner_radius=8,
                height=22,
            )
            self._badge.place(relx=0.985, rely=0.03, anchor="ne")

    @property
    def is_live_map(self) -> bool:
        return self._using_mapview

    def _get_pin_icon(self, color_hex: str, size: int = 24, highlight: bool = False) -> ImageTk.PhotoImage:
        key = f"{color_hex}_{size}_{highlight}"
        if key in self._icon_cache:
            return self._icon_cache[key]
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        pad = 2
        if highlight:
            draw.ellipse([0, 0, size - 1, size - 1], fill=color_hex + "55")
            pad = 4
        draw.ellipse(
            [pad, pad, size - pad - 1, size - pad - 1],
            fill=color_hex,
            outline="#FFFFFF",
            width=2,
        )
        photo = ImageTk.PhotoImage(img)
        self._icon_cache[key] = photo
        return photo

    def set_tile_server(self, tile_name: str) -> None:
        self._tile_name = tile_name
        if self._using_mapview and self._map_widget is not None:
            url = config.TILE_SERVERS.get(tile_name, config.TILE_SERVERS["OpenStreetMap"])
            try:
                self._map_widget.set_tile_server(url, max_zoom=19)
            except Exception:
                pass
            if hasattr(self, "_badge"):
                self._badge.configure(text=f"  Peta Live • {tile_name}  ")

    def set_position(self, lat: float, lng: float, zoom: Optional[int] = None) -> None:
        self._center = (lat, lng)
        if zoom is not None:
            self._zoom = zoom
        if self._using_mapview and self._map_widget is not None:
            self._map_widget.set_position(lat, lng)
            if zoom is not None:
                self._map_widget.set_zoom(zoom)
        else:
            self._redraw_canvas()

    def set_zoom(self, zoom: int) -> None:
        self._zoom = max(10, min(19, int(zoom)))
        if self._using_mapview and self._map_widget is not None:
            self._map_widget.set_zoom(self._zoom)
        else:
            self._redraw_canvas()

    def set_on_map_click(self, callback: Optional[Callable[[float, float], None]]) -> None:
        self._on_map_click = callback
        if not self._using_mapview and self._canvas is not None:
            if callback:
                self._canvas.bind("<Button-1>", self._handle_canvas_click)
                self._canvas.configure(cursor="crosshair")

    def clear_markers(self) -> None:
        if self._using_mapview and self._map_widget is not None:
            for m in self._markers:
                try:
                    m.delete()
                except Exception:
                    pass
            self._markers.clear()
        self._items = []
        if not self._using_mapview:
            self._redraw_canvas()

    def display_umkm(self, items: List[UMKM], show_labels: bool = True) -> None:
        self.clear_markers()
        self._items = list(items)
        if self._using_mapview and self._map_widget is not None:
            for item in items:
                color = item.kategori_warna or "#0D9488"
                icon = self._get_pin_icon(color, size=22)
                label = item.nama_usaha if (show_labels and len(items) <= 20) else ""
                marker = self._map_widget.set_marker(
                    item.latitude,
                    item.longitude,
                    text=label,
                    icon=icon,
                    icon_anchor="center",
                    font=(config.FONT_FAMILY, 9, "bold"),
                    text_color="#0F172A",
                    command=lambda _m, u=item: self._handle_marker_click(u),
                )
                self._markers.append(marker)
        else:
            self._redraw_canvas()

    def set_pick_marker(self, lat: float, lng: float, label: str = "Titik Terpilih") -> None:
        self._pick_coords = (lat, lng)
        if self._using_mapview and self._map_widget is not None:
            if self._pick_marker is not None:
                try:
                    self._pick_marker.delete()
                except Exception:
                    pass
            icon = self._get_pin_icon("#EF4444", size=30, highlight=True)
            self._pick_marker = self._map_widget.set_marker(
                lat,
                lng,
                text=label,
                icon=icon,
                icon_anchor="center",
                font=(config.FONT_FAMILY, 9, "bold"),
                text_color="#B91C1C",
            )
        else:
            self._redraw_canvas()

    def draw_radius(self, lat: float, lng: float, radius_km: float) -> None:
        """Gambar lingkaran analisis radius (km) berbasis aproximasi koordinat bumi."""
        self.clear_radius()
        self._radius_circle = (lat, lng, radius_km)
        if self._using_mapview and self._map_widget is not None:
            points: List[Tuple[float, float]] = []
            lat_rad = math.radians(lat)
            for deg in range(0, 360, 10):
                ang = math.radians(deg)
                dlat = (radius_km / 111.32) * math.cos(ang)
                dlng = (radius_km / (111.32 * max(0.2, math.cos(lat_rad)))) * math.sin(ang)
                points.append((lat + dlat, lng + dlng))
            self._radius_polygon = self._map_widget.set_polygon(
                points,
                outline_color="#0D9488",
                fill_color="",
                border_width=3,
            )
        else:
            self._redraw_canvas()

    def clear_radius(self) -> None:
        self._radius_circle = None
        if self._using_mapview and self._radius_polygon is not None:
            try:
                self._radius_polygon.delete()
            except Exception:
                pass
            self._radius_polygon = None
        if not self._using_mapview:
            self._redraw_canvas()

    def _handle_marker_click(self, umkm: UMKM) -> None:
        if self._on_marker_click:
            self._on_marker_click(umkm)

    def _handle_map_click(self, coords: Tuple[float, float]) -> None:
        if self._on_map_click:
            self._on_map_click(float(coords[0]), float(coords[1]))

    # --- Fallback Peta Skematik Interaktif Offline ---
    def _geo_bounds(self) -> Tuple[float, float, float, float]:
        # Area fokus Kota Pematangsiantar
        return (2.905, 3.005, 99.018, 99.108)

    def _latlng_to_xy(self, lat: float, lng: float, w: int, h: int) -> Tuple[float, float]:
        lat_min, lat_max, lng_min, lng_max = self._geo_bounds()
        pad = 24
        x = pad + ((lng - lng_min) / (lng_max - lng_min)) * max(1, w - 2 * pad)
        y = pad + ((lat_max - lat) / (lat_max - lat_min)) * max(1, h - 2 * pad)
        return x, y

    def _xy_to_latlng(self, x: float, y: float, w: int, h: int) -> Tuple[float, float]:
        lat_min, lat_max, lng_min, lng_max = self._geo_bounds()
        pad = 24
        lng = lng_min + ((x - pad) / max(1, w - 2 * pad)) * (lng_max - lng_min)
        lat = lat_max - ((y - pad) / max(1, h - 2 * pad)) * (lat_max - lat_min)
        return round(lat, 6), round(lng, 6)

    def _handle_canvas_click(self, event: tk.Event) -> None:
        if self._canvas is None:
            return
        # Cek apakah klik mengenai marker UMKM
        clicked = self._canvas.find_overlapping(event.x - 9, event.y - 9, event.x + 9, event.y + 9)
        for cid in reversed(clicked):
            tags = self._canvas.gettags(cid)
            for tag in tags:
                if tag.startswith("umkm_idx:"):
                    idx = int(tag.split(":")[1])
                    if 0 <= idx < len(self._items):
                        self._handle_marker_click(self._items[idx])
                        return
        if self._on_map_click:
            w = self._canvas.winfo_width() or 600
            h = self._canvas.winfo_height() or 400
            lat, lng = self._xy_to_latlng(event.x, event.y, w, h)
            self._on_map_click(lat, lng)

    def _redraw_canvas(self) -> None:
        if self._canvas is None:
            return
        cv = self._canvas
        c = self._theme.colors
        w = max(cv.winfo_width(), 200)
        h = max(cv.winfo_height(), 160)
        cv.delete("all")
        cv.configure(bg=c["map_land"], highlightbackground=c["border"])

        # Grid halus koordinat
        for i in range(1, 6):
            gx = i * w / 6
            gy = i * h / 6
            cv.create_line(gx, 0, gx, h, fill=c["border"], width=1, dash=(2, 4))
            cv.create_line(0, gy, w, gy, fill=c["border"], width=1, dash=(2, 4))

        # Ilustrasi koridor jalan utama Kota Pematangsiantar (Medan-Merdeka-Parapat & Sisingamangaraja)
        main_corridors = [
            [(2.998, 99.095), (2.980, 99.070), (2.960, 99.064), (2.948, 99.063), (2.920, 99.058), (2.910, 99.055)],
            [(2.946, 99.025), (2.952, 99.044), (2.960, 99.064), (2.963, 99.080), (2.969, 99.096)],
            [(2.976, 99.056), (2.966, 99.074), (2.955, 99.082), (2.936, 99.075)],
        ]
        for path in main_corridors:
            pts = []
            for lat, lng in path:
                px, py = self._latlng_to_xy(lat, lng, w, h)
                pts.extend([px, py])
            cv.create_line(*pts, fill=c["map_road"], width=6, smooth=True, capstyle="round")

        # Label kecamatan referensi
        kec_labels = [
            ("Siantar Barat", 2.962, 99.053),
            ("Siantar Timur", 2.964, 99.082),
            ("Siantar Utara", 2.979, 99.064),
            ("Siantar Selatan", 2.946, 99.065),
            ("Siantar Marihat", 2.933, 99.079),
            ("Siantar Marimbun", 2.919, 99.062),
            ("Siantar Sitalasari", 2.943, 99.035),
            ("Siantar Martoba", 2.992, 99.084),
        ]
        for nama, lat, lng in kec_labels:
            px, py = self._latlng_to_xy(lat, lng, w, h)
            cv.create_text(px, py, text=nama, fill=c["text_muted"], font=(config.FONT_FAMILY, 8, "bold"))

        # Gambar lingkaran radius jika aktif
        if self._radius_circle:
            rlat, rlng, rkm = self._radius_circle
            cx, cy = self._latlng_to_xy(rlat, rlng, w, h)
            dlat = rkm / 111.32
            ex, ey = self._latlng_to_xy(rlat + dlat, rlng, w, h)
            rpx = abs(cy - ey)
            cv.create_oval(
                cx - rpx, cy - rpx, cx + rpx, cy + rpx,
                outline=c["primary"], width=2, dash=(5, 4),
            )

        # Gambar titik UMKM
        for idx, item in enumerate(self._items):
            px, py = self._latlng_to_xy(item.latitude, item.longitude, w, h)
            col = item.kategori_warna or "#0D9488"
            r = 7
            cv.create_oval(
                px - r, py - r, px + r, py + r,
                fill=col, outline="#FFFFFF", width=2,
                tags=(f"umkm_idx:{idx}",),
            )

        # Marker titik pilihan
        if self._pick_coords:
            px, py = self._latlng_to_xy(self._pick_coords[0], self._pick_coords[1], w, h)
            cv.create_oval(px - 11, py - 11, px + 11, py + 11, outline="#EF4444", width=2)
            cv.create_oval(px - 5, py - 5, px + 5, py + 5, fill="#EF4444", outline="#FFFFFF", width=2)

    def apply_theme(self) -> None:
        if not self._using_mapview:
            self._redraw_canvas()
