@echo off
title SI-PETA UMKM Kota Pematangsiantar
echo ======================================================
echo   SI-PETA UMKM Kota Pematangsiantar (Python OOP)
echo ======================================================

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Membuat virtual environment .venv ...
    python -m venv .venv
)

echo [2/3] Memeriksa dan menginstal dependensi ...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install -r requirements.txt --quiet

echo [3/3] Menjalankan aplikasi ...
".venv\Scripts\python.exe" main.py
if errorlevel 1 (
    echo.
    echo Aplikasi berhenti dengan error. Periksa pesan di atas.
    pause
)
