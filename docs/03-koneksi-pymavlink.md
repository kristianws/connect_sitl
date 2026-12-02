# 3. Koneksi pymavlink

## Contoh paling kecil

```python
from pymavlink import mavutil

kapal = mavutil.mavlink_connection("tcp:IP_B:5762", source_system=254)

while True:
    msg = kapal.recv_match(type="HEARTBEAT", blocking=True)
    if msg.autopilot == mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA:
        break

print("Terhubung, mode:", mavutil.mode_string_v10(msg))
```

Heartbeat disaring karena ArduPilot bisa meneruskan heartbeat milik Mission Planner ke
Python. Tanpa penyaringan, program bisa salah mengira MP sebagai kapal.

## Alamat koneksi

Isi `ALAMAT` di [src/config.py](../src/config.py):

| Target | `ALAMAT` |
|---|---|
| SITL di device lain | `"tcp:IP_B:5762"` |
| SITL di device yang sama | `"tcp:127.0.0.1:5762"` |
| Pixhawk USB di Linux | `"/dev/ttyACM0"` |
| Pixhawk USB di Windows | `"COM5"` (cek Device Manager) |
| Radio telemetri di Linux | `"/dev/ttyUSB0"` dan `BAUD = 57600` |

## Menjalankan script

```bash
python 01_cek_koneksi.py
```

Output dari pengujian:

```
Terhubung: system 1, mode MANUAL
MANUAL   DISARMED fix=6 sat=10 lat=-35.363261 lon=149.165230 laju=0.0 m/s arah=356 baterai=12.6 V
```

| Kolom | Arti |
|---|---|
| `fix` | 3 ke atas berarti posisi 3D tersedia |
| `sat` | Jumlah satelit |
| `laju` | Kecepatan terhadap bumi |
| `arah` | Haluan, 0 = utara, 90 = timur |

Script ini tidak menggerakkan kapal. Jalankan ini dulu setiap kali mengganti jaringan atau kabel.

## Yang dilakukan `kapal.py`

- Menolak kendaraan selain Rover/Boat.
- Meminta telemetri dengan `MAV_CMD_SET_MESSAGE_INTERVAL`.
- Menunggu `COMMAND_ACK` setelah setiap `COMMAND_LONG`.
- Menganggap koneksi putus kalau heartbeat hilang lebih dari `BATAS_HEARTBEAT` (5 detik).
