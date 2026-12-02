"""Semua pengaturan program. Ubah nilai di file ini, simpan, lalu jalankan script."""

# ---------------------------------------------------------------- koneksi
# SITL di device lain  : "tcp:192.168.1.20:5762"  (isi dengan IP Device B)
# SITL di device ini   : "tcp:127.0.0.1:5762"
# Pixhawk lewat USB    : "/dev/ttyACM0" (Linux) atau "COM5" (Windows)
ALAMAT = "tcp:127.0.0.1:5762"
BAUD = 115200  # hanya untuk port serial, radio telemetri biasanya 57600

ID_PROGRAM = 254  # jangan 255, itu ID Mission Planner
BATAS_HEARTBEAT = 5.0  # detik tanpa heartbeat sebelum dianggap putus

# -------------------------------------------------------------- batas aman
# Naikkan hanya setelah kapal terbukti stabil.
BATAS_KECEPATAN = 2.0  # m/s
BATAS_BELOK = 45.0  # derajat/detik
BATAS_JARAK = 200.0  # meter, titik terjauh yang boleh dituju KapalMudah

# ------------------------------------------------------ 01_cek_koneksi.py
DURASI_CEK = 10  # detik

# ---------------------------------------------------- 02_set_kecepatan.py
# Kosong berarti hanya membaca. Nilai yang ditulis TERSIMPAN PERMANEN.
# Contoh: UBAH_PARAMETER = {"WP_SPEED": 1.5, "MOT_THR_MAX": 60}
UBAH_PARAMETER = {}

# ------------------------------------------------------ 03_gerak_kapal.py
# (maju m/s, belok derajat/detik, durasi detik)
# maju negatif = mundur, belok positif = kanan
# Daftar ini diulang terus sampai Ctrl+C ditekan.
DAFTAR_GERAK = [
    (1.0, 0, 6),
    (1.0, 15, 6),
    (1.0, -15, 6),
]

# --------------------------------------------------------- 04_waypoint.py
LAJU_WAYPOINT = 1.5  # m/s
SISI_PERSEGI = 15  # meter, antara 5 dan 50
RADIUS_SAMPAI = 3.0  # meter
