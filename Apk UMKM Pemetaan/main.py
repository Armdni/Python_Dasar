"""Entry point utama Aplikasi Desktop SI-PETA UMKM Kota Pematangsiantar.

Cara menjalankan di terminal Visual Studio Code:
    python main.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Pastikan direktori proyek selalu berada di sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def _check_dependencies() -> None:
    missing = []
    for mod, pkg in [
        ("customtkinter", "customtkinter"),
        ("matplotlib", "matplotlib"),
        ("PIL", "Pillow"),
        ("openpyxl", "openpyxl"),
        ("reportlab", "reportlab"),
    ]:
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)

    if missing:
        print("=" * 64)
        print("ERROR: Beberapa library Python belum terinstal!")
        print(f"Library kurang: {', '.join(missing)}")
        print("\nJalankan perintah ini di terminal Visual Studio Code:")
        print("    pip install -r requirements.txt")
        print("=" * 64)
        sys.exit(1)


def main() -> None:
    _check_dependencies()

    from database.connection import DatabaseManager
    from database.seed import seed_database
    from utils.image_utils import generate_app_assets
    from views.main_window import MainWindow

    generate_app_assets()
    db = DatabaseManager.get_instance()
    seed_database(db)

    app = MainWindow(db=db)
    app.mainloop()


if __name__ == "__main__":
    main()
