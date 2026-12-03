from magis.data.fake.repositories import MisiRepositoryPalsu


def jalankan():
    print("===== MAGIS =====")
    repo = MisiRepositoryPalsu()
    for misi in repo.daftar():
        print(f"[{misi.id_misi}] {misi.name} ({misi.type})")

    ambil_misi = repo.ambil("M01")
    print(f"[{ambil_misi.id_misi}] {ambil_misi.name} ({ambil_misi.type})")