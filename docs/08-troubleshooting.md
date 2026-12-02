# 8. Troubleshooting dan Latihan

## Koneksi

| Gejala | Penyebab dan solusi |
|---|---|
| `Connection refused` | SITL belum berjalan, atau `ALAMAT` di `config.py` salah |
| `timed out` / `No route to host` | Firewall, IP salah, atau WiFi memblokir antar-device |
| `Tidak ada heartbeat` | Port dipakai program lain. Tutup program itu atau pakai `5763` |
| Port sudah diizinkan tetapi tetap gagal | Cari aturan **Block** untuk SITL di Windows Firewall. Aturan Block mengalahkan Allow |
| `Permission denied` di `/dev/ttyACM0` | Tambahkan user ke grup `dialout` |
| Port COM tidak bisa dibuka | Masih dipakai Mission Planner. Klik **Disconnect** |

## Arming dan gerak

| Gejala | Penyebab dan solusi |
|---|---|
| `Need Position Estimate` | EKF belum siap. Di SITL bisa butuh sekitar 40 detik, script mencoba ulang sampai 60 detik |
| `Kapal sudah ARMED oleh pihak lain` | Script memakai `arm()`. Ganti dengan `pastikan_armed()`, atau disarm dulu |
| `Gagal pindah ke mode GUIDED` | Kapal di-arm sebelum posisinya siap. Tunggu GPS/EKF, lalu jalankan ulang |
| `Mode berubah ke ...` | Operator atau failsafe mengambil alih. Cari tahu sebabnya sebelum mengulang |
| Laju melonjak atau kapal macet di tikungan SITL | Muat `param/sitl_latihan.param` |
| Kapal berputar ke arah salah | Thruster tertukar atau terbalik, lihat [materi 7](07-pixhawk-asli.md) |

## Latihan

1. **Dasar:** ubah `DAFTAR_GERAK` di `config.py` agar kapal membentuk huruf U.
2. **Kecepatan:** bandingkan `CRUISE_THROTTLE` 9 dan 30 di SITL. Catat puncak lajunya.
3. **Waypoint:** ubah lintasan persegi menjadi segitiga.
4. **Gangguan:** set `SIM_TIDE_SPEED = 0.5`, lalu bandingkan `HOLD` dan `LOITER`.
5. **Keselamatan:** matikan paksa script 03 dan 04 saat berjalan, lalu jelaskan perbedaannya.
6. **Lanjutan:** simpan waktu, posisi, dan laju ke file CSV.

## Pertanyaan evaluasi

1. Apa beda Pixhawk, ArduPilot, dan PX4?
2. Kenapa perintah kecepatan harus dikirim berulang?
3. Kenapa program tidak boleh langsung kembali ke `GUIDED` setelah operator mengganti mode?
4. Kenapa `CRUISE_SPEED` dan `CRUISE_THROTTLE` harus diukur berpasangan?
