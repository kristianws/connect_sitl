# 1. Konsep Dasar

## Istilah

| Istilah | Arti |
|---|---|
| **Pixhawk** | Hardware flight controller |
| **ArduPilot** | Firmware yang berjalan di Pixhawk. Untuk kapal dipakai **ArduPilot Rover** |
| **PX4** | Firmware lain yang juga bisa berjalan di Pixhawk. **Tidak dipakai di materi ini** |
| **SITL** | Firmware ArduPilot yang dijalankan di komputer dengan sensor dan fisika simulasi |
| **MAVLink** | Protokol pesan antara flight controller, Mission Planner, dan Python |
| **pymavlink** | Library Python untuk MAVLink |
| **Mission Planner (MP)** | Aplikasi ground station untuk memantau dan mengatur kapal |

"Pixhawk PX4" sering disebut sebagai satu benda, padahal Pixhawk adalah hardware dan PX4
adalah firmware. Script di repo ini memakai mode `GUIDED` dan parameter ArduPilot, jadi
tidak bisa langsung dipakai di firmware PX4.

## Pesan MAVLink yang dipakai

| Pesan | Arah | Fungsi |
|---|---|---|
| `HEARTBEAT` | kapal → Python | Tanda hidup, mode, dan status arm |
| `COMMAND_LONG` / `COMMAND_ACK` | dua arah | Perintah dan jawabannya |
| `PARAM_REQUEST_READ`, `PARAM_SET` / `PARAM_VALUE` | dua arah | Baca dan tulis parameter |
| `SET_POSITION_TARGET_LOCAL_NED` | Python → kapal | Perintah kecepatan dan belok |
| `SET_POSITION_TARGET_GLOBAL_INT` | Python → kapal | Perintah menuju koordinat |
| `STATUSTEXT` | kapal → Python | Pesan teks, misalnya alasan gagal arm |

## System ID

Setiap peserta MAVLink punya ID. Di sini kapal memakai `1`, Mission Planner `255`,
dan program Python `254`.

## Mode yang perlu dikenal

| Mode | Perilaku |
|---|---|
| `MANUAL` | Remote RC mengendalikan thruster langsung |
| `GUIDED` | Kapal mengikuti perintah dari Python atau MP |
| `HOLD` | Thruster netral. Kapal **masih bisa hanyut** |
| `LOITER` | Kapal aktif menjaga posisi dengan GPS |
| `AUTO` | Menjalankan misi yang tersimpan |
| `RTL` | Kembali ke titik home |

## Kapal dua thruster

Kapal berbelok lewat selisih dorongan, tanpa rudder.

| Thruster kiri | Thruster kanan | Gerak |
|---|---|---|
| maju | maju | Lurus |
| lebih kuat | lebih lemah | Belok kanan |
| lebih lemah | lebih kuat | Belok kiri |
| maju | mundur | Berputar ke kanan |

Parameter utamanya:

```
FRAME_CLASS     = 2    Boat
SERVO1_FUNCTION = 73   Throttle Left
SERVO3_FUNCTION = 74   Throttle Right
```
