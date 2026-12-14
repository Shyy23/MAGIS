#!/usr/bin/env bash
# Sekali jalan: buat venv (jika belum ada), pasang semua dependensi (termasuk pygame), lalu main.
set -e
cd "$(dirname "$0")"

if [ ! -x ".venv/bin/python" ]; then
    echo "[MAGIS] Membuat virtual environment..."
    python3 -m venv .venv
fi

echo "[MAGIS] Memeriksa dependensi (pygame-ce)..."
.venv/bin/python -m pip install --quiet -e .

exec .venv/bin/python -m magis
