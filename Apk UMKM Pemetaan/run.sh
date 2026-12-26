#!/usr/bin/env bash
set -e

echo "======================================================"
echo "  SI-PETA UMKM Kota Pematangsiantar (Python OOP)"
echo "======================================================"

if [ ! -x ".venv/bin/python" ]; then
    echo "[1/3] Membuat virtual environment .venv ..."
    python3 -m venv .venv
fi

echo "[2/3] Memeriksa dan menginstal dependensi ..."
.venv/bin/python -m pip install --upgrade pip --quiet
.venv/bin/python -m pip install -r requirements.txt --quiet

echo "[3/3] Menjalankan aplikasi ..."
.venv/bin/python main.py
