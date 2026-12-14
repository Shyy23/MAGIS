#!/usr/bin/env bash
# Sekali jalan: buat venv (jika belum ada), pasang semua dependensi (termasuk pygame), lalu main.
#   ./jalankan.sh            -> main game
#   ./jalankan.sh --reset    -> perintah utilitas (reset lalu keluar, game tidak dimulai)
#   ./jalankan.sh test [...] -> pytest (argumen setelah 'test' diteruskan ke pytest)
set -e
cd "$(dirname "$0")"

if [ ! -x ".venv/bin/python" ]; then
    echo "[MAGIS] Membuat virtual environment..."
    python3 -m venv .venv
fi

if [ "${1:-}" = "test" ]; then
    shift
    echo "[MAGIS] Memasang dependensi pengujian..."
    .venv/bin/python -m pip install --quiet -e ".[dev]"
    exec .venv/bin/python -m pytest "$@"
fi

echo "[MAGIS] Memeriksa dependensi (pygame-ce)..."
.venv/bin/python -m pip install --quiet -e .

# "$@" meneruskan semua argumen (mis. --reset, -y) ke python -m magis
exec .venv/bin/python -m magis "$@"
