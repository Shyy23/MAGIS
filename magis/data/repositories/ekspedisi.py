"""Posisi ekspedisi yang sedang berjalan, disimpan di file JSON (tanpa ubah skema)."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from magis.contracts.models import Ekspedisi


class EkspedisiRepositoryJson:
    def __init__(self, path: Path | str) -> None:
        self._path = Path(path)

    def simpan(self, ekspedisi: Ekspedisi) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        sementara = self._path.with_suffix(".tmp")
        sementara.write_text(json.dumps(asdict(ekspedisi)), encoding="utf-8")
        sementara.replace(self._path)  # file lama tidak rusak kalau gagal menulis

    def ambil(self, id_player: str) -> Ekspedisi | None:
        """None jika tidak ada, rusak, atau milik player lain."""
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            ekspedisi = Ekspedisi(**data)
        except (OSError, ValueError, TypeError):
            return None
        return ekspedisi if ekspedisi.id_player == id_player else None

    def hapus(self) -> None:
        self._path.unlink(missing_ok=True)
