import unittest
from unittest.mock import patch

from magis.engine.sesi import SesiGame
from magis.ui.menu import jalankan_menu
from tests.test_sesi import FakeMisiRepo, FakePlayerRepo


def _jalankan_dengan_input(sesi, daftar_input):
    it = iter(daftar_input)
    output = []

    def tanya_palsu(pesan=""):
        output.append(pesan)
        return next(it)

    def tulis_palsu(*args, **_kwargs):
        output.append(" ".join(str(a) for a in args))

    with patch("magis.ui.menu.bersihkan_layar"):
        jalankan_menu(sesi, tanya=tanya_palsu, tulis=tulis_palsu)
    return "\n".join(output)


class TestSesiMenu(unittest.TestCase):
    def setUp(self):
        self.player_repo = FakePlayerRepo()
        self.misi_repo = FakeMisiRepo()
        self.sesi = SesiGame(self.player_repo, self.misi_repo)

    def test_mulai_nama_l_empat_kali_jurnal_tampil(self):
        out = _jalankan_dengan_input(
            self.sesi,
            ["1", "Daffa", "", "l", "l", "l", "l", "0", "0"],
        )
        self.assertIn("=== Prolog - Bagian 1/4: Sang Suar ===", out)
        self.assertIn("=== Prolog - Bagian 4/4:", out)
        self.assertIn("=== JURNAL MISI ===", out)
        self.assertEqual(self.sesi.pemain_tersimpan().name, "Daffa")

    def test_mulai_nama_lewati_prolog_jurnal_tampil(self):
        out = _jalankan_dengan_input(
            self.sesi,
            ["1", "Rani", "", "s", "0", "0"],
        )
        self.assertIn("=== Prolog - Bagian 1/4: Sang Suar ===", out)
        self.assertNotIn("=== Prolog - Bagian 2/4:", out)
        self.assertIn("=== JURNAL MISI ===", out)

    def test_muat_ada_save_jurnal_tampil_tanpa_prolog(self):
        self.sesi.baru_game("Budi")
        sesi_baru = SesiGame(self.player_repo, self.misi_repo)
        out = _jalankan_dengan_input(sesi_baru, ["2", "0", "0"])
        self.assertIn("[2] Muat Permainan (Budi - Lv.1)", out)
        self.assertNotIn("=== Prolog", out)
        self.assertIn("=== JURNAL MISI ===", out)

    def test_mulai_saat_save_ada_tolak_konfirmasi_save_utuh_tanpa_prolog(self):
        lama = self.sesi.baru_game("Lama")
        out = _jalankan_dengan_input(self.sesi, ["1", "n", "0"])
        self.assertNotIn("=== Prolog", out)
        self.assertNotIn("=== JURNAL MISI ===", out)
        self.assertEqual(self.sesi.pemain_tersimpan().id_player, lama.id_player)
        self.assertEqual(self.sesi.pemain_tersimpan().name, "Lama")

    def test_credits_tampil_dan_kembali_tanpa_mengubah_save(self):
        lama = self.sesi.baru_game("Daffa")
        out = _jalankan_dengan_input(self.sesi, ["3", "", "0"])
        self.assertIn("=== CREDITS ===", out)
        self.assertIn("[Enter] untuk kembali...", out)
        self.assertEqual(self.sesi.pemain_tersimpan().id_player, lama.id_player)
        self.assertEqual(self.sesi.pemain_tersimpan().name, "Daffa")

    def test_input_menu_tidak_valid_peringatan_tampil_di_layar_baru(self):
        """Peringatan tidak boleh langsung terhapus: tampil setelah menu digambar ulang."""
        out = _jalankan_dengan_input(self.sesi, ["x", "0"])
        urutan = out.split("\n")
        i_peringatan = next(i for i, b in enumerate(urutan) if "Input tidak valid" in b)
        i_menu_ulang = [i for i, b in enumerate(urutan) if b.strip() == "MAGIS"]
        self.assertEqual(len(i_menu_ulang), 2)           # menu digambar dua kali
        self.assertGreater(i_peringatan, i_menu_ulang[1])  # peringatan menyusul gambar ulang

    def test_nama_tidak_valid_diulang_lalu_berhasil(self):
        out = _jalankan_dengan_input(
            self.sesi, ["1", "", "Rani", "", "s", "0", "0"])
        self.assertIn("[Peringatan]", out)
        self.assertEqual(self.sesi.pemain_tersimpan().name, "Rani")

    def test_karakter_dibuat_menunggu_enter_sebelum_prolog(self):
        out = _jalankan_dengan_input(self.sesi, ["1", "Rani", "", "s", "0", "0"])
        self.assertLess(out.index("berhasil dibuat"), out.index("[Enter] untuk memulai prolog"))
        self.assertLess(out.index("[Enter] untuk memulai prolog"), out.index("=== Prolog"))
