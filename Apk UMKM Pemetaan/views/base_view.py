"""Kelas abstrak dasar BaseView untuk seluruh halaman di dalam shell utama."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import customtkinter as ctk

if TYPE_CHECKING:
    from views.main_window import MainWindow


class BaseView(ctk.CTkFrame, ABC):
    """Kontrak dasar untuk setiap halaman konten (Polymorphism & Abstraction)."""

    def __init__(self, master: ctk.CTkBaseClass, app: "MainWindow") -> None:
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.theme = app.theme
        self.scrollable_frame: ctk.CTkScrollableFrame | None = None

    @property
    def page_title(self) -> str:
        return "Halaman"

    @property
    def page_subtitle(self) -> str:
        return ""

    @abstractmethod
    def refresh(self) -> None:
        """Muat ulang data terbaru dari database dan perbarui tampilan."""

    @abstractmethod
    def apply_theme(self) -> None:
        """Sinkronkan warna komponen kustom (grafik/tabel/peta) dengan tema aktif."""

    def on_show(self) -> None:
        """Hook ketika halaman mulai ditampilkan."""
        if self.scrollable_frame is not None:
            self.app.scroll_controller.set_active(self.scrollable_frame)
        self.refresh()
