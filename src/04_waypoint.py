"""Latihan 4: lintasan persegi memakai koordinat GPS di mode GUIDED.

Titik dihitung dari posisi awal kapal. Pastikan areanya bebas rintangan.
Pengaturan: LAJU_WAYPOINT, SISI_PERSEGI, dan RADIUS_SAMPAI di config.py
"""

import config
from kapal import KapalError, cek_batas, geser_koordinat, jalankan


def misi(kapal):
    laju = config.LAJU_WAYPOINT
    s = config.SISI_PERSEGI
    cek_batas(laju)
    if laju <= 0 or not 5 <= s <= 50:
        raise KapalError("LAJU_WAYPOINT harus positif, SISI_PERSEGI antara 5 dan 50.")

    kapal.minta_telemetri()
    kapal.set_mode("GUIDED")
    kapal.pastikan_armed()  # lewati arm kalau kapal sudah ARMED

    awal = kapal.posisi()
    for nomor, (utara, timur) in enumerate([(s, 0), (s, s), (0, s), (0, 0)], 1):
        lat, lon = geser_koordinat(*awal, utara, timur)
        print(f"Titik {nomor}: {lat:.6f}, {lon:.6f}")
        kapal.ke_titik(lat, lon, laju, config.RADIUS_SAMPAI)


jalankan(misi, bergerak=True)
