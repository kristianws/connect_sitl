# 9. Penjelasan Isi Repo dan Kode

## Gambaran umum

Repo ini berisi materi dan program Python untuk mengendalikan kapal ArduPilot Rover dua
thruster lewat MAVLink. Program yang sama dipakai untuk SITL dan Pixhawk asli, yang berbeda
hanya `ALAMAT` di `config.py`.

```mermaid
flowchart TD
    CFG["config.py<br/>pengaturan"] --> KPL["kapal.py<br/>fungsi"]
    CFG --> S["Script 01 - 04<br/>urutan misi"]
    KPL --> S
    KPL -- "pymavlink / MAVLink" --> FC["SITL atau Pixhawk"]
```

## Daftar file

| File | Isi |
|---|---|
| `README.md` | Pengantar, mulai cepat, dan status pengujian |
| `requirements.txt` | Library Python: `pymavlink` dan `pyserial` |
| `.gitignore` | File yang tidak ikut ke GitHub, misalnya `.venv/` dan log |
| `param/sitl_latihan.param` | Parameter latihan, **khusus SITL** |
| `docs/01` - `docs/08` | Materi, dari konsep sampai troubleshooting |
| `docs/09-penjelasan-kode.md` | Halaman ini |
| `docs/10-class-kapal.md` | Penjelasan rinci setiap fungsi di `kapal.py` |
| `docs/11-kapal-mudah.md` | Panduan class `KapalMudah` |
| `src/config.py` | Semua pengaturan |
| `src/kapal.py` | Class `Kapal` dan fungsi bantu |
| `src/01_cek_koneksi.py` | Menampilkan telemetri, tidak menggerakkan kapal |
| `src/02_set_kecepatan.py` | Membaca dan mengubah parameter kecepatan |
| `src/03_gerak_kapal.py` | Bergerak dengan perintah kecepatan dan belok |
| `src/04_waypoint.py` | Menempuh lintasan persegi dengan koordinat GPS |
| `src/05_contoh_mudah.py` | Contoh misi memakai `KapalMudah` |
| `src/bengawan/` | Class `KapalMudah`, lihat [materi 11](11-kapal-mudah.md) |

## `config.py`

| Pengaturan | Dipakai oleh | Fungsi |
|---|---|---|
| `ALAMAT` | semua | Alamat SITL atau port Pixhawk |
| `BAUD` | semua | Kecepatan port serial, diabaikan untuk TCP |
| `ID_PROGRAM` | semua | System ID MAVLink program ini |
| `BATAS_HEARTBEAT` | semua | Detik tanpa heartbeat sebelum koneksi dianggap putus |
| `BATAS_KECEPATAN` | 03, 04 | Perintah laju terbesar yang diizinkan (m/s) |
| `BATAS_BELOK` | 03 | Perintah belok terbesar yang diizinkan (derajat/detik) |
| `BATAS_JARAK` | `KapalMudah` | Titik terjauh yang boleh dituju (meter) |
| `DURASI_CEK` | 01 | Lama menampilkan telemetri (detik) |
| `UBAH_PARAMETER` | 02 | Parameter yang akan ditulis, `{}` berarti hanya membaca |
| `DAFTAR_GERAK` | 03 | Daftar `(maju, belok, durasi)` |
| `LAJU_WAYPOINT` | 04 | Laju menuju titik (m/s) |
| `SISI_PERSEGI` | 04 | Panjang sisi lintasan (meter) |
| `RADIUS_SAMPAI` | 04 | Jarak yang dianggap sudah sampai (meter) |

## `kapal.py`

### Konstanta dan error

| Nama | Fungsi |
|---|---|
| `MASK_KECEPATAN_DAN_YAW_RATE` | `type_mask` 1511: pakai kecepatan dan yaw rate saja |
| `MASK_POSISI` | `type_mask` 3580: pakai posisi saja |
| `MASK_KECEPATAN` | `type_mask` 3559: pakai kecepatan saja |
| `KapalError` | Error yang pesannya ditampilkan ke pengguna sebagai `GAGAL: ...` |

### Class `Kapal`: koneksi dan telemetri

| Fungsi | Penjelasan |
|---|---|
| `__init__(alamat, baud, timeout)` | Membuka koneksi, lalu menunggu heartbeat |
| `_tunggu_heartbeat(timeout)` | Mencari heartbeat ArduPilot, mengabaikan milik MP, dan menolak selain Rover/Boat |
| `_koneksi_ditutup()` | Menghentikan program dengan pesan jelas saat TCP putus |
| `_catat_heartbeat(msg)` | Menyimpan mode, status arm, dan waktu heartbeat terakhir |
| `_proses(msg)` | Mencatat heartbeat dan mencetak `STATUSTEXT`, lalu mengembalikan jenis pesan |
| `_segarkan()` | Memproses antrean lama setelah program berhenti membaca, misalnya karena `time.sleep()` |
| `baca(tipe, timeout)` | Membaca pesan sampai `tipe` ditemukan. Mengembalikan `None` kalau waktu habis |
| `tutup()` | Menutup koneksi |
| `minta_pesan(id_pesan, hz)` | Meminta satu jenis pesan dengan frekuensi tertentu |
| `minta_telemetri(hz)` | Meminta posisi, laju, GPS, baterai, dan output servo |
| `posisi(timeout)` | Mengembalikan `(lat, lon)` dalam derajat |

`baca()` adalah pusat dari class ini. Hampir semua fungsi lain memanggilnya, sehingga mode,
status arm, dan pemeriksaan koneksi selalu diperbarui selama program menunggu.

### Class `Kapal`: parameter

| Fungsi | Penjelasan |
|---|---|
| `baca_param(nama)` | Membaca satu parameter, dicoba sampai 3 kali |
| `tulis_param(nama, nilai)` | Menulis, lalu membaca ulang untuk memastikan tersimpan |
| `_tunggu_param(nama, timeout)` | Menunggu `PARAM_VALUE` dengan nama yang cocok |

### Class `Kapal`: mode dan arming

| Fungsi | Penjelasan |
|---|---|
| `_perintah(perintah, *param, percobaan)` | Mengirim `COMMAND_LONG` dan menunggu `COMMAND_ACK`, dikirim ulang tiap 1 detik |
| `_tunggu(syarat, timeout, pesan)` | Menunggu sampai suatu kondisi terpenuhi |
| `set_mode(nama)` | Pindah mode, lalu memastikannya lewat heartbeat |
| `arm(timeout)` | Mengaktifkan thruster, dicoba ulang sampai EKF siap. Menolak kalau kapal sudah armed |
| `pastikan_armed()` | Melewati arm kalau kapal sudah armed, selain itu memanggil `arm()`. Dipakai script 03 dan 04 |
| `disarm()` | Mematikan thruster |

### Class `Kapal`: gerak

| Fungsi | Penjelasan |
|---|---|
| `_pastikan_guided()` | Berhenti kalau mode bukan `GUIDED` atau kapal sudah disarm |
| `set_kecepatan(mps)` | Mengubah laju waypoint sementara. Perlu target waypoint lebih dulu |
| `kirim_gerak(maju, belok)` | Mengirim **satu** perintah kecepatan |
| `gerak(maju, belok, durasi)` | Mengulang `kirim_gerak()` 5 kali per detik selama `durasi` |
| `kirim_arah(arah, laju)` | Mengirim **satu** perintah menuju arah kompas |
| `jalan_arah(arah, laju, durasi)` | Mengulang `kirim_arah()` selama `durasi` |
| `_ulangi(kirim, durasi)` | Pengulang 5 kali per detik untuk `gerak()` dan `jalan_arah()` |
| `ke_titik(lat, lon, laju, radius, timeout)` | Menuju koordinat dan menunggu sampai tiba |
| `amankan()` | `HOLD` lalu disarm, hanya kalau program ini masih memegang kendali |

### Fungsi bantu di luar class

| Fungsi | Penjelasan |
|---|---|
| `cek_batas(maju, belok)` | Menolak nilai yang melewati batas di `config.py` |
| `jarak_meter(lat1, lon1, lat2, lon2)` | Jarak dua koordinat, cocok untuk jarak di bawah 1 km |
| `geser_koordinat(lat, lon, utara, timur)` | Menghitung koordinat baru dari pergeseran dalam meter |
| `konfirmasi_gerak(alamat)` | Meminta `YA` kalau alamatnya bukan `tcp:` |
| `jalankan(misi, bergerak)` | Membuka koneksi, menjalankan misi, menangani error, dan memanggil `amankan()` |

Fungsi dengan awalan `_` adalah fungsi internal dan tidak perlu dipanggil dari script latihan.

## Script latihan

Setiap script punya fungsi `misi(kapal)` yang dijalankan oleh `jalankan()`.

| Script | Alur `misi()` |
|---|---|
| 01 | Minta telemetri → tampilkan berulang selama `DURASI_CEK` |
| 02 | Periksa `UBAH_PARAMETER` → tulis kalau ada → tampilkan semua parameter kecepatan |
| 03 | Periksa `DAFTAR_GERAK` → `GUIDED` → arm kalau belum armed → jalankan setiap gerakan |
| 04 | Periksa pengaturan → `GUIDED` → arm kalau belum armed → hitung 4 titik → datangi satu per satu |

Script 02 juga punya `PARAMETER` (daftar parameter yang boleh diubah) dan `periksa(nama, nilai)`
(menolak nama atau nilai yang salah sebelum ada yang ditulis).

## Alur saat script 03 dijalankan

```mermaid
sequenceDiagram
    participant S as 03_gerak_kapal.py
    participant K as kapal.py
    participant F as SITL / Pixhawk
    S->>K: jalankan(misi)
    K->>F: buka koneksi
    F-->>K: HEARTBEAT
    K->>S: misi(kapal)
    S->>K: set_mode("GUIDED"), pastikan_armed()
    K->>F: COMMAND_LONG
    F-->>K: COMMAND_ACK
    loop setiap 0,2 detik
        K->>F: SET_POSITION_TARGET_LOCAL_NED
        F-->>K: HEARTBEAT, VFR_HUD
    end
    S-->>K: misi selesai atau error
    K->>F: HOLD, lalu disarm
```

## Membuat misi sendiri

Simpan sebagai `src/06_misi_saya.py`:

```python
from kapal import jalankan


def misi(kapal):
    kapal.minta_telemetri()
    kapal.set_mode("GUIDED")
    kapal.pastikan_armed()
    kapal.gerak(maju=0.5, belok=0, durasi=5)
    kapal.gerak(maju=0.5, belok=20, durasi=4)


jalankan(misi, bergerak=True)
```

Tidak perlu menulis kode berhenti dan disarm, karena `jalankan()` memanggil `amankan()` di akhir.
Kalau program dimatikan paksa atau koneksi putus, `amankan()` **tidak bisa** menghentikan kapal.
Lihat [materi 5](05-menggerakkan-kapal.md).
