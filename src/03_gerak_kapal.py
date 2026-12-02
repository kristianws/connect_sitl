"""Latihan 3: gerakkan kapal dengan perintah kecepatan di mode GUIDED.

Kapal terus bergerak mengulang DAFTAR_GERAK sampai dihentikan dengan Ctrl+C.

Pengaturan: DAFTAR_GERAK di config.py
"""

import config
from kapal import KapalError, cek_batas, jalankan


def misi(kapal):
    # Periksa semua gerakan sebelum arm.
    for maju, belok, _ in config.DAFTAR_GERAK:
        cek_batas(maju, belok)
    # Tanpa durasi positif, loop di bawah berputar tanpa pernah memantau kapal.
    if not any(durasi > 0 for _, _, durasi in config.DAFTAR_GERAK):
        raise KapalError("DAFTAR_GERAK harus punya gerakan dengan durasi > 0.")

    kapal.minta_telemetri()
    kapal.set_mode("GUIDED")
    kapal.pastikan_armed()  # lewati arm kalau kapal sudah ARMED
    print("Kapal terus bergerak. Tekan Ctrl+C untuk berhenti.")
    # Ctrl+C ditangani jalankan(): kapal di-HOLD lalu disarm.
    while True:
        for maju, belok, durasi in config.DAFTAR_GERAK:
            # kapal.gerak(maju, belok, durasi)
            kapal.kirim_gerak_v2(1, 0)


jalankan(misi, bergerak=True)
