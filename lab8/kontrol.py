"""
Kayıttan önce bağlantı denetimi: 5 s ölçüm dinler, sonra LED'i 1 s yakar.

Kullanım:  python kontrol.py        # sensörü bu sırada hareketsiz tutun
"""
import argparse
import math
import time

import serial

from protokol import coz, imu_coz, kodla


def ack_bekle(ser, komut, sure=1.0) -> bool:
    bitis = time.monotonic() + sure
    while time.monotonic() < bitis:
        alanlar = coz(ser.readline().decode("ascii", errors="replace"))
        if alanlar and alanlar[:2] == ["ACK", komut]:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="/dev/serial0")
    a = ap.parse_args()
    ser = serial.Serial(a.port, 115200, timeout=1)
    ser.reset_input_buffer()

    buyukluk, hatalar, ham = [], set(), 0
    bitis = time.monotonic() + 5
    while time.monotonic() < bitis:
        satir = ser.readline()
        ham += len(satir)
        alanlar = coz(satir.decode("ascii", errors="replace"))
        if alanlar and alanlar[0] == "IMU" and len(alanlar) == 8:
            buyukluk.append(math.dist(imu_coz(alanlar)[1], (0, 0, 0)))
        elif alanlar and alanlar[0] == "ERR":
            hatalar.add(",".join(alanlar))

    hz, ort = len(buyukluk) / 5, sum(buyukluk) / max(len(buyukluk), 1)
    ser.write(kodla("LED", 1))
    led = ack_bekle(ser, "LED")
    time.sleep(1)
    ser.write(kodla("LED", 0))
    ser.close()

    def yaz(iyi, metin, oneri):
        print(("[TAMAM] " if iyi else "[SORUN] ") + metin + ("" if iyi else f"\n        -> {oneri}"))

    yaz(ham > 0, f"ESP32'den veri geliyor ({ham} bayt)", "ESP32'nin gücü, ortak GND ve GPIO17 -> Pi pin 10 kablosu")
    yaz(45 <= hz <= 55, f"ölçüm hızı {hz:.1f} Hz (beklenen 50)", "sensör kabloları; kart yeniden başlatılmalı (RST)")
    yaz(0.9 <= ort <= 1.15, f"ortalama |a| = {ort:.2f} g (hareketsizken ~1)", "sensör uykuda ya da kablo temassız; RST'ye basın")
    yaz(not hatalar, f"ESP32 hata mesajı: {', '.join(hatalar) or 'yok'}", "ERR,I2C: SDA (GPIO8), SCL (GPIO9), 3V3, GND")
    yaz(led, "LED komutuna yanıt geldi (LED 1 s yanmış olmalı)", "Pi pin 8 -> GPIO18 kablosu")


if __name__ == "__main__":
    main()
