from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except ImportError:
    pygame = None

MUSIK_UTAMA = Path(__file__).with_name("assets") / "audio" / "main_theme.mp3"

_aktif = False


def mulai_musik(path: Path | str = MUSIK_UTAMA, volume: float = 0.5) -> bool:
    """Putar musik berulang tanpa henti. Mengembalikan True jika berhasil."""
    global _aktif
    if pygame is None:
        return False

    try:
        pygame.mixer.init()
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loops=-1)  # -1 = ulang terus
        _aktif = True
    except Exception:
        _aktif = False
    return _aktif


def set_volume(volume: float) -> None:
    if _aktif and pygame is not None:
        pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))


def jeda() -> None:
    if _aktif and pygame is not None:
        pygame.mixer.music.pause()


def lanjut() -> None:
    if _aktif and pygame is not None:
        pygame.mixer.music.unpause()


def hentikan_musik() -> None:
    global _aktif
    if not _aktif or pygame is None:
        return
    try:
        pygame.mixer.music.stop()
        pygame.mixer.quit()
    except Exception:
        pass
    _aktif = False