"""Halaman Peta Interaktif Penuh — Layer Kategori, Tile Switcher & Analisis Radius Haversine."""

from __future__ import annotations

import webbrowser
from typing import TYPE_CHECKING, Dict, List, Optional

import customtkinter as ctk

import config
from models.umkm import UMKM
from services.export_service import LeafletHTMLExporter
from services.geo_service import GeoService
from utils.scrolling import make_scrollable_frame
from utils.validators import format_rupiah
from views.base_view import BaseView
from views.components.map_widget import SmartMapPanel
from views.components.widgets import CardFrame, StyledTreeview, show_toast
from views.umkm_detail_modal import UMKMDetailModal
from views.umkm_form_modal import UMKMFormModal

if TYPE_CHECKING:
    from views.main_window import MainWindow


class MapView(BaseView):
    """Peta GIS Kota Pematangsiantar lengkap dengan filter layer & analisis radius terdekat."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, app)
        self._kat_vars: Dict[int, ctk.BooleanVar] = {}
        self._selected_umkm: Optional[UMKM] = None
        self._radius_active: bool = False
        self._radius_center: tuple[float, float] = (config.DEFAULT_LAT, config.DEFAULT_LNG)
        self._all_shown: List[UMKM] = []
        self._mode_add_click: bool = False

        c = self.theme.colors
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # Top control bar
        self.ctrl_bar = CardFrame(self, self.theme)
        self.ctrl_bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=4, pady=(0, 10))

        bar = ctk.CTkFrame(self.ctrl_bar, fg_color="transparent")
        bar.pack(fill="x", padx=12, pady=10)

        self.ent_map_search = ctk.CTkEntry(
            bar, placeholder_text="Cari UMKM di peta...", width=210, height=34, corner_radius=8
        )
        self.ent_map_search.pack(side="left", padx=(0, 6))
        self.ent_map_search.bind("<KeyRelease>", lambda _e: self.refresh())

        self.opt_kec = ctk.CTkOptionMenu(
            bar, values=["Semua Kecamatan"], width=160, height=34, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["primary"], button_hover_color=c["primary_hover"],
            text_color=c["text"], command=self._on_kec_change,
        )
        self.opt_kec.pack(side="left", padx=4)

        default_tile = app.settings_repo.get("map_tile", "OpenStreetMap")
        self.opt_tile = ctk.CTkOptionMenu(
            bar, values=list(config.TILE_SERVERS.keys()), width=148, height=34, corner_radius=8,
            fg_color=c["surface_alt"], button_color=c["accent"], button_hover_color=c["accent_hover"],
            text_color=c["text"], command=self._on_tile_change,
        )
        self.opt_tile.set(default_tile if default_tile in config.TILE_SERVERS else "OpenStreetMap")
        self.opt_tile.pack(side="left", padx=4)

        ctk.CTkButton(
            bar, text="⌂ Pusat Kota", width=102, height=34, corner_radius=8,
            fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"],
            command=self._reset_center,
        ).pack(side="left", padx=4)

        self.btn_add_click = ctk.CTkButton(
            bar, text="➕ Tambah via Klik", width=136, height=34, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"],
            command=self._toggle_add_mode,
        )
        self.btn_add_click.pack(side="left", padx=4)

        ctk.CTkButton(
            bar, text="🌐 Buka Peta Browser", width=148, height=34, corner_radius=8,
            fg_color=c["accent"], hover_color=c["accent_hover"],
            font=(config.FONT_FAMILY, 11, "bold"), command=self._open_html_map,
        ).pack(side="right", padx=2)

        self.count_badge = ctk.CTkLabel(
            bar, text="0 titik", font=(config.FONT_FAMILY, 11, "bold"), text_color=c["primary"]
        )
        self.count_badge.pack(side="right", padx=12)

        # Panel Peta Utama
        self.map_card = CardFrame(self, self.theme)
        self.map_card.grid(row=1, column=0, sticky="nsew", padx=(4, 6), pady=(0, 6))
        self.map_card.grid_rowconfigure(0, weight=1)
        self.map_card.grid_columnconfigure(0, weight=1)

        self.map_panel = SmartMapPanel(
            self.map_card,
            theme=self.theme,
            height=500,
            tile_name=self.opt_tile.get(),
            on_marker_click=self._on_marker_click,
            on_map_click=self._on_map_click,
        )
        self.map_panel.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        # Panel Samping: Filter Layer, Radius Haversine, Info Marker
        self.side_scroll = make_scrollable_frame(self, width=325, fg_color="transparent")
        self.side_scroll.grid(row=1, column=1, sticky="ns", padx=(2, 4), pady=(0, 6))
        self.scrollable_frame = self.side_scroll

        # Kartu Info Marker Terpilih
        self.info_card = CardFrame(self.side_scroll, self.theme)
        self.info_card.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(
            self.info_card, text="📍 Info Titik Terpilih",
            font=(config.FONT_FAMILY, 12, "bold"), text_color=c["text"],
        ).pack(anchor="w", padx=14, pady=(12, 4))
        self.info_body = ctk.CTkLabel(
            self.info_card,
            text="Klik salah satu titik UMKM pada peta untuk melihat ringkasan & tombol navigasi.",
            font=(config.FONT_FAMILY, 11),
            text_color=c["text_muted"],
            justify="left",
            wraplength=280,
            anchor="w",
        )
        self.info_body.pack(fill="x", padx=14, pady=(0, 8))

        info_btns = ctk.CTkFrame(self.info_card, fg_color="transparent")
        info_btns.pack(fill="x", padx=14, pady=(0, 12))
        self.btn_info_detail = ctk.CTkButton(
            info_btns, text="Detail Lengkap", height=30, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"], state="disabled",
            command=self._open_selected_detail,
        )
        self.btn_info_detail.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self.btn_info_gmaps = ctk.CTkButton(
            info_btns, text="Google Maps", height=30, corner_radius=8,
            fg_color=c["accent"], hover_color=c["accent_hover"], state="disabled",
            command=self._open_selected_gmaps,
        )
        self.btn_info_gmaps.pack(side="left", expand=True, fill="x", padx=(4, 0))

        # Kartu Analisis Radius (Haversine)
        self.rad_card = CardFrame(self.side_scroll, self.theme)
        self.rad_card.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(
            self.rad_card, text="◎ Analisis Radius (Haversine)",
            font=(config.FONT_FAMILY, 12, "bold"), text_color=c["text"],
        ).pack(anchor="w", padx=14, pady=(12, 2))
        self.rad_status_lbl = ctk.CTkLabel(
            self.rad_card, text="Radius: 2.0 km dari titik pusat",
            font=(config.FONT_FAMILY, 10), text_color=c["text_muted"],
        )
        self.rad_status_lbl.pack(anchor="w", padx=14)

        self.rad_slider = ctk.CTkSlider(
            self.rad_card, from_=0.5, to=8.0, number_of_steps=15,
            button_color=c["primary"], progress_color=c["primary"],
            command=self._on_radius_slide,
        )
        self.rad_slider.set(2.0)
        self.rad_slider.pack(fill="x", padx=14, pady=8)

        rad_btns = ctk.CTkFrame(self.rad_card, fg_color="transparent")
        rad_btns.pack(fill="x", padx=14, pady=(0, 8))
        self.btn_rad_toggle = ctk.CTkButton(
            rad_btns, text="Aktifkan Filter Radius", height=30, corner_radius=8,
            fg_color=c["primary"], hover_color=c["primary_hover"],
            command=self._toggle_radius_mode,
        )
        self.btn_rad_toggle.pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(
            rad_btns, text="Reset", width=62, height=30, corner_radius=8,
            fg_color=c["surface_alt"], text_color=c["text"], hover_color=c["border"],
            command=self._clear_radius,
        ).pack(side="right")

        self.rad_table = StyledTreeview(
            self.rad_card,
            self.theme,
            columns=[("nama", "UMKM", 180, "w"), ("jarak", "Jarak", 70, "e")],
            show_horizontal=False,
            height=5,
            on_double_click=self._on_rad_table_dclick,
        )
        self.rad_table.pack(fill="x", padx=12, pady=(0, 12))
        self._rad_lookup: Dict[str, UMKM] = {}

        # Kartu Layer Kategori
        self.layer_card = CardFrame(self.side_scroll, self.theme)
        self.layer_card.pack(fill="x", pady=(0, 8))
        l_hdr = ctk.CTkFrame(self.layer_card, fg_color="transparent")
        l_hdr.pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(
            l_hdr, text="Layer Kategori Usaha", font=(config.FONT_FAMILY, 12, "bold"), text_color=c["text"]
        ).pack(side="left")
        ctk.CTkButton(
            l_hdr, text="Semua", width=56, height=22, corner_radius=6,
            font=(config.FONT_FAMILY, 9), fg_color=c["surface_alt"], text_color=c["text"],
            command=self._select_all_layers,
        ).pack(side="right")

        self.layer_box = ctk.CTkFrame(self.layer_card, fg_color="transparent")
        self.layer_box.pack(fill="x", padx=14, pady=(0, 12))

    @property
    def page_title(self) -> str:
        return "Peta Interaktif UMKM"

    @property
    def page_subtitle(self) -> str:
        return "Sebaran spasial Kota Pematangsiantar • Analisis radius & klik titik lokasi"

    def _build_layer_checkboxes(self) -> None:
        categories = self.app.kategori_repo.get_all()
        existing_ids = set(self._kat_vars.keys())
        current_ids = {k.id for k in categories if k.id is not None}
        if existing_ids == current_ids:
            return

        for w in self.layer_box.winfo_children():
            w.destroy()
        self._kat_vars.clear()
        c = self.theme.colors
        for kat in categories:
            if kat.id is None:
                continue
            var = ctk.BooleanVar(value=True)
            self._kat_vars[kat.id] = var
            row = ctk.CTkFrame(self.layer_box, fg_color="transparent")
            row.pack(fill="x", pady=2)
            dot = ctk.CTkLabel(row, text="●", text_color=kat.warna_marker, font=(config.FONT_FAMILY, 14), width=18)
            dot.pack(side="left")
            cb = ctk.CTkCheckBox(
                row,
                text=kat.nama,
                variable=var,
                font=(config.FONT_FAMILY, 11),
                text_color=c["text"],
                checkbox_width=18,
                checkbox_height=18,
                fg_color=kat.warna_marker,
                hover_color=kat.warna_marker,
                command=self.refresh,
            )
            cb.pack(side="left", padx=4)

    def _select_all_layers(self) -> None:
        for var in self._kat_vars.values():
            var.set(True)
        self.refresh()

    def _sync_kecamatan(self) -> None:
        names = ["Semua Kecamatan"] + [w.nama for w in self.app.wilayah_repo.get_all()]
        cur = self.opt_kec.get()
        self.opt_kec.configure(values=names)
        if cur not in names:
            self.opt_kec.set("Semua Kecamatan")

    def refresh(self) -> None:
        self._sync_kecamatan()
        self._build_layer_checkboxes()
        self.btn_add_click.configure(
            state="normal" if self.app.auth_service.can("umkm:create") else "disabled"
        )

        kec_id = None
        if self.opt_kec.get() != "Semua Kecamatan":
            w = self.app.wilayah_repo.get_by_name(self.opt_kec.get())
            kec_id = w.id if w else None

        active_kat_ids = [kid for kid, var in self._kat_vars.items() if var.get()]
        items = self.app.umkm_repo.search(
            keyword=self.ent_map_search.get(),
            kecamatan_id=kec_id,
            kategori_ids=active_kat_ids,
        )

        if self._radius_active:
            radius_km = float(self.rad_slider.get())
            within = GeoService.filter_within_radius(
                self._radius_center[0], self._radius_center[1], radius_km, items
            )
            self.map_panel.draw_radius(self._radius_center[0], self._radius_center[1], radius_km)
            self.map_panel.set_pick_marker(self._radius_center[0], self._radius_center[1], "Pusat Radius")
            shown = [pair[0] for pair in within]
            self.rad_status_lbl.configure(text=f"Radius {radius_km:.1f} km → {len(shown)} UMKM ditemukan")
            self._rad_lookup.clear()
            rows = []
            for u, dist in within:
                self._rad_lookup[str(u.id)] = u
                rows.append((str(u.id), (u.nama_usaha[:22], GeoService.format_distance(dist)), ()))
            self.rad_table.set_rows(rows)
        else:
            shown = items
            self.rad_table.clear()

        self._all_shown = shown
        self.map_panel.display_umkm(shown, show_labels=(len(shown) <= 18))
        self.count_badge.configure(text=f"{len(shown)} titik UMKM")

    def focus_umkm(self, umkm: UMKM) -> None:
        self.opt_kec.set("Semua Kecamatan")
        self.ent_map_search.delete(0, "end")
        self._select_all_layers()
        self.map_panel.set_position(umkm.latitude, umkm.longitude, zoom=16)
        self._on_marker_click(umkm)

    def _on_kec_change(self, name: str) -> None:
        if name == "Semua Kecamatan":
            self._reset_center()
        else:
            w = self.app.wilayah_repo.get_by_name(name)
            if w:
                self.map_panel.set_position(w.center_lat, w.center_lng, zoom=14)
        self.refresh()

    def _on_tile_change(self, tile_name: str) -> None:
        self.map_panel.set_tile_server(tile_name)
        self.app.settings_repo.set("map_tile", tile_name)

    def _reset_center(self) -> None:
        try:
            lat = float(self.app.settings_repo.get("map_center_lat", str(config.DEFAULT_LAT)))
            lng = float(self.app.settings_repo.get("map_center_lng", str(config.DEFAULT_LNG)))
            zoom = int(self.app.settings_repo.get("map_zoom", str(config.DEFAULT_ZOOM)))
        except ValueError:
            lat, lng, zoom = config.DEFAULT_LAT, config.DEFAULT_LNG, config.DEFAULT_ZOOM
        self.map_panel.set_position(lat, lng, zoom=zoom)

    def _on_marker_click(self, umkm: UMKM) -> None:
        self._selected_umkm = umkm
        text = (
            f"{umkm.nama_usaha} ({umkm.kode})\n"
            f"Kategori: {umkm.kategori_nama}\n"
            f"Pemilik: {umkm.nama_pemilik}\n"
            f"Wilayah: Kec. {umkm.kecamatan_nama}\n"
            f"Alamat: {umkm.alamat}\n"
            f"Omzet: {format_rupiah(umkm.omzet_bulanan)}/bln\n"
            f"Status: {umkm.status} • {umkm.koordinat_text}"
        )
        self.info_body.configure(text=text, text_color=self.theme.colors["text"])
        self.btn_info_detail.configure(state="normal")
        self.btn_info_gmaps.configure(state="normal")

    def _on_map_click(self, lat: float, lng: float) -> None:
        if self._mode_add_click:
            self._mode_add_click = False
            self.btn_add_click.configure(text="➕ Tambah via Klik", fg_color=self.theme.colors["primary"])
            UMKMFormModal(
                self, self.app, initial_lat=lat, initial_lng=lng,
                on_saved=lambda u: (self.refresh(), show_toast(self, f"UMKM '{u.nama_usaha}' ditambahkan.", "success")),
            )
            return

        if self._radius_active:
            self._radius_center = (lat, lng)
            self.refresh()

    def _toggle_add_mode(self) -> None:
        self._mode_add_click = not self._mode_add_click
        if self._mode_add_click:
            self.btn_add_click.configure(text="✕ Batal Klik Peta", fg_color=self.theme.colors["danger"])
            show_toast(self, "Klik titik mana saja di peta untuk menambah UMKM baru.", "info", 4000)
        else:
            self.btn_add_click.configure(text="➕ Tambah via Klik", fg_color=self.theme.colors["primary"])

    def _toggle_radius_mode(self) -> None:
        self._radius_active = not self._radius_active
        if self._radius_active:
            self.btn_rad_toggle.configure(text="Nonaktifkan Radius", fg_color=self.theme.colors["danger"])
            show_toast(self, "Mode radius aktif! Klik peta untuk memindahkan pusat radius.", "info", 3500)
        else:
            self.btn_rad_toggle.configure(text="Aktifkan Filter Radius", fg_color=self.theme.colors["primary"])
            self.map_panel.clear_radius()
        self.refresh()

    def _on_radius_slide(self, value: float) -> None:
        self.rad_status_lbl.configure(text=f"Radius: {value:.1f} km dari titik pusat")
        if self._radius_active:
            self.refresh()

    def _clear_radius(self) -> None:
        self._radius_active = False
        self._radius_center = (config.DEFAULT_LAT, config.DEFAULT_LNG)
        self.rad_slider.set(2.0)
        self.rad_status_lbl.configure(text="Radius: 2.0 km dari titik pusat")
        self.btn_rad_toggle.configure(text="Aktifkan Filter Radius", fg_color=self.theme.colors["primary"])
        self.map_panel.clear_radius()
        self.refresh()

    def _on_rad_table_dclick(self) -> None:
        iid = self.rad_table.get_selected_iid()
        if iid and iid in self._rad_lookup:
            u = self._rad_lookup[iid]
            self.map_panel.set_position(u.latitude, u.longitude, zoom=16)
            self._on_marker_click(u)

    def _open_selected_detail(self) -> None:
        if self._selected_umkm:
            UMKMDetailModal(self, self.app, self._selected_umkm)

    def _open_selected_gmaps(self) -> None:
        if self._selected_umkm:
            webbrowser.open(
                GeoService.google_maps_directions_url(
                    self._selected_umkm.latitude, self._selected_umkm.longitude
                )
            )

    def _open_html_map(self) -> None:
        exporter = LeafletHTMLExporter()
        out = config.EXPORTS_DIR / "peta_umkm_pematangsiantar.html"
        exporter.export(self._all_shown or self.app.umkm_repo.get_all(), out)
        self.app.auth_service.log_action("EXPORT", "Peta", f"Membuka peta HTML Leaflet ({len(self._all_shown)} titik).")
        webbrowser.open(out.as_uri())
        show_toast(self, f"Peta web dibuka: {out.name}", "success")

    def apply_theme(self) -> None:
        c = self.theme.colors
        for card in (self.ctrl_bar, self.map_card, self.info_card, self.rad_card, self.layer_card):
            card.apply_theme()
        self.opt_kec.configure(fg_color=c["surface_alt"], text_color=c["text"])
        self.opt_tile.configure(fg_color=c["surface_alt"], text_color=c["text"])
        self.rad_table.apply_theme()
        self.map_panel.apply_theme()
        if self._selected_umkm is None:
            self.info_body.configure(text_color=c["text_muted"])
        else:
            self.info_body.configure(text_color=c["text"])
