"""
ESP32 benzetici: donanım olmadan alici.py ve final betiklerini denemek için.

Sanal bir seri port (pty) açar, adını yazar ve ESP32 şablonuyla aynı
protokolle IMU satırları gönderir; LED ve HIZ komutlarını yanıtlar.
Yalnızca Linux / macOS / Raspberry Pi OS'ta çalışır.

Kullanım:
    python3 sim_esp32.py --hareket yuruyus
    (başka terminalde)  python3 alici.py --port /dev/pts/N
"""
import argparse
import math
import os
import random
import select
import time
import tty

from protokol import coz, kodla

HAREKETLER = ("durgun", "yuruyus", "sallama", "daire")


def ornek(hareket, t):
    """Basit sentetik hareket modeli; vize firmware'i gibi g ve °/s döndürür."""
    if hareket == "durgun":
        a = [0.0, 0.0, 1.0]
        w = [0.0, 0.0, 0.0]
    elif hareket == "yuruyus":
        a = [0.15 * math.sin(2 * math.pi * 2 * t), 0.05, 1.0 + 0.25 * math.sin(2 * math.pi * 2 * t)]
        w = [20 * math.sin(2 * math.pi * 1 * t), 5.0, 10 * math.cos(2 * math.pi * 1 * t)]
    elif hareket == "daire":
        a = [0.4 * math.cos(2 * math.pi * t), 0.4 * math.sin(2 * math.pi * t), 1.0]
        w = [40 * math.sin(2 * math.pi * t), 40 * math.cos(2 * math.pi * t), 10.0]
    else:  # sallama
        a = [1.2 * math.sin(2 * math.pi * 5 * t), 0.3 * math.cos(2 * math.pi * 5 * t), 1.0]
        w = [5.0, 150 * math.sin(2 * math.pi * 5 * t), 20.0]
    a = [f"{v + random.gauss(0, 0.02):.3f}" for v in a]
    w = [f"{v + random.gauss(0, 1.0):.2f}" for v in w]
    return a + w


def gonder(ana, *alanlar):
    """Okuyan yoksa ve tampon doluysa satır atılır; gerçek UART'ta da veri kaybolur."""
    try:
        os.write(ana, kodla(*alanlar))
    except BlockingIOError:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hareket", choices=HAREKETLER, default="durgun")
    ap.add_argument("--hz", type=int, default=50)
    a = ap.parse_args()

    ana, ikincil = os.openpty()
    tty.setraw(ikincil)               # yankı ve satır işleme kapalı
    os.set_blocking(ana, False)       # okuyan yoksa bekleme
    print("Sanal port:", os.ttyname(ikincil), flush=True)
    hz, led, t0, tampon = a.hz, 0, time.monotonic(), b""
    sonraki = t0
    while True:
        bekle = max(0.0, sonraki - time.monotonic())
        hazir, _, _ = select.select([ana], [], [], bekle)
        if hazir:
            tampon += os.read(ana, 256)
            while b"\n" in tampon:
                satir, tampon = tampon.split(b"\n", 1)
                alanlar = coz(satir.decode("ascii", errors="replace"))
                if alanlar is None:
                    gonder(ana, "ERR", "CHECKSUM")
                elif alanlar[0] == "LED" and alanlar[1] in ("0", "1"):
                    led = int(alanlar[1])
                    gonder(ana, "ACK", "LED", led)
                elif alanlar[0] == "HIZ" and alanlar[1].isdigit() and 1 <= int(alanlar[1]) <= 100:
                    hz = int(alanlar[1])
                    gonder(ana, "ACK", "HIZ", hz)
                else:
                    gonder(ana, "ERR", "KOMUT")
        if time.monotonic() >= sonraki:
            t = time.monotonic() - t0
            gonder(ana, "IMU", int(t * 1000), *ornek(a.hareket, t))
            sonraki += 1.0 / hz


if __name__ == "__main__":
    main()
