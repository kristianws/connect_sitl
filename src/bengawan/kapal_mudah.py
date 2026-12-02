"""KapalMudah: cara singkat memakai class Kapal.

    with KapalMudah() as kapal:
        kapal.siap()
        kapal.maju(1.0, detik=5)

Semua fungsi gerak berjalan berurutan: baris berikutnya menunggu sampai selesai.
Sengaja tanpa thread, supaya kapal berhenti sendiri kalau program macet saat
mengirim perintah kecepatan.
"""

from __future__ import annotations  # supaya jalan di Python 3.9

import math
import sys
from dataclasses import dataclass
from time import monotonic

import config
from kapal import (
    Kapal,
    KapalError,
    cek_batas,
    geser_koordinat,
    jarak_meter,
    konfirmasi_gerak,
)


@dataclass(frozen=True)
class Status:
    mode: str
    armed: bool
    lat: float
    lon: float
    laju: float  # m/s
    arah: int  # derajat, 0 = utara
    baterai: float | None  # volt, None kalau tidak terbaca

    def __str__(self):
        baterai = "?" if self.baterai is None else f"{self.baterai:.1f}"
        return (
            f"{self.mode} {'ARMED' if self.armed else 'DISARMED'} "
            f"posisi={self.lat:.6f},{self.lon:.6f} "
            f"laju={self.laju:.1f} m/s arah={self.arah} baterai={baterai} V"
        )


class KapalMudah:
    def __init__(self, alamat=None, baud=None):
        self._alamat = alamat or config.ALAMAT
        self._baud = baud or config.BAUD
        self._kapal = None
        self._sudah_siap = False

    # ------------------------------------------------------- blok `with`

    def __enter__(self):
        try:
            self._kapal = Kapal(self._alamat, self._baud)
            self._kapal.minta_telemetri()
        except (KapalError, OSError) as e:
            print(f"GAGAL: {e}")
            if self._kapal:
                self._kapal.tutup()
            sys.exit(1)
        return self

    def __exit__(self, jenis, error, jejak):
        """Selalu amankan kapal, apa pun penyebab blok `with` berakhir."""
        kode = 0
        if isinstance(error, KeyboardInterrupt):
            print("\nDihentikan dengan Ctrl+C.")
            kode = 130
        elif isinstance(error, (KapalError, OSError)):
            print(f"GAGAL: {error}")
            kode = 1
        try:
            self._kapal.amankan()
        except (KapalError, OSError) as e:
            print(f"GAGAL MENGAMANKAN KAPAL: {e} Ambil alih lewat RC/MP!")
            kode = kode or 1
        finally:
            self._kapal.tutup()
        # Error lain (bug di program) dibiarkan tampil lengkap dengan traceback.
        if kode and (error is None or isinstance(
            error, (KeyboardInterrupt, KapalError, OSError)
        )):
            sys.exit(kode)
        return False

    # --------------------------------------------------------- persiapan

    def siap(self):
        """Masuk GUIDED dan arm. Thruster bisa langsung berputar."""
        konfirmasi_gerak(self._alamat)
        self._kapal.set_mode("GUIDED")
        self._kapal.pastikan_armed()
        self._sudah_siap = True

    def selesai(self):
        """HOLD lalu disarm. Dipanggil otomatis di akhir blok `with`."""
        self._sudah_siap = False
        self._kapal.amankan()

    def _cek_siap(self):
        if not self._sudah_siap:
            raise KapalError("Panggil kapal.siap() dulu sebelum bergerak.")

    # ------------------------------------------------------------- gerak

    def maju(self, laju, detik):
        _cek_positif(laju=laju, detik=detik)
        self._cek_siap()
        self._kapal.gerak(laju, 0, detik)

    def mundur(self, laju, detik):
        _cek_positif(laju=laju, detik=detik)
        self._cek_siap()
        self._kapal.gerak(-laju, 0, detik)

    def belok_kanan(self, derajat_per_detik, laju, detik):
        _cek_positif(derajat_per_detik=derajat_per_detik, laju=laju, detik=detik)
        self._cek_siap()
        self._kapal.gerak(laju, derajat_per_detik, detik)

    def belok_kiri(self, derajat_per_detik, laju, detik):
        _cek_positif(derajat_per_detik=derajat_per_detik, laju=laju, detik=detik)
        self._cek_siap()
        self._kapal.gerak(laju, -derajat_per_detik, detik)

    def berhenti(self, detik=3):
        """Perintahkan laju nol. Kapal tetap ARMED."""
        _cek_positif(detik=detik)
        self._cek_siap()
        self._kapal.gerak(0, 0, detik)

    def jalan_ke_arah(self, arah, laju, detik):
        """Melaju ke arah kompas dan mempertahankannya (0 = utara, 90 = timur)."""
        _cek_positif(laju=laju, detik=detik)
        if not 0 <= arah <= 360:
            raise KapalError("arah harus di antara 0 dan 360 derajat.")
        self._cek_siap()
        self._kapal.jalan_arah(arah, laju, detik)

    # ---------------------------------------------------------- navigasi

    def pergi_ke(self, lat, lon, laju=None):
        """Menuju koordinat GPS dan menunggu sampai tiba."""
        self.ikuti([(lat, lon)], laju)

    def geser(self, utara, timur, laju=None):
        """Berpindah sekian meter dari posisi sekarang. Negatif = selatan/barat."""
        self.ikuti([geser_koordinat(*self._kapal.posisi(), utara, timur)], laju)

    def ikuti(self, titik, laju=None):
        """Datangi daftar [(lat, lon), ...] secara berurutan."""
        self._cek_siap()
        laju = config.LAJU_WAYPOINT if laju is None else laju
        _cek_positif(laju=laju)
        cek_batas(laju)
        # Periksa semua titik dulu, supaya kapal tidak berhenti di tengah rute.
        awal = self._kapal.posisi()
        for nomor, (lat, lon) in enumerate(titik, 1):
            jarak = jarak_meter(*awal, lat, lon)
            if not jarak <= config.BATAS_JARAK:
                raise KapalError(
                    f"Titik {nomor} berjarak {jarak:.0f} m dari kapal, "
                    f"batasnya {config.BATAS_JARAK:g} m."
                )
        for nomor, (lat, lon) in enumerate(titik, 1):
            print(f"Titik {nomor}/{len(titik)}: {lat:.6f}, {lon:.6f}")
            self._kapal.ke_titik(lat, lon, laju, config.RADIUS_SAMPAI)

    # -------------------------------------------------- data & parameter

    def status(self):
        """Ambil data terbaru. Contoh: kapal.status().laju"""
        lat, lon = self._kapal.posisi()
        hud = self._kapal.baca("VFR_HUD", 3)
        bat = self._kapal.baca("SYS_STATUS", 3)
        if hud is None or bat is None:
            raise KapalError("Telemetri belum lengkap.")
        volt = bat.voltage_battery
        return Status(
            mode=self._kapal.mode,
            armed=self._kapal.armed,
            lat=lat,
            lon=lon,
            laju=hud.groundspeed,
            arah=hud.heading,
            baterai=None if volt == 65535 else volt / 1000,
        )

    def baca_param(self, nama):
        return round(self._kapal.baca_param(nama), 6)

    def ubah_param(self, nama, nilai):
        """Tulis parameter PERMANEN. Hanya boleh saat kapal disarm."""
        if not math.isfinite(nilai):
            raise KapalError(f"Nilai {nama} harus angka biasa.")
        if self._kapal.baca("HEARTBEAT", 3) is None or self._kapal.armed:
            raise KapalError("Disarm dulu sebelum mengubah parameter.")
        return round(self._kapal.tulis_param(nama, nilai), 6)

    def tunggu(self, detik):
        """Pengganti time.sleep() yang tetap memantau kapal dan operator."""
        _cek_positif(detik=detik)
        # Kalau program ini yang memegang kendali, operator boleh mengambil alih.
        self._kapal.baca(timeout=0.01)  # perbarui status dulu
        memegang_kendali = self._kapal.armed and self._kapal.mode == "GUIDED"
        selesai = monotonic() + detik
        while (sisa := selesai - monotonic()) > 0:
            self._kapal.baca(timeout=min(sisa, 0.5))
            if memegang_kendali and (
                self._kapal.mode != "GUIDED" or not self._kapal.armed
            ):
                raise KapalError("Operator mengambil alih. Program berhenti.")


def _cek_positif(**nilai):
    """Tolak nol, negatif, nan, dan tak hingga."""
    for nama, angka in nilai.items():
        if not 0 < angka < math.inf:
            raise KapalError(f"{nama} harus angka lebih dari 0, bukan {angka}.")
