@echo off
REM Sekali jalan: buat venv (jika belum ada), pasang semua dependensi (termasuk pygame), lalu main.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [MAGIS] Membuat virtual environment...
    py -3 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Python 3.11+ tidak ditemukan. Pasang dari https://www.python.org/downloads/
        pause
        exit /b 1
    )
)

echo [MAGIS] Memeriksa dependensi (pygame-ce)...
".venv\Scripts\python.exe" -m pip install --quiet -e .
if errorlevel 1 (
    echo [ERROR] Gagal memasang dependensi. Periksa koneksi internet lalu coba lagi.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m magis
