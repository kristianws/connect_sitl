# 2. Setup SITL di Mission Planner (Device B)

Device B memakai Windows dengan [Mission Planner](https://ardupilot.org/planner/docs/mission-planner-installation.html).
SITL sudah tersedia di dalamnya, jadi tidak perlu WSL atau build ArduPilot.

> Langkah di halaman ini disusun dari source code dan dokumentasi Mission Planner, tetapi
> belum dicoba di Windows. Catat kalau ada tampilan yang berbeda.

## Menjalankan SITL

1. Buka tab **SIMULATION**.
2. Di kolom **Model**, **ketik** `motorboat-skid`. Nama ini tidak ada di daftar dropdown.
3. Geser penanda home ke perairan lokasi uji kalau diperlukan.
4. Klik ikon **Rover**, lalu pilih **Stable**. Unduhan pertama butuh internet.
5. Mission Planner akan tersambung sendiri ke SITL lewat port `5760`.

Jangan menutup jendela SITL selama latihan.

## Memuat parameter latihan

Parameter bawaan `motorboat-skid` kurang cocok dengan model kapalnya. Muat
[param/sitl_latihan.param](../param/sitl_latihan.param):

1. Buka **CONFIG → Full Parameter List**.
2. Klik **Load from file**, pilih file tersebut.
3. Klik **Write Params**.

| Parameter | Bawaan | Latihan | Alasan |
|---|---|---|---|
| `CRUISE_THROTTLE` | 75 | 9 | Throttle yang sesuai untuk 3 m/s di model simulasi ini |
| `WP_SPEED` | 3 | 1.5 | Lebih pelan supaya mudah diamati |
| `SIM_TIDE_SPEED` | 0.5 | 0 | Mematikan arus |
| `SIM_WIND_SPD` | 3 | 0 | Mematikan angin |
| `SIM_WAVE_ENABLE` | 1 | 0 | Mematikan ombak |

**File ini hanya untuk SITL. Jangan dimuat ke Pixhawk asli.**

## Kalau `motorboat-skid` gagal

Pilih `motorboat` dari dropdown. Script tetap bisa dipakai karena perintahnya sama, tetapi
yang disimulasikan adalah satu motor dengan rudder, bukan dua thruster.

## Port SITL

| Port | Pemakai |
|---|---|
| `5760` | Mission Planner |
| `5762` | Program Python utama |
| `5763` | Program cadangan |

Satu port hanya melayani satu program dalam satu waktu.
