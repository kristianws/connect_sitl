# Materi Magang Bengawan: Python, ArduPilot, dan Kapal Dua Thruster

Belajar mengendalikan kapal ArduPilot Rover dari Python dengan `pymavlink`,
mulai dari simulasi (SITL) sampai Pixhawk asli.

```mermaid
flowchart LR
    subgraph A["Device A"]
        PY["Program Python"]
    end
    subgraph B["Device B (Windows)"]
        SITL["SITL ArduRover"]
        MP["Mission Planner"]
    end
    PY -- "WiFi, TCP 5762" --> SITL
    MP -- "TCP 5760 (lokal)" --> SITL
```

Kedua device harus berada di jaringan yang sama. Device A boleh Linux, Windows, atau macOS.

## Mulai cepat

**Device B:** ikuti [02-setup-sitl.md](docs/02-setup-sitl.md), lalu catat alamat IP-nya.

**Device A:**

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

```

Buka [src/config.py](src/config.py), lalu isi `ALAMAT` dengan IP Device B:

```python
ALAMAT = "tcp:192.168.1.20:5762"
```

Jalankan script secara berurutan:

```bash
cd src
python 01_cek_koneksi.py
python 02_set_kecepatan.py
python 03_gerak_kapal.py
python 04_waypoint.py
```

## Daftar materi

| No | Materi | Script |
|---|---|---|
| 1 | [Konsep dasar](docs/01-konsep.md) | - |
| 2 | [Setup SITL di Mission Planner](docs/02-setup-sitl.md) | - |
| 3 | [Koneksi pymavlink](docs/03-koneksi-pymavlink.md) | `01_cek_koneksi.py` |
| 4 | [Setting kecepatan](docs/04-setting-kecepatan.md) | `02_set_kecepatan.py` |
| 5 | [Menggerakkan kapal](docs/05-menggerakkan-kapal.md) | `03_gerak_kapal.py`, `04_waypoint.py` |
| 6 | [Koneksi antar-device](docs/06-koneksi-antar-device.md) | semua |
| 7 | [Pixhawk asli](docs/07-pixhawk-asli.md) | semua |
| 8 | [Troubleshooting dan latihan](docs/08-troubleshooting.md) | - |
| 9 | [Penjelasan isi repo dan kode](docs/09-penjelasan-kode.md) | semua |
| 10 | [Penjelasan `kapal.py` dan class `Kapal`](docs/10-class-kapal.md) | semua |
| 11 | [KapalMudah, antarmuka sederhana](docs/11-kapal-mudah.md) | `05_contoh_mudah.py` |

Susunan kode:

| File | Isi |
|---|---|
| [src/config.py](src/config.py) | Semua pengaturan: alamat, batas aman, gerakan, waypoint |
| [src/kapal.py](src/kapal.py) | Fungsi koneksi, parameter, arming, dan gerak |
| [src/bengawan/](src/bengawan/kapal_mudah.py) | Class `KapalMudah`, antarmuka sederhana di atas `kapal.py` |
| `src/01` - `src/05` | Script latihan |

## Status pengujian

| Bagian | Status |
|---|---|
| Script 01-05 ke SITL ArduRover 4.7.3 `motorboat-skid` di Linux | Sudah diuji |
| Koneksi lewat alamat IP WiFi, masih di laptop yang sama | Sudah diuji |
| Ctrl+C, program dimatikan paksa, koneksi putus, operator mengambil alih | Sudah diuji |
| SITL dari Mission Planner di Windows | **Belum**, pakai checklist di materi 6 |
| Koneksi antara dua device berbeda | **Belum**, pakai checklist di materi 6 |
| Pixhawk, ESC, dan thruster asli | **Belum**, pakai checklist di materi 7 |

## Keselamatan

Script 03 dan 04 memutar thruster. Di kapal asli, lepas baling-baling saat uji pertama
dan siapkan remote RC. Baca [materi 7](docs/07-pixhawk-asli.md) sebelum menyambungkan Pixhawk.
