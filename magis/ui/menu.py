import os

from magis.engine.sesi import DataTidakDitemukan, NamaDuplikatError, ValidasiNamaError


def bersihkan_layar():
    # Membersihkan layar terminal di Windows (cls) maupun Linux/macOS (clear)
    os.system("cls" if os.name == "nt" else "clear")


def tampilkan_header():
    print("========================================")
    print("                 MAGIS                  ")
    print("========================================")


def tanya_konfirmasi(pesan):
    # Mengulang pertanyaan sampai user menjawab y atau n
    while True:
        jawaban = input(pesan).strip().lower()
        if jawaban == "y":
            return True
        if jawaban == "n":
            return False
        print("[Peringatan] Masukkan 'y' untuk ya atau 'n' untuk tidak.")


def tampilkan_info_player(player):
    print("\n--- Status Player ---")
    print(f"Nama   : {player['name']} (Lv.{player['level']})")
    print(f"HP/MP  : {player['hp']} / {player['mp']} | ATK: {player['atk']}")
    print(f"Gold   : {player['gold']} | EXP: {player['exp']}")
    print(f"Skill  : {', '.join(player['skills']) if player['skills'] else '-'}")

    misi = player.get("misi")
    if misi is not None:
        print(f"Misi   : {misi['id_misi']} (status={misi['status']})")

    ruangan = player.get("ruangan")
    if ruangan is not None:
        print(
            f"Ruangan: {ruangan['id_misi']} - No.{ruangan['no_ruangan']} "
            f"(status={ruangan['status']})"
        )


def menu_sesi_aktif(sesi):
    # Menu sederhana setelah pemain masuk ke dalam sesi permainan
    while True:
        tampilkan_info_player(sesi.player)
        print("\n[1] Simpan Game")
        print("[0] Kembali ke Menu Utama")

        pilihan = input("Pilih aksi: ").strip()
        if pilihan == "1":
            try:
                sesi.simpan()
                print("Progress permainan berhasil disimpan.")
            except DataTidakDitemukan as err:
                print(f"[Error] {err}")
        elif pilihan == "0":
            break
        else:
            print("[Peringatan] Pilihan tidak valid. Masukkan 1 atau 0.")


def proses_buat_player(sesi, timpa_semua=False):
    # Meminta nama karakter baru sampai valid atau dibatalkan saat nama duplikat
    while True:
        nama = input("Masukkan nama player (maks 20 karakter): ")
        try:
            player = sesi.baru_game(nama, timpa=timpa_semua, timpa_semua=timpa_semua)
            print(f"\nKarakter '{player['name']}' berhasil dibuat!")
            return player
        except ValidasiNamaError as err:
            print(f"[Peringatan] {err}")
        except NamaDuplikatError as err:
            print(f"[Peringatan] {err}")
            if tanya_konfirmasi("Apakah ingin menimpa save lama milik nama tersebut? (y/n): "):
                player = sesi.baru_game(nama, timpa=True, timpa_semua=timpa_semua)
                print(f"\nSave lama ditimpa. Karakter '{player['name']}' siap dimainkan!")
                return player
            return None


def jalankan_menu(sesi):
    bersihkan_layar()
    while True:
        player_tersimpan = sesi.pemain_tersimpan()
        print()
        tampilkan_header()

        if player_tersimpan is None:
            # Tampilan saat database masih kosong
            print("[1] Game Baru")
            print("[0] Keluar")
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "1":
                player = proses_buat_player(sesi, timpa_semua=False)
                if player is not None:
                    menu_sesi_aktif(sesi)
            elif pilihan == "0":
                print("Sampai jumpa di MAGIS!")
                break
            else:
                print("[Peringatan] Input tidak valid. Pilih angka 1 atau 0.")
        else:
            # Tampilan saat sudah ada data save
            nama_save = player_tersimpan["name"]
            level_save = player_tersimpan["level"]
            print(f"[1] Lanjutkan ({nama_save} - Lv.{level_save})")
            print("[2] Game Baru")
            print("[0] Keluar")
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "1":
                try:
                    sesi.lanjut()
                    menu_sesi_aktif(sesi)
                except DataTidakDitemukan as err:
                    print(f"[Error] {err}")
            elif pilihan == "2":
                print(f"[Peringatan] Save lama ({nama_save} - Lv.{level_save}) akan ditimpa.")
                if tanya_konfirmasi("Yakin ingin menimpa save lama? (y/n): "):
                    player = proses_buat_player(sesi, timpa_semua=True)
                    if player is not None:
                        menu_sesi_aktif(sesi)
            elif pilihan == "0":
                print("Sampai jumpa di MAGIS!")
                break
            else:
                print("[Peringatan] Input tidak valid. Pilih angka 1, 2, atau 0.")
