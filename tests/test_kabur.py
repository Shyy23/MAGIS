"""Konfirmasi sebelum kabur di fase aksi battle."""
import unittest
from types import SimpleNamespace

from magis.ui.battle import _fase_aksi


def _jalankan(jawaban):
    masukan = iter(jawaban)
    keluaran: list[str] = []
    sesi = SimpleNamespace(ekspedisi=SimpleNamespace(id_player=1))
    kabur = _fase_aksi(
        sesi, katalog=None, player_repo=None,
        tanya=lambda _pesan: next(masukan), tulis=keluaran.append, lapor=keluaran.append,
    )
    return kabur, keluaran


class TestKonfirmasiKabur(unittest.TestCase):
    def test_kabur_dikonfirmasi_ya(self):
        kabur, _ = _jalankan(["f", "y"])
        self.assertTrue(kabur)

    def test_kabur_huruf_besar_dan_spasi(self):
        kabur, _ = _jalankan([" F ", " Y "])
        self.assertTrue(kabur)

    def test_kabur_dibatalkan_kembali_ke_pilihan_aksi(self):
        masukan = iter(["f", "n", "f", "y"])  # batal sekali, lalu kabur
        sesi = SimpleNamespace(ekspedisi=SimpleNamespace(id_player=1))
        keluaran: list[str] = []
        kabur = _fase_aksi(sesi, katalog=None, player_repo=None,
                           tanya=lambda _p: next(masukan), tulis=keluaran.append,
                           lapor=keluaran.append)
        self.assertTrue(kabur)
        self.assertEqual(sum("Fase Aksi" in k for k in keluaran), 2)

    def test_input_konfirmasi_tidak_valid_diulang(self):
        kabur, keluaran = _jalankan(["f", "x", "", "y"])
        self.assertTrue(kabur)
        self.assertEqual(sum("Peringatan" in k for k in keluaran), 2)


if __name__ == "__main__":
    unittest.main()
