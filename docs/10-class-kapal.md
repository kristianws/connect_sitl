# 10. Penjelasan `kapal.py` dan Class `Kapal`

Halaman ini menjelaskan cara kerja setiap fungsi di [src/kapal.py](../src/kapal.py).
Untuk ringkasan satu baris per fungsi, lihat [materi 9](09-penjelasan-kode.md).

## Gambaran umum

`kapal.py` membungkus `pymavlink` supaya script latihan cukup menulis `kapal.gerak(1.0)`, bukan
menyusun pesan MAVLink sendiri. Isinya:

| Bagian | Isi |
|---|---|
| `KapalError` | Error yang pesannya ditampilkan sebagai `GAGAL: ...` |
| Class `Kapal` | Satu objek mewakili satu koneksi ke satu kapal |
| Fungsi bantu | Batas aman, hitungan koordinat, dan `jalankan()` |

Pola pemakaiannya selalu sama:

```python
from kapal import jalankan


def misi(kapal):
    kapal.minta_telemetri()      # 1. minta data
    kapal.set_mode("GUIDED")     # 2. mode yang menerima perintah dari program
    kapal.pastikan_armed()       # 3. arm, atau lewati kalau sudah ARMED
    kapal.gerak(0.5, durasi=5)   # 4. bergerak


jalankan(misi, bergerak=True)    # 5. HOLD dan disarm dilakukan otomatis
```

Fungsi berawalan `_` adalah fungsi internal. Script latihan tidak perlu memanggilnya.

## Data yang disimpan objek `Kapal`

| Atribut | Isi |
|---|---|
| `mav` | Koneksi `pymavlink` |
| `sysid`, `compid` | Identitas flight controller, tujuan semua perintah |
| `mode` | Mode terakhir dari heartbeat, misalnya `"GUIDED"` |
| `armed` | `True` kalau heartbeat terakhir menyatakan ARMED |
| `_heartbeat_terakhir` | Waktu heartbeat terakhir, untuk mendeteksi koneksi putus |
| `_baca_terakhir` | Waktu terakhir program membaca pesan, dipakai `_segarkan()` |
| `_armed_oleh_program` | `True` kalau program ini bertanggung jawab men-disarm kapal |

`mode` dan `armed` hanya diperbarui saat program membaca pesan lewat `baca()`. Kalau script lama
tidak memanggil fungsi `Kapal`, nilainya bisa basi.

## Koneksi

### `Kapal(alamat, baud=115200, timeout=15)`

Membuka koneksi, lalu menunggu heartbeat ArduPilot selama `timeout` detik. Script latihan tidak
membuat objek ini sendiri karena `jalankan()` yang membuatnya.

### `_tunggu_heartbeat(timeout)`

Mencari heartbeat dari ArduPilot dan mengabaikan heartbeat Mission Planner. Setelah ketemu,
`sysid` dan `compid` disimpan. Kendaraan selain Rover/Boat ditolak.

### `_catat_heartbeat(msg)`

Memperbarui `mode`, `armed`, dan `_heartbeat_terakhir` dari satu heartbeat.

### `_koneksi_ditutup()`

Dipanggil `pymavlink` saat TCP putus. Mengubah kejadian itu menjadi `KapalError`.

### `_proses(msg)`

Mencatat heartbeat dan mencetak `STATUSTEXT`. Mengembalikan jenis pesan, atau `None` kalau pesannya
bukan dari kapal.

### `_segarkan()`

Kalau program tidak membaca pesan lebih dari 0,5 detik, misalnya karena `time.sleep()` atau
`input()`, fungsi ini memproses antrean lama lebih dulu. Tanpa ini data yang terbaca basi, dan
koneksi yang sehat bisa dikira putus. Dipanggil otomatis oleh `baca()`, `baca_param()`,
`_perintah()`, `_pastikan_guided()`, dan `amankan()`.

### `baca(tipe=None, timeout=1.0)`

**Pusat dari class ini.** Membaca pesan sampai menemukan jenis `tipe`, lalu mengembalikannya.
Kalau waktu habis, hasilnya `None`.

```python
hud = kapal.baca("VFR_HUD", timeout=2)
if hud:
    print(hud.groundspeed)
```

Sambil menunggu, `baca()` juga:

- memperbarui `mode` dan `armed` dari heartbeat,
- mencetak pesan kapal (`STATUSTEXT`) dengan awalan `[kapal]`,
- melempar `KapalError` kalau heartbeat hilang lebih lama dari `BATAS_HEARTBEAT`.

Hal yang perlu diingat:

- Pesan dengan jenis lain yang lewat selama menunggu **dibuang**.
- `baca(timeout=3)` tanpa `tipe` berarti "tunggu 3 detik sambil tetap memantau kapal". Pakai ini
  sebagai pengganti `time.sleep()`.

### `tutup()`

Menutup koneksi. **Tidak** menghentikan atau men-disarm kapal.

## Telemetri

### `minta_pesan(id_pesan, hz)`

Meminta satu jenis pesan dikirim `hz` kali per detik, lewat perintah `SET_MESSAGE_INTERVAL`
(nomor 511).

### `minta_telemetri(hz=4)`

Memanggil `minta_pesan()` untuk lima pesan. Panggil di awal misi, karena `posisi()`, `ke_titik()`,
dan tampilan laju di `gerak()` membutuhkan datanya.

| Pesan | Isi |
|---|---|
| `GLOBAL_POSITION_INT` | Posisi |
| `VFR_HUD` | Laju dan arah |
| `GPS_RAW_INT` | Status fix dan jumlah satelit |
| `SYS_STATUS` | Baterai |
| `SERVO_OUTPUT_RAW` | Output ke thruster |

### `posisi(timeout=3)`

Mengembalikan `(lat, lon)` dalam derajat. Melempar `KapalError` kalau posisi belum tersedia.

## Parameter

### `baca_param(nama)`

Mengembalikan nilai satu parameter. Dicoba sampai 3 kali sebelum melempar `KapalError`.

### `tulis_param(nama, nilai)`

Menulis parameter, membacanya ulang, lalu mengembalikan nilai yang tersimpan. Kalau nilainya
tidak cocok, melempar `KapalError`.

- Nilai tersimpan **permanen** di flight controller.
- Fungsi ini **tidak** memeriksa status arm. Penolakan saat ARMED ada di `02_set_kecepatan.py`,
  jadi periksa `kapal.armed` sendiri kalau memanggilnya dari script lain.

### `_tunggu_param(nama, timeout=1.5)`

Menunggu `PARAM_VALUE` dengan nama yang cocok. Mengembalikan `None` kalau waktu habis.

## Mode dan arming

### `_perintah(perintah, *param, percobaan=5)`

Mengirim `COMMAND_LONG` dan menunggu balasan `COMMAND_ACK`. Dipakai untuk mode, arm, disarm,
telemetri, dan kecepatan waypoint.

| Balasan | Hasil |
|---|---|
| `ACCEPTED` | Selesai |
| Selain `ACCEPTED` | `KapalError`: `Perintah ... ditolak` |
| Tidak ada dalam 1 detik | Dikirim ulang, total `percobaan` kali |
| Tetap tidak ada | `KapalError`: `Perintah ... tidak dijawab` |

### `_tunggu(syarat, timeout, pesan)`

Membaca heartbeat sampai fungsi `syarat()` bernilai `True`. Kalau waktu habis, melempar
`KapalError(pesan)`. ACK hanya berarti perintah diterima, jadi mode dan status arm tetap
dipastikan lewat heartbeat.

### `set_mode(nama)`

Pindah mode, misalnya `"GUIDED"`, `"HOLD"`, atau `"MANUAL"`, lalu menunggu konfirmasi heartbeat.

Kapal yang sudah ARMED tidak bisa masuk `GUIDED` sebelum GPS/EKF siap. Fungsi ini juga **tidak
bertanya** kepada operator: kalau kapal sedang dikemudikan di `MANUAL`, kendalinya langsung diambil.

### `arm(timeout=60)`

Mengaktifkan thruster. Dicoba ulang selama sekitar `timeout` detik karena EKF butuh waktu setelah
kapal dinyalakan. **Menolak** kalau kapal sudah ARMED.

### `pastikan_armed()`

Dipakai script 03 dan 04. Menunggu heartbeat baru, lalu:

```mermaid
flowchart TD
    A["pastikan_armed()"] --> B{"Ada heartbeat<br/>dalam 3 detik?"}
    B -- Tidak --> E["KapalError"]
    B -- Ya --> C{"Sudah ARMED?"}
    C -- Ya --> D["Lewati arm,<br/>_armed_oleh_program = True"]
    C -- Tidak --> F["arm()"]
```

Kapal yang di-arm orang lain, misalnya lewat remot, ikut menjadi tanggung jawab program.
Akibatnya `amankan()` akan men-disarm kapal itu saat program selesai.

### `disarm()`

Mematikan thruster dan memastikannya lewat heartbeat.

## Gerak

### `_pastikan_guided()`

Melempar `KapalError` kalau mode bukan `GUIDED` atau kapal DISARMED. Dipanggil terus selama
bergerak, sehingga program berhenti saat operator mengambil alih.

### `kirim_gerak(maju, belok=0.0)`

Mengirim **satu** perintah gerak, tanpa menunggu balasan.

| Parameter | Satuan | Arah |
|---|---|---|
| `maju` | m/s | Positif maju, negatif mundur |
| `belok` | derajat/detik | Positif kanan, negatif kiri |

ArduPilot menghentikan kapal kalau tidak ada perintah baru selama sekitar 3 detik, dengan pesan
`target not received last 3.0 secs, stopping`. Karena itu biasanya yang dipakai adalah `gerak()`.

### `gerak(maju, belok=0.0, durasi=5.0)`

Mengulang `kirim_gerak()` 5 kali per detik selama `durasi` detik, sambil mencetak laju dan arah
tiap detik.

```python
kapal.gerak(1.0, 0, 6)              # lurus 6 detik
kapal.gerak(1.0, belok=15, durasi=6)  # maju sambil belok kanan
kapal.gerak(0.0, 0, 3)              # berhenti 3 detik
```

Setelah `durasi` habis, fungsi ini tidak mengirim perintah berhenti. Perintah terakhir masih
berlaku sampai ada perintah baru, `HOLD`, atau timeout 3 detik. Script 03 memanggil `gerak()`
berulang sampai Ctrl+C ditekan.

### `kirim_arah(arah, laju)` dan `jalan_arah(arah, laju, durasi=5.0)`

`kirim_arah()` mengirim satu perintah menuju arah kompas (0 = utara, 90 = timur). `jalan_arah()`
mengulangnya selama `durasi` detik. Berbeda dari `gerak()`, haluannya dijaga oleh ArduPilot.

### `_ulangi(kirim, durasi)`

Memanggil fungsi `kirim` 5 kali per detik sambil memantau mode dan status arm. Dipakai `gerak()`
dan `jalan_arah()`.

### `set_kecepatan(mps)`

Mengubah laju menuju waypoint, tidak disimpan permanen. Di `GUIDED` hanya diterima setelah ada
target waypoint, jadi `ke_titik()` yang memanggilnya.

### `ke_titik(lat, lon, laju, radius=3.0, timeout=120)`

Menuju koordinat GPS dan menunggu sampai jaraknya tidak lebih dari `radius` meter. Melempar
`KapalError` kalau belum sampai dalam `timeout` detik.

Berbeda dari `gerak()`, targetnya hanya dikirim sekali. Kalau program mati paksa, kapal **terus
melaju** sampai target.

### `amankan()`

Menghentikan kapal di akhir program. Dipanggil otomatis oleh `jalankan()`.

| Kondisi | Tindakan |
|---|---|
| Program tidak bertanggung jawab atas arm, atau kapal sudah DISARMED | Tidak melakukan apa-apa |
| Mode bukan `GUIDED` | Kapal dibiarkan, karena operator memegang kendali. **Tetap ARMED** |
| Mode `GUIDED` | `HOLD`, lalu disarm. Disarm tetap dicoba walaupun `HOLD` gagal |

## Fungsi bantu di luar class

### `cek_batas(maju, belok=0.0)`

Melempar `KapalError` kalau nilainya melewati `BATAS_KECEPATAN` atau `BATAS_BELOK`. Nilai `nan`
ikut ditolak. Panggil juga sebelum arm supaya kesalahan ketahuan sebelum thruster aktif.

### `jarak_meter(lat1, lon1, lat2, lon2)`

Jarak dua koordinat dalam meter. Memakai pendekatan bidang datar, cukup untuk jarak di bawah 1 km.

### `geser_koordinat(lat, lon, utara, timur)`

Mengembalikan `(lat, lon)` baru yang bergeser sekian meter. Nilai negatif berarti ke selatan atau
barat.

```python
lat, lon = kapal.posisi()
tujuan = geser_koordinat(lat, lon, utara=10, timur=0)
kapal.ke_titik(*tujuan, laju=1.0)
```

### `konfirmasi_gerak(alamat)`

Meminta pengguna mengetik `YA` kalau alamatnya bukan `tcp:`. Alamat `tcp:` dianggap SITL, jadi
kapal asli yang disambungkan lewat TCP **tidak** akan meminta konfirmasi.

### `jalankan(misi, bergerak=False)`

Titik masuk semua script. Isi `bergerak=True` kalau misinya memutar thruster.

```mermaid
flowchart TD
    A["jalankan(misi)"] --> B["konfirmasi_gerak()<br/>kalau bergerak=True"]
    B --> C["Kapal(...)"]
    C --> D["misi(kapal)"]
    D -- "selesai, error, atau Ctrl+C" --> E["amankan()"]
    E --> F["tutup()"]
    F --> G["sys.exit(kode)"]
```

| Kode keluar | Arti |
|---|---|
| `0` | Misi selesai |
| `1` | `KapalError`, masalah koneksi, atau gagal mengamankan kapal |
| `130` | Dihentikan dengan Ctrl+C |

## Batasan pengaman

Pengaman di `kapal.py` hanya bekerja selama program hidup dan terhubung. Kapal bisa **tetap
ARMED** kalau:

- program dimatikan paksa (`kill -9`) atau koneksi putus,
- Ctrl+C ditekan lagi saat `amankan()` masih berjalan,
- Ctrl+C ditekan saat `arm()` masih menunggu balasan, karena program belum mencatat bahwa ia yang
  meng-arm kapal.

Tunggu sampai muncul `DISARMED`, dan selalu siapkan RC atau Mission Planner untuk mengambil alih.
Lihat juga [materi 5](05-menggerakkan-kapal.md) dan [materi 7](07-pixhawk-asli.md).
