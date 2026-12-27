"""Titik masuk aplikasi PeduliBoard — SPK AHP Penerima Bantuan Sosial.

Jalankan dari terminal VS Code:
    python main.py
"""

import subprocess
import sys


def pastikan_dependensi():
    """Memasang customtkinter otomatis bila belum tersedia."""
    try:
        import customtkinter  # noqa: F401
        return
    except ImportError:
        pass
    print("Library 'customtkinter' belum terpasang. Memasang otomatis...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter>=5.2"])
    except (subprocess.CalledProcessError, OSError) as galat:
        print("Gagal memasang customtkinter:", galat)
        print("Silakan jalankan manual: pip install -r requirements.txt")
        sys.exit(1)


def main():
    pastikan_dependensi()
    from app.ui.app import Aplikasi
    aplikasi = Aplikasi()
    aplikasi.mainloop()


if __name__ == "__main__":
    main()
