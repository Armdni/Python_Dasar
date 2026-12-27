"""Konfigurasi tampilan dan katalog produk."""

import os
from dataclasses import dataclass

APP_TITLE = "Gramedia.com | Desktop App"
WINDOW_SIZE = "1280x820"
MIN_WIDTH = 980
MIN_HEIGHT = 680

BG = "#F4F7FB"
WHITE = "#FFFFFF"
BLUE = "#075B9A"
BLUE_DARK = "#064A7D"
DARK = "#183247"
TEXT = "#526575"
MUTED = "#718096"
BORDER = "#E2E8F0"
GREEN = "#16845B"
RED = "#B33A3A"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE_DIR = os.path.join(BASE_DIR, "images")
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_NAME = os.path.join(DATA_DIR, "gramedia_desktop.db")


@dataclass(frozen=True)
class Product:
    product_id: int
    name: str
    author: str
    category: str
    price: int
    description: str
    image: str = ""


PRODUCTS = (
    Product(1, "Atomic Habits", "James Clear", "Buku", 89000,
            "Panduan membangun kebiasaan baik melalui perubahan kecil.", "atomic_habits.jpg"),
    Product(2, "Bumi", "Tere Liye", "Buku", 95000,
            "Novel petualangan fantasi dari serial Bumi.", "bumi.jpg"),
    Product(3, "Filosofi Teras", "Henry Manampiring", "Buku", 98000,
            "Pengantar filsafat Stoa untuk kehidupan sehari-hari.", "filosofi_teras.jpg"),
    Product(4, "Laut Bercerita", "Leila S. Chudori", "Buku", 105000,
            "Novel tentang persahabatan, keluarga, dan sejarah.", "laut_bercerita.jpg"),
    Product(5, "Notebook Minimalis", "Gramedia", "Alat Tulis", 35000,
            "Buku catatan untuk kebutuhan belajar dan pekerjaan.", "notebook.jpg"),
    Product(6, "Pulpen Gel", "Kukiko", "Alat Tulis", 12000,
            "Pulpen gel untuk menulis dengan nyaman.", "pulpen.png"),
    Product(7, "Tas Ransel Basic", "Eversac", "Tas", 159000,
            "Tas ransel sederhana untuk aktivitas harian.", "tas_pink.jpg"),
    Product(8, "Puzzle Edukasi", "Edukids", "Mainan", 65000,
            "Permainan edukatif untuk melatih kemampuan berpikir.", "puzzle.jpg"),
    Product(9, "Kids Oil Pastel", "GREEBEL", "Alat Tulis", 37000, 
            "Alat Mewarnai untuk karya anak.", "oil_pastel.png"),
    Product(10, "Buku Tulis 10 pcs", "Estudee", "Alat Tulis", 86000, 
            "Buku tulis model terbaru.", "buku_estudee.jpg"),
    Product(11, "Tas Totebag Mini Jerry", "Eversac", "Tas", 229000, 
            "Tas Ransel Warna cream soft.", "tas_eversac.png"),
    Product(12, "Tas Trolley", "Eversac", "Tas", 670000, 
            "Tas dorong untuk bepergian.", "tas_trolley.png"),
    Product(13, "Tas Go Green Modern", "gramedia", "Tas", 9500, 
            "Tas Kantung Praktis dan ramah lingkungan.", "tas_gogreen.jpg"),
    Product(14, "Tas Totebag", "Hanoi", "Tas", 359000, 
            "Tas Totebag lucu yang cocok untuk piknik.", "tas_hanoi.jpg"),
    Product(15, "Tas Backpack", "Napoli", "Tas", 389000, 
            "Tas Backpack yang cocok untuk piknik.", "tas_napoli.png"),
    Product(16, "Tas Totebag Harry Potter", "Eversac", "Tas", 279000, 
            "Tas Kolaborasi dengan Harry Potter .", "harry_potter.png"),
    Product(17, "Boneka plus Rabbit", "Gramedia", "Mainan", 99000, 
            "Boneka kelinci dengan wortelnya.", "rabbit.jpg"),
    Product(18, "Puzzle Ceria Bip Bip", "Bhuana Ilmu populer", "Mainan", 39000, 
            "Bermain Musik Bersama Lulu dan Komi.", "puzzle.jpg"),
    Product(19, "Kukiko Mini Ball Shoot Dino 138A-2", "Gramedia", "Mainan", 59000, 
            "Ayo tantang teman-teman dalam permainan seru dengan KUKIKO Mini Ball Shoot Dino!.", "dino.png"),
    Product(20, "Kukiko Finger Biting Adventure Animal 85109", "Mainan", 89000, 
            "Jika menekan gigi “jebakan”, mulut hewan akan secara tiba-tiba tertutup seolah menggigit jari pemain!.", "Buaya.png"),
)   

# Nilai kategori harus sama persis dengan Product.category.
CATEGORIES = ("Semua", "Buku", "Alat Tulis", "Tas", "Mainan")

CATEGORY_LABELS = {
    "Semua": "Semua ☰",
    "Buku": "Buku 📚",
    "Alat Tulis": "Alat Tulis ✏️",
    "Tas": "Tas 👜",
    "Mainan": "Mainan 🧩",
}
