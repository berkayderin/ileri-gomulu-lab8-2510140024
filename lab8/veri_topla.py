"""
Etiketli veri toplama (Raspberry Pi). Final şablonundaki veri_topla.py temel alındı.

Eklenenler: kaydı denetler (eksik örnek, donmuş sensör, I2C hatası) ve her kaydı
veri/kayit_defteri.csv'ye işler. Sorunlu kayıt silinmez, durumu "hatali" yazılır;
egit.py bu kayıtları kullanmaz.

Kullanım:  python veri_topla.py --etiket durgun --kisi kisi1
"""
import argparse
import csv
import os
import sys
import time

import serial

from ozellik import ORNEKLEME_HZ, SUTUNLAR
from protokol import coz, imu_coz

DEFTER_SUTUNLARI = ["dosya", "sinif", "kisi", "tarih", "ornek", "kirpilma_yuzde", "durum", "not"]


def denetle(kayit, sure, i2c_hatasi):
    """kayit: [(t_ms, [ax, ay, az], [gx, gy, gz]), ...] -> sorun metinleri"""
    sorunlar = []
    if len(kayit) < 0.95 * ORNEKLEME_HZ * sure:
        sorunlar.append(f"az ornek ({len(kayit)})")
    ayni = sum(o[1:] == s[1:] for o, s in zip(kayit, kayit[1:]))
    if ayni > 0.05 * len(kayit):
        sorunlar.append(f"sensor donmus ({ayni} tekrar)")
    if i2c_hatasi:
        sorunlar.append(f"I2C hatasi ({i2c_hatasi})")
    return sorunlar


def kirpilma_yuzdesi(kayit) -> float:
    """Ölçüm aralığının (±2 g, ±250 °/s) sınırına dayanan örneklerin yüzdesi"""
    n = sum(max(map(abs, a)) >= 1.999 or max(map(abs, w)) >= 250.0 for _, a, w in kayit)
    return 100 * n / max(len(kayit), 1)


def deftere_yaz(klasor, satir):
    yol = os.path.join(klasor, "kayit_defteri.csv")
    yeni = not os.path.exists(yol)
    with open(yol, "a", newline="", encoding="utf-8") as f:
        yaz = csv.writer(f)
        if yeni:
            yaz.writerow(DEFTER_SUTUNLARI)
        yaz.writerow(satir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etiket", required=True)
    ap.add_argument("--kisi", required=True, help="hareketi yapan; ad yerine kisi1, kisi2")
    ap.add_argument("--not", dest="aciklama", default="")
    ap.add_argument("--sure", type=float, default=30.0, help="saniye")
    ap.add_argument("--port", default="/dev/serial0")
    ap.add_argument("--klasor", default="veri")
    a = ap.parse_args()

    ser = serial.Serial(a.port, 115200, timeout=1)
    for i in (3, 2, 1):
        print(f"{a.etiket}: {i}...", flush=True)
        time.sleep(1)
    ser.reset_input_buffer()                        # geri sayımda birikenler atılır
    print(f"{a.etiket}: KAYIT ({a.sure:.0f} s)", flush=True)

    kayit, i2c_hatasi = [], 0
    zaman = time.localtime()
    bitis = time.monotonic() + a.sure
    while time.monotonic() < bitis:
        alanlar = coz(ser.readline().decode("ascii", errors="replace"))
        if alanlar and alanlar[0] == "IMU" and len(alanlar) == 8:
            kayit.append(imu_coz(alanlar))
        elif alanlar == ["ERR", "I2C"]:
            i2c_hatasi += 1
    ser.close()

    os.makedirs(os.path.join(a.klasor, a.etiket), exist_ok=True)
    dosya = os.path.join(a.etiket, time.strftime("%Y%m%d_%H%M%S", zaman) + ".csv")
    with open(os.path.join(a.klasor, dosya), "w", newline="") as f:
        yaz = csv.writer(f)
        yaz.writerow(["esp_zaman_ms"] + SUTUNLAR)
        for t, ivme, donu in kayit:
            yaz.writerow([t] + [f"{v:.3f}" for v in ivme] + [f"{v:.2f}" for v in donu])

    sorunlar, kirpilma = denetle(kayit, a.sure, i2c_hatasi), kirpilma_yuzdesi(kayit)
    deftere_yaz(a.klasor, [dosya, a.etiket, a.kisi, time.strftime("%Y-%m-%d %H:%M:%S", zaman), len(kayit),
                           f"{kirpilma:.1f}", "hatali" if sorunlar else "tamam",
                           "; ".join(filter(None, [a.aciklama] + sorunlar))])
    print(f"{len(kayit)} örnek, kırpılma %{kirpilma:.1f}: {dosya}")
    if sorunlar:
        print("HATALI KAYIT:", "; ".join(sorunlar))
        sys.exit(2)


if __name__ == "__main__":
    main()
