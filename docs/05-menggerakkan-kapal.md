# 5. Menggerakkan Kapal

## Urutan wajib

```
connect → heartbeat → GUIDED → arm → kirim perintah → berhenti → HOLD → disarm
```

Kapal langsung berusaha **menjaga posisi** begitu armed di `GUIDED`, jadi thruster bisa
berputar sebelum ada perintah gerak.

## Cara 1: kecepatan dan belok

Susun gerakan di [src/config.py](../src/config.py), lalu jalankan `python 03_gerak_kapal.py`:

```python
# (maju m/s, belok derajat/detik, durasi detik)
DAFTAR_GERAK = [
    (1.0, 0, 6),     # lurus
    (1.0, 15, 6),    # belok kanan
    (1.0, -15, 6),   # belok kiri
    (0.0, 0, 3),     # berhenti
]
```

Script mengirim setiap baris lewat `kapal.gerak(maju, belok, durasi)`.

Pesannya `SET_POSITION_TARGET_LOCAL_NED` dengan frame `MAV_FRAME_BODY_NED` (relatif terhadap
haluan) dan `type_mask = 1511` (pakai kecepatan dan yaw rate, abaikan sisanya).

Contoh hasil di SITL:

```
Gerak: maju +1.0 m/s, belok +15 deg/s, 6 s
  laju  1.0 m/s  arah 351
  laju  1.0 m/s  arah   3
  laju  1.0 m/s  arah  15
  laju  1.0 m/s  arah  31
```

`belok=0` berarti "jangan berputar", bukan "pertahankan haluan". Haluan bisa bergeser pelan.

## Cara 2: koordinat GPS

Atur di `config.py`, lalu jalankan `python 04_waypoint.py`:

```python
LAJU_WAYPOINT = 1.5   # m/s
SISI_PERSEGI = 15     # meter
RADIUS_SAMPAI = 3.0   # meter
```

Kapal menempuh lintasan persegi dari posisinya saat itu. Pesannya
`SET_POSITION_TARGET_GLOBAL_INT` dengan `type_mask = 3580`. Titik dianggap tercapai dalam
`RADIUS_SAMPAI`.

## Apa yang terjadi kalau program mati?

Diuji di SITL dengan `kill -9`:

| Cara gerak | Setelah program mati |
|---|---|
| Kecepatan | Perintah berakhir setelah sekitar 3 detik, lalu kapal berhenti. **Tetap ARMED** |
| Waypoint | Kapal **terus melaju** sampai target, lalu diam di sana. **Tetap ARMED** |

Karena itu operator RC atau MP harus selalu siap mengambil alih.

## Pengaman di `kapal.py`

| Kejadian | Reaksi |
|---|---|
| Ctrl+C atau error | `HOLD`, lalu disarm |
| Operator mengganti mode dari RC/MP | Program berhenti mengirim dan **tidak melawan operator** |
| Kapal sudah armed (RC, MP, atau sisa program) | Arm dilewati. Program **mengambil alih** ke `GUIDED` dan langsung bergerak, lalu disarm saat selesai |
| Perintah melewati batas, termasuk `nan` | Ditolak sebelum arm |
| Koneksi putus | Program memberi peringatan, tetapi **tidak bisa** menghentikan kapal |

Pengaman ini bukan pengganti failsafe di flight controller. Lihat [materi 7](07-pixhawk-asli.md).
