"""Latihan 5: misi singkat memakai KapalMudah.

Pengaturan: ALAMAT, LAJU_WAYPOINT, dan batas aman di config.py
"""

from bengawan import KapalMudah

with KapalMudah() as kapal:
    print(kapal.status())
    kapal.siap()

    kapal.maju(1.0, detik=5)
    kapal.belok_kanan(15, laju=1.0, detik=4)
    kapal.jalan_ke_arah(90, laju=1.0, detik=8)  # ke timur
    kapal.geser(utara=10, timur=0)  # 10 meter ke utara
    kapal.berhenti()

    print(kapal.status())
# Di sini kapal otomatis HOLD dan disarm.
