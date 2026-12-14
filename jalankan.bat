@echo off
REM Sekali jalan: buat venv (jika belum ada), pasang semua dependensi, lalu main.
REM   jalankan.bat            -> main game
REM   jalankan.bat --reset    -> perintah utilitas (reset lalu keluar, game tidak dimulai)
REM   jalankan.bat test [...] -> pytest (argumen setelah 'test' diteruskan ke pytest)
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

if /i "%~1"=="test" goto :tes

echo [MAGIS] Memeriksa dependensi (pygame-ce)...
".venv\Scripts\python.exe" -m pip install --quiet -e .
if errorlevel 1 (
    echo [ERROR] Gagal memasang dependensi. Periksa koneksi internet lalu coba lagi.
    pause
    exit /b 1
)

REM %* meneruskan semua argumen (mis. --reset, -y) ke python -m magis
".venv\Scripts\python.exe" -m magis %*
exit /b %errorlevel%

:tes
echo [MAGIS] Memasang dependensi pengujian...
".venv\Scripts\python.exe" -m pip install --quiet -e ".[dev]"
if errorlevel 1 (
    echo [ERROR] Gagal memasang dependensi pengujian.
    pause
    exit /b 1
)
REM semua argumen setelah kata 'test' menjadi argumen pytest
for /f "tokens=1,* delims= " %%a in ("%*") do ".venv\Scripts\python.exe" -m pytest %%b
exit /b %errorlevel%
