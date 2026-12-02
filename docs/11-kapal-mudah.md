# 11. KapalMudah

`KapalMudah` adalah antarmuka singkat di atas class `Kapal`. Kodenya ada di
[src/bengawan/kapal_mudah.py](../src/bengawan/kapal_mudah.py), contohnya di
[src/05_contoh_mudah.py](../src/05_contoh_mudah.py).

## Contoh

Simpan script di folder `src/`, supaya `config.py` dan `kapal.py` ditemukan:

```python
from bengawan import KapalMudah

with KapalMudah() as kapal:
    print(kapal.status())
    kapal.siap()
    kapal.maju(1.0, detik=5)
    kapal.jalan_ke_arah(90, laju=1.0, detik=8)
    kapal.geser(utara=10, timur=0)
```

Saat blok `with` selesai, kapal otomatis `HOLD` dan disarm, termasuk saat error atau Ctrl+C.

## Beda dengan `Kapal`

| `Kapal` | `KapalMudah` |
|---|---|
| Perlu `misi()` dan `jalankan()` | Cukup blok `with` |
| `minta_telemetri()`, `set_mode("GUIDED")`, `pastikan_armed()` | `siap()` |
| `gerak(1.0, -15, 4)` | `belok_kiri(15, laju=1.0, detik=4)` |
| Membaca pesan MAVLink satu per satu | `status().laju` |

Alamat diambil dari `config.py`. Untuk alamat lain: `KapalMudah("tcp:192.168.1.20:5762")`.

## Daftar fungsi

### Persiapan

| Fungsi | Penjelasan |
|---|---|
| `siap()` | Konfirmasi (kalau bukan TCP), `GUIDED`, lalu arm. Wajib sebelum bergerak |
| `selesai()` | `HOLD` lalu disarm. Dipanggil otomatis di akhir `with` |

### Gerak

| Fungsi | Penjelasan |
|---|---|
| `maju(laju, detik)` | Lurus ke depan |
| `mundur(laju, detik)` | Mundur. `laju` tetap ditulis positif |
| `belok_kanan(derajat_per_detik, laju, detik)` | Maju sambil belok kanan |
| `belok_kiri(derajat_per_detik, laju, detik)` | Maju sambil belok kiri |
| `berhenti(detik=3)` | Laju nol. Kapal **tetap ARMED** |
| `jalan_ke_arah(arah, laju, detik)` | Melaju ke arah kompas dan menjaganya. 0 = utara, 90 = timur |

`maju()` tidak menjaga haluan, sehingga kapal bisa bergeser pelan karena arus atau angin.
Pakai `jalan_ke_arah()` kalau haluannya penting.

### Navigasi

| Fungsi | Penjelasan |
|---|---|
| `pergi_ke(lat, lon, laju)` | Menuju satu koordinat |
| `geser(utara, timur, laju)` | Berpindah sekian meter. Negatif berarti selatan atau barat |
| `ikuti([(lat, lon), ...], laju)` | Mendatangi beberapa titik berurutan |

`laju` boleh dikosongkan, nilainya diambil dari `LAJU_WAYPOINT`. Semua titik diperiksa sebelum
berangkat. Titik yang lebih jauh dari `BATAS_JARAK` (200 m) dari posisi kapal ditolak, misalnya
karena lat dan lon tertukar.

### Data dan parameter

| Fungsi | Penjelasan |
|---|---|
| `status()` | `mode`, `armed`, `lat`, `lon`, `laju`, `arah`, `baterai` |
| `baca_param(nama)` | Membaca parameter |
| `ubah_param(nama, nilai)` | Menulis parameter **permanen**, hanya saat disarm |
| `tunggu(detik)` | Pengganti `time.sleep()` yang tetap memantau kapal dan operator |

`ubah_param()` menerima **semua** nama parameter, tidak dibatasi seperti script 02. Jangan
mengubah parameter arming atau failsafe tanpa memahami akibatnya.

## Hal yang perlu diingat

- **Operator menang.** Kalau mode diganti dari RC atau MP, program berhenti dan kapal dibiarkan
  di mode pilihan operator. Memanggil `siap()` lagi berarti mengambil kendali kembali.
- **Kapal yang sudah ARMED ikut diambil alih** oleh `siap()`, lalu di-disarm saat selesai.
- **Program mati paksa atau koneksi putus** tidak bisa diamankan dari Python. Perintah kecepatan
  berakhir sekitar 3 detik, tetapi perintah navigasi berlanjut sampai target. Lihat
  [materi 5](05-menggerakkan-kapal.md).
- **Tanpa thread.** Setiap fungsi ditunggu sampai selesai. Kalau perintah dikirim terus oleh
  thread, kapal tidak akan berhenti sendiri saat program utama macet.
- Batas laju diperiksa saat fungsi dipanggil, jadi kesalahan bisa ketahuan **setelah** arm.

## Perilaku saat ada kesalahan

Semua sudah diuji di SITL ArduRover 4.7.3 `motorboat-skid`:

| Kejadian | Hasil |
|---|---|
| Lupa `siap()` | `GAGAL: Panggil kapal.siap() dulu sebelum bergerak.` |
| Laju melewati batas, nilai negatif, atau `inf` | `GAGAL`, lalu `HOLD` dan disarm |
| Titik terlalu jauh | `GAGAL`, lalu `HOLD` dan disarm |
| Bug di program peserta | `HOLD` dan disarm, lalu traceback tampil |
| Ctrl+C | `HOLD` dan disarm |
| Operator pindah ke `MANUAL` | Program berhenti, kapal dibiarkan di `MANUAL` |
| Koneksi putus | Peringatan untuk mengambil alih lewat RC/MP |

## Latihan

1. Buat lintasan segitiga dengan `geser()`.
2. Bandingkan `maju()` dan `jalan_ke_arah()` saat `SIM_TIDE_SPEED = 0.5`.
3. Cetak `status()` setiap 2 detik selama 20 detik memakai `tunggu()`.
