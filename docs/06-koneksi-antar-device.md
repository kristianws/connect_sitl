# 6. Koneksi Antar-Device

```
Device A (Python) ──WiFi, TCP IP_B:5762──► Device B (Windows): SITL ◄── Mission Planner
```

## Device B

1. Jalankan SITL sesuai [materi 2](02-setup-sitl.md).
2. Set profil WiFi ke **Private** di Settings → Network & Internet.
3. Buka port di PowerShell **sebagai Administrator**:

   ```powershell
   New-NetFirewallRule -DisplayName "SITL Bengawan" -Direction Inbound -Protocol TCP -LocalPort 5762,5763 -Profile Private -Action Allow
   ```

4. Jalankan `ipconfig`, catat **IPv4 Address** milik adapter WiFi.

Setelah latihan selesai, hapus aturannya:

```powershell
Remove-NetFirewallRule -DisplayName "SITL Bengawan"
```

## Device A

Tes port dulu:

```bash
nc -vz IP_B 5762                              # Linux/macOS
Test-NetConnection IP_B -Port 5762            # Windows PowerShell
```

Isi `ALAMAT = "tcp:IP_B:5762"` di `src/config.py`, lalu jalankan:

```bash
python 01_cek_koneksi.py
```

## Catatan jaringan

- WiFi kampus sering memblokir koneksi antar-device. Pakai router sendiri atau hotspot HP.
- IP bisa berubah setelah WiFi tersambung ulang. Cek lagi dengan `ipconfig`.
- Port SITL **tidak memakai password**. Siapa pun di jaringan yang sama bisa mengendalikan
  kapal simulasi, jadi jangan pakai WiFi publik.

## Checklist pengujian

- [ ] SITL `motorboat-skid` berjalan dan kapal muncul di peta Mission Planner
- [ ] `param/sitl_latihan.param` sudah dimuat
- [ ] Device A bisa membuka port 5762 di Device B
- [ ] `01_cek_koneksi.py` menampilkan telemetri
- [ ] `02_set_kecepatan.py` dengan `UBAH_PARAMETER = {"WP_SPEED": 1.2}` berhasil, dan nilainya berubah di MP setelah **Refresh Params**
- [ ] `03_gerak_kapal.py` menggerakkan kapal di peta MP
- [ ] `04_waypoint.py` menyelesaikan empat titik
- [ ] Mode diganti ke `HOLD` dari MP saat script 03 berjalan: script berhenti sendiri
- [ ] WiFi Device A dimatikan saat script 03 berjalan: kapal berhenti setelah sekitar 3 detik
- [ ] Setelah uji WiFi, kapal di-disarm dari MP
