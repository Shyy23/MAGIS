# Daftar Command MAGIS

Semua input diketik di terminal lalu ditekan **Enter**. Huruf tidak peka besar/kecil
(`f` = `F`), kecuali dinyatakan lain.

## Menjalankan game

| Cara | Keterangan |
|------|------------|
| `jalankan.bat` (Windows) / `./jalankan.sh` (Linux/macOS) | Sekali jalan: buat `.venv`, pasang dependensi termasuk pygame, lalu main |
| `python -m magis` | Main game (setelah `pip install -e .`) |

## Command line

| Perintah | Fungsi |
|----------|--------|
| `python -m magis --reset` | Reset database: hapus semua progres (karakter, inventori, misi) dan simpanan ekspedisi, lalu isi ulang data awal dari seed. Meminta konfirmasi `y/n`, lalu program keluar |
| `python -m magis --reset -y` | Sama, tanpa konfirmasi |
| `python -m magis --db-path LOKASI.db` | Pakai file database lain (bisa digabung dengan `--reset`) |
| `python -m magis --help` | Tampilkan bantuan |
| `jalankan.bat --reset` / `./jalankan.sh --reset` | Reset lewat launcher (argumen diteruskan ke game) |

## Test (pytest)

| Perintah | Fungsi |
|----------|--------|
| `jalankan.bat test` / `./jalankan.sh test` | Pasang dependensi dev lalu jalankan semua test |
| `jalankan.bat test -k kabur` | Hanya test yang namanya cocok (argumen tambahan diteruskan ke pytest) |
| `pip install -e ".[dev]"` lalu `pytest` | Cara manual |
| `pytest tests/test_reset.py -v` | Satu file test, tampilan rinci |
| `ruff check .` | Cek gaya kode (lint) |

## Menu Utama

| Input | Fungsi |
|-------|--------|
| `1` | Mulai Permainan (jika ada save lama: konfirmasi `y/n` untuk menimpa) |
| `2` | Muat Permainan |
| `3` | Credits |
| `0` | Keluar |

## Buat Karakter dan Prolog

| Input | Fungsi |
|-------|--------|
| nama (maks 20 karakter) | Nama player baru |
| `y` / `n` | Konfirmasi menimpa save lama |
| `L` | Prolog: lanjut |
| `K` | Prolog: kembali (tidak tersedia di bagian 1) |
| `S` | Prolog: lewati |

## Jurnal Misi

| Input | Fungsi |
|-------|--------|
| nomor misi | Lihat detail misi |
| `M` | Mulai Ekspedisi (setelah memilih misi yang tidak terkunci) |
| `K` | Kembali ke daftar misi |
| `0` | Kembali ke menu utama |

## Antar Ruangan (Pilih Jalur)

| Input | Fungsi |
|-------|--------|
| nomor jalur | Pindah ke ruangan tujuan |
| `I` | Inventori |
| `S` | Status pemain |
| `B` | Buku Skill |
| `0` | Simpan & keluar ke menu utama |

## Inventori, Status, Buku Skill

| Halaman | Input | Fungsi |
|---------|-------|--------|
| Inventori | nomor item | Lihat deskripsi dan efek item |
| Inventori | `0` | Kembali |
| Status | `Enter` | Kembali |
| Buku Skill | nomor skill | Lihat detail skill |
| Buku Skill | `y` / `n` | Buka skill (jika syarat dan gold cukup) |
| Buku Skill | `0` | Kembali |

## Event Ruangan

| Event | Input | Fungsi |
|-------|-------|--------|
| Chest | `Enter` | Buka peti, lalu lanjut |
| Rest | nomor opsi | Pulihkan HP atau MP |
| Challenge | `A` `B` `C` `D` | Jawab soal (pada mode ulang, pilihan yang sudah salah dicoret) |
| Challenge | `Enter` | Lanjut setelah reward |
| Penutup | `Enter` | Lanjut antar adegan |

## Battle

**Fase Soal**: jawab dengan `A` `B` `C` `D`.

**Fase Aksi**:

| Input | Fungsi |
|-------|--------|
| `1` | Skill: pilih nomor skill, `0` untuk kembali |
| `2` | Item: pilih nomor item, `0` untuk kembali |
| `F` | Kabur, **kini meminta konfirmasi** (lihat bawah) |

**Konfirmasi kabur**: setelah `F`, muncul `Yakin ingin kabur? (y/n):`

| Input | Hasil |
|-------|-------|
| `y` | Kabur, battle berakhir tanpa hadiah |
| `n` | Batal, kembali memilih aksi (Skill / Item / Kabur) |
| lainnya | Peringatan, pertanyaan diulang |
