# 4. Setting Kecepatan Flight Controller

## Parameter

| Parameter | Fungsi |
|---|---|
| `CRUISE_SPEED` | Laju acuan (m/s) |
| `CRUISE_THROTTLE` | Throttle (%) yang dibutuhkan untuk mencapai `CRUISE_SPEED` |
| `WP_SPEED` | Laju menuju waypoint (m/s) |
| `ATC_SPEED_P`, `ATC_SPEED_I` | Gain pengendali laju |
| `ATC_ACCEL_MAX` | Percepatan maksimum (m/s/s) |
| `MOT_THR_MAX` | Batas throttle (%) |
| `MOT_SLEWRATE` | Seberapa cepat throttle boleh berubah (%/detik, 0 = tanpa batas) |

`CRUISE_SPEED` dan `CRUISE_THROTTLE` adalah **pasangan hasil ukur**. ArduPilot memakainya
untuk menebak throttle awal, lalu PID mengoreksi sisanya.

## Membaca dan mengubah

Atur `UBAH_PARAMETER` di [src/config.py](../src/config.py):

```python
UBAH_PARAMETER = {}                                    # hanya membaca
UBAH_PARAMETER = {"WP_SPEED": 1.5, "MOT_THR_MAX": 60}  # mengubah
```

Lalu jalankan `python 02_set_kecepatan.py`. Setelah berhasil, **kosongkan lagi** menjadi `{}`
supaya nilainya tidak tertulis ulang saat script dijalankan berikutnya.

Nilai **tersimpan permanen** di flight controller. Script menolak perubahan saat kapal armed,
lalu membaca ulang nilainya untuk memastikan tersimpan. Catat nilai lama sebelum mengubah.

## Studi kasus: akibat baseline yang salah

Hasil di SITL saat kapal diminta melaju 1 m/s:

| `CRUISE_THROTTLE` | Puncak laju yang tercatat | Lintasan waypoint persegi |
|---|---|---|
| 75 (bawaan) | 2,1 m/s | Macet di titik 2 |
| 9 | 1,0-1,2 m/s | Keempat titik tercapai |

Dengan nilai 75, throttle awal terlalu besar sehingga laju melonjak, lalu dikoreksi berlebihan.
Model simulasi ini juga hampir tidak bisa berbelok saat lajunya mendekati nol, sehingga
kapal macet di tikungan.

**Angka 9 hanya berlaku untuk simulasi.** Ukur sendiri untuk kapal asli.

## Mengukur di kapal asli

1. Atur satu saklar RC ke fungsi **Learn Cruise Speed** (`RCx_OPTION = 50`).
2. Arm di mode `MANUAL`, jalan lurus dengan throttle 50-80% di air tenang.
3. Naikkan saklar beberapa detik, lalu turunkan.
4. Cari pesan `Cruise Learned: Thr:XX Speed:YY` di Mission Planner.

## Urutan tuning

1. `CRUISE_SPEED` dan `CRUISE_THROTTLE`.
2. `ATC_SPEED_P`: naikkan kalau lambat mencapai target, turunkan kalau tersendat.
3. `ATC_SPEED_I`: naikkan kalau target tidak pernah tercapai. Biasanya lebih kecil dari P.
4. `ATC_ACCEL_MAX` sesuai kemampuan kapal.
5. Belok: `ATC_STR_RAT_FF`, lalu `ATC_STR_RAT_P` dan `ATC_STR_RAT_I`.

Untuk melihat grafiknya, set `GCS_PID_MASK = 2`, centang **Tuning** di Mission Planner, lalu
tampilkan `piddesired` dan `pidachieved`.

Panduan resmi: [Tuning Speed and Throttle](https://ardupilot.org/rover/docs/rover-tuning-throttle-and-speed.html)

## Mengubah kecepatan sementara

`MAV_CMD_DO_CHANGE_SPEED` mengubah laju waypoint tanpa menyimpannya. Di `GUIDED`, perintah ini
**ditolak** kalau belum ada target waypoint, jadi `ke_titik()` mengirim target dulu baru laju.

Batas aman Python ada di `config.py`: `BATAS_KECEPATAN` (2 m/s) dan `BATAS_BELOK` (45 derajat/detik).
Batas ini membatasi **perintah**, bukan laju sebenarnya.
