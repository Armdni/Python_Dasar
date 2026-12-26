"""Komponen carousel banner promosi untuk aplikasi Gramedia Desktop.

Simpan gambar promosi di folder images/ dan daftarkan nama filenya
pada BANNER_FILES. Gambar ditampilkan utuh dengan rasio asli, tanpa crop.
"""

from pathlib import Path
import tkinter as tk

from .config import BG, BLUE, WHITE


# Tambahkan nama file banner baru di dalam daftar ini.
BANNER_FILES = (
    "banner_gramedia.jpg",
    "banner2.jpg",
    "banner_promo3.jpg",
    "banner_promo4.jpg",
)


class PromoBanner(tk.Frame):
    """Carousel banner responsif dengan tombol navigasi dan auto-slide."""

    def __init__(
        self,
        master,
        image_dir,
        height=260,
        auto_change_ms=5000,
        **kwargs
    ):
        super().__init__(master, bg=BG, **kwargs)

        self.image_dir = Path(image_dir)
        # Parameter height dipertahankan agar pemanggilan dari home.py
        # yang lama tetap kompatibel. Tinggi tampilan dihitung otomatis
        # dari rasio gambar agar gambar memenuhi lebar tanpa terpotong.
        self.banner_height = max(120, int(height))
        self.auto_change_ms = max(0, int(auto_change_ms))

        self.images = []
        self.current_index = 0
        self._photo = None
        self._resize_job = None
        self._auto_job = None
        self._last_render_size = None

        self.image_label = tk.Label(
            self,
            bg="#EAF1F7",
            bd=0,
            highlightthickness=0,
            anchor="center"
        )
        self.image_label.pack(fill="x", expand=False)

        controls = tk.Frame(self, bg=BG)
        controls.pack(fill="x", pady=(8, 0))

        self.previous_button = tk.Button(
            controls,
            text="❮",
            command=self.show_previous,
            bg=WHITE,
            fg=BLUE,
            relief="groove",
            padx=13,
            pady=5,
            cursor="hand2"
        )
        self.previous_button.pack(side="left")

        self.indicator = tk.Label(
            controls,
            text="0 / 0",
            bg=BG,
            fg=BLUE,
            font=("Arial", 9)
        )
        self.indicator.pack(side="left", expand=True)

        self.next_button = tk.Button(
            controls,
            text="❯",
            command=self.show_next,
            bg=WHITE,
            fg=BLUE,
            relief="groove",
            padx=13,
            pady=5,
            cursor="hand2"
        )
        self.next_button.pack(side="right")

        self.image_label.bind("<Configure>", self._on_resize)
        self.bind("<Destroy>", self._on_destroy)

        self._load_images()
        self.after(100, self._render_current)

    def _load_images(self):
        """Membaca gambar yang tersedia di folder images."""
        try:
            from PIL import Image
        except ImportError:
            self._show_message(
                "Pillow belum terpasang. Jalankan: pip install Pillow"
            )
            return

        for filename in BANNER_FILES:
            path = self.image_dir / filename
            if not path.is_file():
                print(f"[Banner] File tidak ditemukan: {path}")
                continue

            try:
                with Image.open(path) as image:
                    self.images.append(image.convert("RGB").copy())
            except (OSError, ValueError) as error:
                print(f"[Banner] Gagal membaca {path}: {error}")

        if not self.images:
            self._show_message(
                "Belum ada gambar banner. Tambahkan gambar ke folder images."
            )

    def _show_message(self, message):
        """Menampilkan pesan jika gambar tidak tersedia."""
        self.image_label.configure(
            image="",
            text=message,
            fg=BLUE,
            bg="#EAF1F7",
            font=("Arial", 11, "bold"),
            height=6
        )
        self.indicator.configure(text="0 / 0")
        self.previous_button.configure(state="disabled")
        self.next_button.configure(state="disabled")

    def _on_resize(self, _event=None):
        """Menjadwalkan render ulang saat ukuran area berubah."""
        if not self.images or not self.winfo_exists():
            return

        if self._resize_job is not None:
            try:
                self.after_cancel(self._resize_job)
            except tk.TclError:
                pass

        self._resize_job = self.after(120, self._render_current)

    def _render_current(self):
        """Menampilkan seluruh gambar dengan rasio asli tanpa crop."""
        self._resize_job = None

        if not self.images or not self.winfo_exists():
            return

        width = self.winfo_width()
        if width < 100:
            self._resize_job = self.after(150, self._render_current)
            return

        try:
            from PIL import Image, ImageTk

            source = self.images[self.current_index]

            # Lebar mengikuti area aplikasi. Tinggi dihitung dari rasio
            # asli sehingga seluruh gambar tampil tanpa crop/distorsi.
            scale = width / source.width
            target_width = width
            target_height = max(1, round(source.height * scale))
            render_size = (target_width, target_height)

            if (
                self._last_render_size == render_size
                and self._photo is not None
            ):
                return

            resampling = getattr(Image, "Resampling", Image).LANCZOS
            resized = source.resize(render_size, resampling)

            self._photo = ImageTk.PhotoImage(resized)
            self.image_label.configure(
                image=self._photo,
                text="",
                height=0,
                anchor="center",
                bg="#EAF1F7"
            )

            self._last_render_size = render_size
            self.indicator.configure(
                text=f"Promosi {self.current_index + 1} / {len(self.images)}"
            )
            state = "normal" if len(self.images) > 1 else "disabled"
            self.previous_button.configure(state=state)
            self.next_button.configure(state=state)

        except (tk.TclError, OSError, ValueError) as error:
            print(f"[Banner] Gagal menampilkan gambar: {error}")

        self._schedule_auto_change()

    def show_next(self):
        """Menampilkan banner berikutnya."""
        if not self.images:
            return
        self.current_index = (self.current_index + 1) % len(self.images)
        self._last_render_size = None
        self._render_current()

    def show_previous(self):
        """Menampilkan banner sebelumnya."""
        if not self.images:
            return
        self.current_index = (self.current_index - 1) % len(self.images)
        self._last_render_size = None
        self._render_current()

    def _schedule_auto_change(self):
        """Mengatur pergantian banner otomatis."""
        if self._auto_job is not None:
            try:
                self.after_cancel(self._auto_job)
            except tk.TclError:
                pass
            self._auto_job = None

        if self.auto_change_ms > 0 and len(self.images) > 1:
            self._auto_job = self.after(
                self.auto_change_ms,
                self.show_next
            )

    def _on_destroy(self, event):
        """Membatalkan callback ketika widget dihancurkan."""
        if event.widget is not self:
            return

        for job in (self._resize_job, self._auto_job):
            if job is not None:
                try:
                    self.after_cancel(job)
                except tk.TclError:
                    pass
