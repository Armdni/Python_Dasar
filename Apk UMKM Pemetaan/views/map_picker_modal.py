"""Modal interaktif untuk memilih koordinat latitude/longitude langsung dari peta."""

from __future__ import annotations

from typing import Callable, Optional

import customtkinter as ctk

import config
from utils.theme import ThemeManager
from views.components.map_widget import SmartMapPanel


class MapPickerModal(ctk.CTkToplevel):
    """Popup peta Pematangsiantar tempat pengguna mengklik titik lokasi usaha."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        theme: ThemeManager,
        initial_lat: float = config.DEFAULT_LAT,
        initial_lng: float = config.DEFAULT_LNG,
        tile_name: str = "OpenStreetMap",
        on_picked: Optional[Callable[[float, float], None]] = None,
    ) -> None:
        super().__init__(master)
        self.theme = theme
        self._lat = float(initial_lat)
        self._lng = float(initial_lng)
        self._on_picked = on_picked

        c = theme.colors
        self.title("Pilih Koordinat di Peta Kota Pematangsiantar")
        self.geometry("860x580")
        self.minsize(640, 440)
        self.configure(fg_color=c["bg"])
        self.grab_set()
        self.transient(master.winfo_toplevel())

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color=c["surface"], border_color=c["border"], border_width=1, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(
            header,
            text="Klik pada peta untuk menentukan titik koordinat UMKM",
            font=(config.FONT_FAMILY, 13, "bold"),
            text_color=c["text"],
        ).pack(side="left", padx=18, pady=12)

        self.coord_lbl = ctk.CTkLabel(
            header,
            text=f"Lat: {self._lat:.6f}  |  Lng: {self._lng:.6f}",
            font=(config.FONT_FAMILY, 11, "bold"),
            text_color=c["primary"],
        )
        self.coord_lbl.pack(side="right", padx=18, pady=12)

        self.map_panel = SmartMapPanel(
            self,
            theme=theme,
            height=440,
            tile_name=tile_name,
            on_map_click=self._on_click,
        )
        self.map_panel.grid(row=1, column=0, sticky="nsew", padx=14, pady=12)
        self.map_panel.set_position(self._lat, self._lng, zoom=14)
        self.map_panel.set_pick_marker(self._lat, self._lng, "Lokasi UMKM")

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 14))

        ctk.CTkButton(
            footer,
            text="Pusat Kota Pematangsiantar",
            height=36,
            corner_radius=8,
            fg_color=c["surface"],
            border_color=c["border"],
            border_width=1,
            text_color=c["text"],
            hover_color=c["surface_alt"],
            command=lambda: self._on_click(config.DEFAULT_LAT, config.DEFAULT_LNG, recenter=True),
        ).pack(side="left")

        ctk.CTkButton(
            footer,
            text="Batal",
            height=36,
            width=100,
            corner_radius=8,
            fg_color=c["surface_alt"],
            text_color=c["text"],
            hover_color=c["border"],
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            footer,
            text="✓ Gunakan Koordinat Ini",
            height=36,
            corner_radius=8,
            font=(config.FONT_FAMILY, 12, "bold"),
            fg_color=c["primary"],
            hover_color=c["primary_hover"],
            command=self._confirm,
        ).pack(side="right")

    def _on_click(self, lat: float, lng: float, recenter: bool = False) -> None:
        self._lat = round(lat, 6)
        self._lng = round(lng, 6)
        self.coord_lbl.configure(text=f"Lat: {self._lat:.6f}  |  Lng: {self._lng:.6f}")
        self.map_panel.set_pick_marker(self._lat, self._lng, f"{self._lat:.4f}, {self._lng:.4f}")
        if recenter:
            self.map_panel.set_position(self._lat, self._lng, zoom=14)

    def _confirm(self) -> None:
        if self._on_picked:
            self._on_picked(self._lat, self._lng)
        self.destroy()
