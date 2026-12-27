"""Komponen UI kustom SIPETA: grafik, peta interaktif, badge, dan kartu."""

from __future__ import annotations

import math
import tkinter as tk
from typing import Any, Callable, Optional

import customtkinter as ctk

from .. import config, seed
from ..theme import C, font, font_family
from ..utils import format_angka, truncate


# ---------------------------------------------------------------------------
# Helper gambar & widget kecil
# ---------------------------------------------------------------------------
def canvas_font(size: int = 9, weight: str = "normal") -> tuple:
    return (font_family(), size, weight)


def round_rect(canvas: tk.Canvas, x1: float, y1: float, x2: float, y2: float,
               radius: float = 8, **kwargs: Any) -> int:
    """Gambar persegi panjang bersudut bulat di atas Canvas."""
    r = max(0.0, min(radius, abs(x2 - x1) / 2, abs(y2 - y1) / 2))
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, splinesteps=12, **kwargs)


def nice_ceiling(max_val: float, ticks: int = 4) -> float:
    """Skala maksimum yang 'bulat' untuk sumbu grafik."""
    if max_val <= 0:
        return 1
    raw = max_val / ticks
    exp = 10 ** math.floor(math.log10(raw))
    step = exp
    for multiplier in (1, 2, 2.5, 5, 10):
        if raw <= multiplier * exp:
            step = multiplier * exp
            break
    if step >= 1:
        step = int(math.ceil(step))
    return step * ticks


def make_card(parent: Any, **kwargs: Any) -> ctk.CTkFrame:
    """Kartu putih dengan sudut membulat dan garis tepi halus."""
    kwargs.setdefault("fg_color", C["card"])
    kwargs.setdefault("corner_radius", 18)
    kwargs.setdefault("border_width", 1)
    kwargs.setdefault("border_color", C["border"])
    return ctk.CTkFrame(parent, **kwargs)


def make_pill(parent: Any, text: str, fg: str, text_color: str,
              font_size: int = 11, min_width: int = 0) -> ctk.CTkLabel:
    width = max(min_width, int(len(text) * font_size * 0.62) + 22)
    return ctk.CTkLabel(
        parent, text=text, fg_color=fg, text_color=text_color,
        corner_radius=10, height=24, width=width,
        font=font(font_size, "bold"),
    )


def make_avatar(parent: Any, text: str, color: str, size: int = 40,
                font_size: int = 13, text_color: str = "#FFFFFF") -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent, text=text, fg_color=color, text_color=text_color,
        corner_radius=size // 2, width=size, height=size,
        font=font(font_size, "bold"),
    )


def status_pill(parent: Any, status: str, **kwargs: Any) -> ctk.CTkLabel:
    if status == "Aktif":
        return make_pill(parent, status, C["green_soft"], C["green_text"], **kwargs)
    return make_pill(parent, status, C["red_soft"], C["red_text"], **kwargs)


def skala_pill(parent: Any, skala: str, **kwargs: Any) -> ctk.CTkLabel:
    from ..theme import SKALA_COLORS
    bg, fg = SKALA_COLORS.get(skala, (C["primary_soft"], C["primary_dark"]))
    return make_pill(parent, skala, bg, fg, **kwargs)


# ---------------------------------------------------------------------------
# Basis grafik canvas
# ---------------------------------------------------------------------------
class ChartCanvas(tk.Canvas):
    """Kelas dasar grafik berbasis tk.Canvas yang responsif."""

    def __init__(self, master: Any, height: int = 240, bg: str | None = None,
                 **kwargs: Any) -> None:
        super().__init__(master, height=height, bg=bg or C["card"],
                         highlightthickness=0, bd=0, **kwargs)
        self._data: Any = None
        self._hover: Optional[int] = None
        self._hover_pos: tuple[int, int] = (0, 0)
        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Motion>", self._handle_motion)
        self.bind("<Leave>", self._handle_leave)

    def set_data(self, data: Any) -> None:
        self._data = data
        self._hover = None
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if not self._data or width < 40 or height < 40:
            return
        try:
            self._draw(width, height)
        except tk.TclError:
            pass

    def _draw(self, width: int, height: int) -> None:  # pragma: no cover
        pass

    def _handle_motion(self, event: tk.Event) -> None:  # pragma: no cover
        pass

    def _handle_leave(self, _event: tk.Event) -> None:
        if self._hover is not None:
            self._hover = None
            self._redraw()


# ---------------------------------------------------------------------------
# Grafik batang
# ---------------------------------------------------------------------------
class BarChartCanvas(ChartCanvas):
    """Grafik batang vertikal dengan tooltip dan sorotan bar."""

    def __init__(self, master: Any, height: int = 250, **kwargs: Any) -> None:
        super().__init__(master, height=height, **kwargs)
        self._hit: Optional[tuple[float, float, float, float, int, int]] = None

    def _draw(self, width: int, height: int) -> None:
        data = self._data or []
        pad_l, pad_r, pad_t, pad_b = 46, 14, 26, 40
        x0, x1 = pad_l, width - pad_r
        y0, y1 = pad_t, height - pad_b
        plot_w = max(1, x1 - x0)
        plot_h = max(1, y1 - y0)
        top_val = nice_ceiling(max((d["value"] for d in data), default=0), 4)

        for i in range(5):
            y = y1 - plot_h * i / 4
            self.create_line(x0, y, x1, y, fill="#EDF6F8", width=1)
            self.create_text(x0 - 8, y, text=format_angka(top_val * i / 4),
                             anchor="e", fill=C["muted"], font=canvas_font(8))
        self.create_line(x0, y1, x1, y1, fill=C["border"], width=1)

        n = len(data)
        if n == 0:
            self.create_text(width / 2, height / 2, text="Belum ada data",
                             fill=C["muted"], font=canvas_font(10))
            self._hit = None
            return
        slot = plot_w / n
        bar_w = min(34, max(14, slot * 0.48))
        self._hit = (x0, x1, y0 - 8, y1 + 6, n, slot)
        hover = self._hover if (self._hover is not None and 0 <= self._hover < n) else None
        max_index = max(range(n), key=lambda i: data[i]["value"])

        for i, item in enumerate(data):
            cx = x0 + slot * (i + 0.5)
            bx1, bx2 = cx - bar_w / 2, cx + bar_w / 2
            round_rect(self, bx1, y0, bx2, y1, 7, fill="#F1F8FA", outline="")
            value = item["value"]
            bar_h = plot_h * value / top_val if top_val else 0
            top = y1 - bar_h
            highlight = (i == hover) or (
                hover is None and (item.get("highlight") or i == max_index)
            )
            if bar_h > 0.5:
                color = C["yellow"] if highlight else "#C9E8F1"
                round_rect(self, bx1, top, bx2, y1, 7, fill=color, outline="")
            else:
                top = y1 - 2
            self.create_text(
                cx, max(top - 11, 11), text=format_angka(value),
                fill=C["navy"] if highlight else C["muted"],
                font=canvas_font(9, "bold" if highlight else "normal"),
            )
            self.create_text(cx, y1 + 16, text=item["label"], fill=C["muted"],
                             font=canvas_font(8))

        if hover is not None:
            self._draw_tooltip(x0 + slot * (hover + 0.5), data[hover], width, height, top_val)

    def _draw_tooltip(self, cx: float, item: dict, width: int, height: int,
                      top_val: float) -> None:
        label = item.get("full") or item["label"]
        nilai = f"{format_angka(item['value'])} UMKM"
        box_w = max(len(label) * 6.8, len(nilai) * 6.4) + 26
        box_h = 46
        bx = min(max(6, cx - box_w / 2), width - box_w - 6)
        by = 6
        round_rect(self, bx, by, bx + box_w, by + box_h, 10, fill=C["navy"], outline="")
        self.create_text(bx + 12, by + 15, text=label, anchor="w",
                         fill="#FFFFFF", font=canvas_font(9, "bold"))
        self.create_text(bx + 12, by + 32, text=nilai, anchor="w",
                         fill="#CFE0F0", font=canvas_font(8))

    def _handle_motion(self, event: tk.Event) -> None:
        if not self._hit:
            return
        x0, x1, y_min, y_max, n, slot = self._hit
        idx = None
        if x0 <= event.x <= x1 and y_min <= event.y <= y_max:
            idx = int((event.x - x0) / slot)
            idx = min(max(idx, 0), n - 1)
        if idx != self._hover:
            self._hover = idx
            self._hover_pos = (event.x, event.y)
            self._redraw()
        self.configure(cursor="hand2" if idx is not None else "")


# ---------------------------------------------------------------------------
# Grafik donat
# ---------------------------------------------------------------------------
class DonutChartCanvas(ChartCanvas):
    """Grafik donat dengan legenda di sisi kanan."""

    def _draw(self, width: int, height: int) -> None:
        data = self._data or []
        total = sum(d["value"] for d in data)
        diameter = max(96, min(height - 34, width * 0.46))
        cx = 16 + diameter / 2
        cy = height / 2
        ring = max(16, diameter * 0.18)
        bbox = (cx - diameter / 2, cy - diameter / 2, cx + diameter / 2, cy + diameter / 2)

        self.create_oval(*bbox, outline="#ECF5F7", width=ring)
        if total > 0:
            start = 90.0
            gap = 2.4 if len(data) > 1 else 0
            for item in data:
                extent = -360.0 * item["value"] / total
                if abs(extent) > gap + 0.5:
                    self.create_arc(*bbox, start=start - gap / 2, extent=extent + gap,
                                    style="arc", outline=item["color"], width=ring)
                start += extent
        self.create_text(cx, cy - 9, text=format_angka(total), fill=C["navy"],
                         font=canvas_font(18, "bold"))
        self.create_text(cx, cy + 13, text="UMKM", fill=C["muted"],
                         font=canvas_font(8))

        legend_x = cx + diameter / 2 + 20
        available = width - legend_x - 6
        if available < 70:
            return
        max_rows = max(1, int((height - 8) // 27))
        rows = data[:max_rows]
        row_h = min(27, (height - 8) / max(1, len(rows)))
        y = (height - row_h * len(rows)) / 2 + row_h / 2
        for item in rows:
            self.create_oval(legend_x, y - 4, legend_x + 8, y + 4,
                             fill=item["color"], outline="")
            name = truncate(item["label"], 14)
            self.create_text(legend_x + 14, y, text=name, anchor="w",
                             fill=C["text"], font=canvas_font(8))
            persen = item["value"] / total * 100 if total else 0
            self.create_text(width - 4, y, text=f"{item['value']}", anchor="e",
                             fill=C["navy"], font=canvas_font(9, "bold"))
            self.create_text(width - 34, y, text=f"{persen:.0f}%", anchor="e",
                             fill=C["muted"], font=canvas_font(8))
            y += row_h


# ---------------------------------------------------------------------------
# Grafik garis / tren
# ---------------------------------------------------------------------------
class LineChartCanvas(ChartCanvas):
    """Grafik tren area dengan titik interaktif."""

    def __init__(self, master: Any, height: int = 230, **kwargs: Any) -> None:
        super().__init__(master, height=height, **kwargs)
        self._points: list[tuple[float, float]] = []

    def _draw(self, width: int, height: int) -> None:
        data = self._data or []
        pad_l, pad_r, pad_t, pad_b = 44, 18, 22, 34
        x0, x1 = pad_l, width - pad_r
        y0, y1 = pad_t, height - pad_b
        plot_w = max(1, x1 - x0)
        plot_h = max(1, y1 - y0)
        top_val = nice_ceiling(max((d["value"] for d in data), default=0), 4)

        for i in range(5):
            y = y1 - plot_h * i / 4
            self.create_line(x0, y, x1, y, fill="#EDF6F8", width=1)
            self.create_text(x0 - 8, y, text=format_angka(top_val * i / 4),
                             anchor="e", fill=C["muted"], font=canvas_font(8))

        n = len(data)
        self._points = []
        if n == 0:
            return
        step = plot_w / max(1, n - 1) if n > 1 else 0
        for i, item in enumerate(data):
            px = x0 + (step * i if n > 1 else plot_w / 2)
            py = y1 - plot_h * item["value"] / top_val
            self._points.append((px, py))

        if n >= 2:
            area_points = [(x0, y1)] + self._points + [(x1, y1)]
            flat: list[float] = []
            for px, py in area_points:
                flat.extend([px, py])
            self.create_polygon(flat, fill="#D8F0EF", outline="")
            line_points: list[float] = []
            for px, py in self._points:
                line_points.extend([px, py])
            self.create_line(line_points, fill=C["primary"], width=3,
                             smooth=True, splinesteps=18, capstyle="round")

        for i, ((px, py), item) in enumerate(zip(self._points, data)):
            is_hover = self._hover == i
            r = 6 if is_hover else 4
            color = C["yellow"] if is_hover else "#FFFFFF"
            outline = C["yellow_dark"] if is_hover else C["primary"]
            self.create_oval(px - r, py - r, px + r, py + r, fill=color,
                             outline=outline, width=2)
            self.create_text(px, y1 + 16, text=item["label"], fill=C["muted"],
                             font=canvas_font(8))

        if self._hover is not None and 0 <= self._hover < n:
            px, py = self._points[self._hover]
            item = data[self._hover]
            self.create_line(px, y0, px, y1, fill=C["primary_soft2"], width=1, dash=(3, 3))
            text = f"{item.get('full', item['label'])}: {format_angka(item['value'])}"
            box_w = len(text) * 6.4 + 22
            bx = min(max(4, px - box_w / 2), width - box_w - 4)
            by = max(2, py - 36)
            round_rect(self, bx, by, bx + box_w, by + 26, 8, fill=C["navy"], outline="")
            self.create_text(bx + box_w / 2, by + 13, text=text,
                             fill="#FFFFFF", font=canvas_font(8, "bold"))

    def _handle_motion(self, event: tk.Event) -> None:
        if not self._points:
            return
        nearest, best = None, 1e9
        for i, (px, _py) in enumerate(self._points):
            distance = abs(px - event.x)
            if distance < best:
                best, nearest = distance, i
        if best <= 40 and nearest != self._hover:
            self._hover = nearest
            self._redraw()
        self.configure(cursor="hand2" if best <= 40 else "")


# ---------------------------------------------------------------------------
# Sparkline (grafik mini untuk kartu KPI)
# ---------------------------------------------------------------------------
class SparklineCanvas(tk.Canvas):
    def __init__(self, master: Any, width: int = 82, height: int = 34,
                 color: str | None = None, **kwargs: Any) -> None:
        super().__init__(master, width=width, height=height, bg=C["card"],
                         highlightthickness=0, bd=0, **kwargs)
        self._values: list[int] = []
        self._color = color or C["primary"]
        self.bind("<Configure>", lambda _e: self._draw())

    def set_data(self, values: list[int]) -> None:
        self._values = list(values or [])
        self._draw()

    def _draw(self) -> None:
        self.delete("all")
        width = max(20, self.winfo_width())
        height = max(16, self.winfo_height())
        values = self._values
        if not values:
            return
        top = max(values) or 1
        n = len(values)
        slot = width / n
        bar_w = max(3, slot * 0.55)
        for i, value in enumerate(values):
            cx = slot * (i + 0.5)
            bar_h = max(3, (height - 4) * value / top)
            y1 = height - 1
            y0 = y1 - bar_h
            color = C["yellow_dark"] if i == n - 1 else "#C9E8F1"
            round_rect(self, cx - bar_w / 2, y0, cx + bar_w / 2, y1, bar_w / 2,
                       fill=color, outline="")


# ---------------------------------------------------------------------------
# Bar mini untuk tabel laporan
# ---------------------------------------------------------------------------
class MiniBar(tk.Canvas):
    def __init__(self, master: Any, width: int = 110, height: int = 18,
                 color: str | None = None, bg: str | None = None, **kwargs: Any) -> None:
        super().__init__(master, width=width, height=height, bg=bg or C["card"],
                         highlightthickness=0, bd=0, **kwargs)
        self._value = 0
        self._max = 1
        self._color = color or C["primary"]
        self.bind("<Configure>", lambda _e: self._draw())

    def set_value(self, value: float, max_value: float) -> None:
        self._value = max(0.0, float(value))
        self._max = max(1.0, float(max_value))
        self._draw()

    def _draw(self) -> None:
        self.delete("all")
        width = max(30, self.winfo_width())
        height = max(8, self.winfo_height())
        mid = height / 2
        round_rect(self, 0, mid - 4, width, mid + 4, 4, fill="#ECF5F7", outline="")
        if self._value > 0:
            fill_w = max(8, width * self._value / self._max)
            round_rect(self, 0, mid - 4, min(width, fill_w), mid + 4, 4,
                       fill=self._color, outline="")


# ---------------------------------------------------------------------------
# Peta interaktif (digambar prosedural, tanpa koneksi internet)
# ---------------------------------------------------------------------------
class MapCanvas(tk.Canvas):
    """Peta sebaran UMKM Kota Pematangsiantar yang interaktif."""

    def __init__(self, master: Any, points: Optional[list[Any]] = None,
                 on_select: Optional[Callable[[Optional[Any]], None]] = None,
                 show_labels: bool = True, interactive_zoom: bool = False,
                 height: int = 320, **kwargs: Any) -> None:
        super().__init__(master, height=height, bg=C["map_land"],
                         highlightthickness=0, bd=0, **kwargs)
        self.points: list[Any] = list(points or [])
        self.on_select = on_select
        self.show_labels = show_labels
        self.interactive_zoom_enabled = interactive_zoom
        self.selected_id: Optional[int] = None
        self.zoom = 1.0
        self.ox = 0.0
        self.oy = 0.0
        self._hover_id: Optional[int] = None
        self._marker_hits: list[tuple[float, float, float, Any]] = []
        self._drag_origin: Optional[tuple[int, int, float, float]] = None
        self._dragged = False

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)
        self.bind("<MouseWheel>", self._on_mousewheel)
        self.bind("<Button-4>", lambda e: self._zoom_at(e.x, e.y, 1.15))
        self.bind("<Button-5>", lambda e: self._zoom_at(e.x, e.y, 1 / 1.15))

    # ------------------------------------------------------------- public API
    def set_points(self, points: list[Any], keep_selection: bool = True) -> None:
        self.points = list(points or [])
        if keep_selection and self.selected_id is not None:
            if not any(getattr(p, "id", None) == self.selected_id for p in self.points):
                self.selected_id = None
        self._hover_id = None
        self._redraw()

    def select(self, umkm_id: Optional[int], notify: bool = False) -> None:
        self.selected_id = umkm_id
        self._redraw()
        if notify and self.on_select:
            point = next((p for p in self.points if getattr(p, "id", None) == umkm_id), None)
            self.on_select(point)

    def zoom_in(self) -> None:
        self._zoom_at(self.winfo_width() / 2, self.winfo_height() / 2, 1.25)

    def zoom_out(self) -> None:
        self._zoom_at(self.winfo_width() / 2, self.winfo_height() / 2, 1 / 1.25)

    def reset_view(self) -> None:
        self.zoom, self.ox, self.oy = 1.0, 0.0, 0.0
        self._redraw()

    # -------------------------------------------------------------- projection
    def _metrics(self) -> tuple[int, int, int, int]:
        return self.winfo_width(), self.winfo_height(), 10, 10

    def _base_xy(self, lat: float, lon: float) -> tuple[float, float]:
        w, h, pad, _ = self._metrics()
        lat_min, lat_max, lon_min, lon_max = config.MAP_BOUNDS
        x = pad + (lon - lon_min) / (lon_max - lon_min) * (w - 2 * pad)
        y = pad + (lat_max - lat) / (lat_max - lat_min) * (h - 2 * pad)
        return x, y

    def _tf(self, bx: float, by: float) -> tuple[float, float]:
        w, h, _pad, _ = self._metrics()
        cx, cy = w / 2, h / 2
        return (bx - cx) * self.zoom + cx + self.ox, (by - cy) * self.zoom + cy + self.oy

    def _xy(self, lat: float, lon: float) -> tuple[float, float]:
        bx, by = self._base_xy(lat, lon)
        return self._tf(bx, by)

    def _frac(self, fx: float, fy: float) -> tuple[float, float]:
        w, h, _pad, _ = self._metrics()
        return self._tf(fx * w, fy * h)

    def _clamp_offsets(self) -> None:
        w, h, _pad, _ = self._metrics()
        max_x = max(0.0, (self.zoom - 1) * w / 2)
        max_y = max(0.0, (self.zoom - 1) * h / 2)
        self.ox = min(max_x, max(-max_x, self.ox))
        self.oy = min(max_y, max(-max_y, self.oy))

    # ------------------------------------------------------------------ events
    def _on_press(self, event: tk.Event) -> None:
        self._drag_origin = (event.x, event.y, self.ox, self.oy)
        self._dragged = False

    def _on_drag(self, event: tk.Event) -> None:
        if not self.interactive_zoom_enabled or self.zoom <= 1.0 or self._drag_origin is None:
            return
        sx, sy, ox0, oy0 = self._drag_origin
        dx, dy = event.x - sx, event.y - sy
        if abs(dx) + abs(dy) > 4:
            self._dragged = True
            self.ox, self.oy = ox0 + dx, oy0 + dy
            self._clamp_offsets()
            self._redraw()

    def _on_release(self, event: tk.Event) -> None:
        if not self._dragged:
            hit = self._hit_marker(event.x, event.y)
            new_id = getattr(hit, "id", None) if hit is not None else None
            if new_id == self.selected_id and hit is None:
                new_id = None
            self.selected_id = new_id
            self._redraw()
            if self.on_select:
                self.on_select(hit)
        self._drag_origin = None
        self._dragged = False

    def _on_motion(self, event: tk.Event) -> None:
        if self._dragged:
            return
        hit = self._hit_marker(event.x, event.y)
        hover_id = getattr(hit, "id", None) if hit is not None else None
        if hover_id != self._hover_id:
            self._hover_id = hover_id
            self._redraw()
        self.configure(cursor="hand2" if hover_id is not None else "")

    def _on_leave(self, _event: tk.Event) -> None:
        if self._hover_id is not None:
            self._hover_id = None
            self._redraw()

    def _on_mousewheel(self, event: tk.Event) -> None:
        if not self.interactive_zoom_enabled:
            return
        factor = 1.15 if event.delta > 0 else 1 / 1.15
        self._zoom_at(event.x, event.y, factor)

    def _zoom_at(self, x: float, y: float, factor: float) -> None:
        if not self.interactive_zoom_enabled:
            return
        w, h, _pad, _ = self._metrics()
        cx, cy = w / 2, h / 2
        new_zoom = min(4.0, max(1.0, self.zoom * factor))
        if abs(new_zoom - self.zoom) < 1e-6:
            return
        bx = (x - cx - self.ox) / self.zoom + cx
        by = (y - cy - self.oy) / self.zoom + cy
        self.zoom = new_zoom
        self.ox = x - cx - (bx - cx) * self.zoom
        self.oy = y - cy - (by - cy) * self.zoom
        self._clamp_offsets()
        self._redraw()

    def _hit_marker(self, x: float, y: float) -> Optional[Any]:
        for mx, my, radius, point in reversed(self._marker_hits):
            if (x - mx) ** 2 + (y - my) ** 2 <= (radius + 3) ** 2:
                return point
        return None

    # ------------------------------------------------------------------- draw
    def _redraw(self) -> None:
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 60 or h < 60:
            return
        try:
            self._draw_map(w, h)
        except tk.TclError:
            pass

    def _draw_map(self, w: int, h: int) -> None:
        self._marker_hits = []
        z = self.zoom

        # Latar daratan
        self.create_rectangle(0, 0, w, h, fill=C["map_land"], outline="")

        # Blok warna kota (lembut)
        blocks = [
            ((0.06, 0.08, 0.20, 0.22), "#E4F2EC"),
            ((0.26, 0.06, 0.40, 0.18), "#FBE9EE"),
            ((0.58, 0.06, 0.72, 0.20), "#E2F2FA"),
            ((0.78, 0.12, 0.94, 0.26), "#FDF1DA"),
            ((0.06, 0.52, 0.18, 0.68), "#F7EDF9"),
            ((0.24, 0.76, 0.40, 0.94), "#E2F2FA"),
            ((0.58, 0.74, 0.74, 0.90), "#FBE9EE"),
            ((0.78, 0.62, 0.93, 0.78), "#E4F2EC"),
        ]
        for (fx1, fy1, fx2, fy2), color in blocks:
            x1, y1 = self._frac(fx1, fy1)
            x2, y2 = self._frac(fx2, fy2)
            round_rect(self, x1, y1, x2, y2, 14 * min(z, 2), fill=color, outline="")

        # Taman kota
        for (fx, fy, rx, ry) in [(0.30, 0.34, 0.065, 0.055), (0.70, 0.62, 0.07, 0.06),
                                 (0.47, 0.86, 0.06, 0.05), (0.13, 0.36, 0.05, 0.045)]:
            cx, cy = self._frac(fx, fy)
            rw, rh = rx * w * z, ry * h * z
            self.create_oval(cx - rw, cy - rh, cx + rw, cy + rh,
                             fill=C["map_park"], outline="")

        # Sungai Bah Bolon (garis melengkung)
        river = [(0.02, 0.70), (0.18, 0.64), (0.34, 0.72), (0.50, 0.61),
                 (0.66, 0.53), (0.82, 0.45), (0.99, 0.31)]
        river_pts: list[float] = []
        for fx, fy in river:
            x, y = self._frac(fx, fy)
            river_pts.extend([x, y])
        river_w = max(8, 17 * min(z, 2.2))
        self.create_line(river_pts, fill=C["map_water"], width=river_w,
                         smooth=True, splinesteps=24, capstyle="round", joinstyle="round")
        self.create_line(river_pts, fill="#D5F0FB", width=max(3, river_w * 0.35),
                         smooth=True, splinesteps=24, capstyle="round", joinstyle="round")

        # Jaringan jalan
        roads: list[tuple[list[tuple[float, float]], float, str]] = [
            ([(0.02, 0.44), (0.28, 0.47), (0.52, 0.43), (0.78, 0.46), (0.98, 0.41)], 7, C["map_main_road"]),
            ([(0.46, 0.02), (0.50, 0.28), (0.54, 0.60), (0.50, 0.98)], 7, C["map_main_road"]),
            ([(0.16, 0.24), (0.36, 0.17), (0.64, 0.19), (0.84, 0.30), (0.87, 0.56),
              (0.70, 0.76), (0.46, 0.83), (0.22, 0.73), (0.15, 0.50), (0.16, 0.24)], 5, C["map_road"]),
            ([(0.04, 0.86), (0.30, 0.67), (0.60, 0.71), (0.97, 0.85)], 5, C["map_road"]),
            ([(0.10, 0.09), (0.34, 0.32), (0.71, 0.29), (0.95, 0.12)], 4.4, C["map_road"]),
            ([(0.04, 0.59), (0.28, 0.60), (0.44, 0.58)], 3.4, C["map_road"]),
            ([(0.62, 0.36), (0.84, 0.38), (0.97, 0.24)], 3.4, C["map_road"]),
            ([(0.30, 0.18), (0.32, 0.40), (0.37, 0.60), (0.34, 0.84)], 3.4, C["map_road"]),
            ([(0.67, 0.10), (0.66, 0.35), (0.72, 0.58), (0.69, 0.84)], 3.4, C["map_road"]),
            ([(0.04, 0.29), (0.22, 0.31), (0.40, 0.28)], 2.6, C["map_road"]),
            ([(0.58, 0.35), (0.76, 0.36), (0.93, 0.36)], 2.6, C["map_road"]),
            ([(0.20, 0.64), (0.24, 0.82)], 2.6, C["map_road"]),
            ([(0.42, 0.74), (0.64, 0.78)], 2.6, C["map_road"]),
            ([(0.78, 0.50), (0.86, 0.70)], 2.6, C["map_road"]),
        ]
        for pts, width, color in roads:
            flat: list[float] = []
            for fx, fy in pts:
                x, y = self._frac(fx, fy)
                flat.extend([x, y])
            line_w = max(1.5, width * min(z, 2.0) * 0.92)
            if color != C["map_main_road"]:
                self.create_line(flat, fill=C["map_road_edge"], width=line_w + 2.4,
                                 smooth=True, splinesteps=18, capstyle="round", joinstyle="round")
            else:
                self.create_line(flat, fill="#F4E6B8", width=line_w + 2.2,
                                 smooth=True, splinesteps=18, capstyle="round", joinstyle="round")
            self.create_line(flat, fill=color, width=line_w, smooth=True,
                             splinesteps=18, capstyle="round", joinstyle="round")

        # Label kecamatan
        if self.show_labels and z <= 2.4:
            for _kid, nama, lat, lon in seed.KECAMATAN:
                px, py = self._xy(lat, lon)
                if -80 < px < w + 80 and -40 < py < h + 40:
                    short = nama.replace("Siantar ", "S. ").upper()
                    self.create_text(px, py + 26, text=short, fill="#8AA39C",
                                     font=canvas_font(7, "bold"))

        # Penanda UMKM
        hover_point = None
        for point in self.points:
            lat = getattr(point, "latitude", None)
            lon = getattr(point, "longitude", None)
            if lat is None or lon is None:
                continue
            px, py = self._xy(float(lat), float(lon))
            skala = getattr(point, "skala", "Mikro")
            base_r = {"Mikro": 5.2, "Kecil": 6.4, "Menengah": 7.8}.get(skala, 5.6)
            r = base_r * min(1.25, max(0.85, z ** 0.4))
            pid = getattr(point, "id", None)
            if pid == self.selected_id:
                r += 2.2
            elif pid == self._hover_id:
                r += 1.2
            color = getattr(point, "kategori_warna", "") or C["primary"]
            if pid == self.selected_id:
                self.create_oval(px - r - 7, py - r - 7, px + r + 7, py + r + 7,
                                 fill="#FFFFFF", outline=C["primary"], width=2)
            self.create_oval(px - r + 1, py - r + 2, px + r + 1, py + r + 2,
                             fill="#D6E6E1", outline="")
            self.create_oval(px - r, py - r, px + r, py + r,
                             fill=color, outline="#FFFFFF", width=2)
            self.create_oval(px - r * 0.32, py - r * 0.32, px + r * 0.32, py + r * 0.32,
                             fill="#FFFFFF", outline="")
            self._marker_hits.append((px, py, r, point))
            if pid == self._hover_id and pid != self.selected_id:
                hover_point = (point, px, py)

        # Tooltip hover
        if hover_point is not None:
            point, px, py = hover_point
            nama = truncate(getattr(point, "nama_usaha", "-"), 26)
            kategori = getattr(point, "kategori_nama", "")
            box_w = max(len(nama) * 6.8, len(kategori) * 6.2) + 24
            bx = min(max(4, px - box_w / 2), w - box_w - 4)
            by = py - 58
            if by < 4:
                by = py + 16
            round_rect(self, bx, by, bx + box_w, by + 40, 9, fill=C["navy"], outline="")
            self.create_text(bx + 11, by + 13, text=nama, anchor="w",
                             fill="#FFFFFF", font=canvas_font(8, "bold"))
            self.create_text(bx + 11, by + 28, text=kategori or "UMKM", anchor="w",
                             fill="#CFE0F0", font=canvas_font(8))

        # Kontrol zoom mini (indikator level)
        if self.interactive_zoom_enabled and z > 1.01:
            label = f"Zoom {z:.1f}x"
            round_rect(self, 12, h - 38, 12 + len(label) * 6.6 + 20, h - 12, 9,
                       fill="#FFFFFF", outline=C["border"])
            self.create_text(22, h - 25, text=label, anchor="w",
                             fill=C["navy"], font=canvas_font(8, "bold"))

        if not self.points:
            self.create_text(w / 2, h / 2, text="Belum ada data UMKM pada filter ini",
                             fill=C["muted"], font=canvas_font(10))
