# 7. Pixhawk Asli

> Bagian ini belum diuji di hardware. Kerjakan bersama orang yang berpengalaman dan
> ikuti manual ESC serta thruster yang dipakai.

## Aturan keselamatan

- **Lepas baling-baling** sampai semua uji di darat selesai.
- Remote RC menyala, dengan saklar ke `MANUAL` dan `HOLD`.
- Sediakan pemutus daya thruster yang mudah dijangkau.
- Jangan menonaktifkan arming check untuk "mengakali" gagal arm.
- Uji pertama di air: kapal diikat tali, area kosong, laju rendah.

## Koneksi

```
Python (Device A) ──USB──► Pixhawk ◄──radio telemetri── Mission Planner (Device B)
```

Satu port serial hanya bisa dibuka satu program, jadi MP memakai radio telemetri.

Di `src/config.py`:

```python
ALAMAT = "/dev/ttyACM0"   # Linux
ALAMAT = "COM5"           # Windows
```

Jalankan `python 01_cek_koneksi.py` dulu.

Kalau Linux menolak akses: `sudo usermod -aG dialout $USER`, lalu logout dan login lagi.
Untuk koneksi selain TCP, script 03 dan 04 meminta konfirmasi `YA` sebelum bergerak.

## Wiring

| Pixhawk | Tujuan |
|---|---|
| MAIN OUT 1 | Sinyal ESC thruster kiri |
| MAIN OUT 3 | Sinyal ESC thruster kanan |
| GND output | GND sinyal kedua ESC |
| POWER | Power module |
| GPS/I2C | GPS dan kompas, jauh dari kabel arus besar |

Baterai thruster masuk ke ESC, **bukan** ke Pixhawk.

## Setup awal di Mission Planner

1. **SETUP → Install Firmware → Rover**.
2. Simpan backup parameter lewat **Full Parameter List → Save to file**.
3. Set parameter berikut, lalu reboot:

   ```
   FRAME_CLASS     = 2
   SERVO1_FUNCTION = 73
   SERVO3_FUNCTION = 74
   ```

4. Kalibrasi akselerometer, kompas, dan radio.
5. Atur flight mode RC.

## ESC

| Tipe | Netral | Catatan |
|---|---|---|
| Dua arah (maju-mundur) | Biasanya 1500 us | Cocok untuk berputar di tempat |
| Satu arah | Biasanya 1000 us | Tidak bisa mundur atau berputar di tempat. Tuning belok berbeda |

Set `SERVO1_MIN/TRIM/MAX` dan `SERVO3_MIN/TRIM/MAX` sesuai manual ESC. Contoh umum untuk ESC
dua arah adalah 1100/1500/1900, tetapi **jangan dipakai tanpa mengecek manual**.

Kalau dorongan mundur lebih lemah, gunakan `MOT_THST_ASYM`. Nilai 2 berarti dorongan maju dua
kali lebih kuat daripada mundur.

## Cek arah thruster

Tanpa baling-baling, buka **SETUP → Optional Hardware → Motor Test**, pakai throttle kecil.

| Gejala | Perbaikan |
|---|---|
| Thruster kiri dan kanan tertukar | Tukar kabel sinyal, atau tukar nilai `SERVO1_FUNCTION` dan `SERVO3_FUNCTION` |
| Satu thruster terbalik | Ubah `SERVOx_REVERSED` pada output tersebut |

Lalu uji di `MANUAL`: stik maju memutar keduanya maju, stik kanan membuat thruster kiri lebih kuat.

## Failsafe

| Parameter | Nilai awal | Fungsi |
|---|---|---|
| `FS_THR_ENABLE` | 1 | Aktif saat sinyal RC hilang |
| `FS_GCS_ENABLE` | 1 | Aktif saat heartbeat Mission Planner hilang |
| `FS_ACTION` | 2 | `HOLD` |

- Python memakai ID 254, sedangkan failsafe GCS memantau ID 255. Jadi yang dipantau adalah
  **Mission Planner, bukan program Python**.
- `HOLD` tidak melawan arus. Pertimbangkan `6` (Loiter atau Hold) setelah `LOITER` terbukti stabil.
- Uji setiap failsafe tanpa baling-baling: matikan RC, lalu putuskan radio telemetri.

## Checklist

Di darat, tanpa baling-baling:

- [ ] `01_cek_koneksi.py` menampilkan telemetri dan `fix` 3 atau lebih
- [ ] Arah kedua thruster benar
- [ ] Saklar RC ke `MANUAL` dan `HOLD` berfungsi
- [ ] Failsafe RC dan GCS bekerja
- [ ] `03_gerak_kapal.py` dengan laju 0.3 di `DAFTAR_GERAK` memutar thruster, dan Ctrl+C menghentikannya
- [ ] Mengganti mode dari RC membuat script berhenti

Di air, kapal diikat:

- [ ] `MANUAL` terkendali
- [ ] `CRUISE_SPEED` dan `CRUISE_THROTTLE` sudah diukur
- [ ] `03_gerak_kapal.py` dengan laju 0.5 di `DAFTAR_GERAK`
- [ ] Tanpa tali: `04_waypoint.py` dengan `LAJU_WAYPOINT = 0.5` dan `SISI_PERSEGI = 10`
