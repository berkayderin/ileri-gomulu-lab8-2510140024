"""
Her sınıfın bir kaydından 5 saniyeyi yan yana çizer: üstte ax, ay, az; altta |a|.

Kullanım:  python grafik.py                        # her sınıfın ilk geçerli kaydı
           python grafik.py --sira 1               # ikinci kayıtlar
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RENK = {"ax": "#257de0", "ay": "#f47230", "az": "#00b894"}
YAZI, IKINCIL, IZGARA = "#191919", "#666666", "#e7e7e7"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--klasor", default="veri")
    ap.add_argument("--sira", type=int, default=0)
    ap.add_argument("--bas", type=float, default=10, help="çizimin başladığı saniye")
    ap.add_argument("--cikti", default="olcum/grafik.png")
    ap.add_argument("--siniflar", nargs="+", default=["durgun", "sallama", "yuruyus"])
    a = ap.parse_args()

    defter = pd.read_csv(os.path.join(a.klasor, "kayit_defteri.csv"))
    defter = defter[defter["durum"] == "tamam"].sort_values("dosya")
    siniflar = sorted(a.siniflar)
    plt.rcParams.update({"font.size": 9, "text.color": YAZI, "axes.labelcolor": IKINCIL,
                         "xtick.color": IKINCIL, "ytick.color": IKINCIL})
    sekil, eksen = plt.subplots(2, len(siniflar), figsize=(3 * len(siniflar), 5), sharex=True, sharey="row",
                                squeeze=False, layout="constrained")
    for j, sinif in enumerate(siniflar):
        dosya = defter.loc[defter["sinif"] == sinif, "dosya"].iloc[a.sira]
        v = pd.read_csv(os.path.join(a.klasor, dosya))
        t = (v["esp_zaman_ms"] - v["esp_zaman_ms"].iloc[0]) / 1000 - a.bas
        v, t = v[(t >= 0) & (t <= 5)], t[(t >= 0) & (t <= 5)]
        for ad, renk in RENK.items():
            eksen[0, j].plot(t, v[f"{ad}_g"], color=renk, lw=1.4, label=ad)
        eksen[1, j].plot(t, np.linalg.norm(v[["ax_g", "ay_g", "az_g"]], axis=1), color=YAZI, lw=1.4)
        eksen[0, j].set_title(sinif, fontsize=11)
        eksen[1, j].set_xlabel("zaman (s)")
        print(f"{sinif}: {dosya}")
    eksen[0, 0].set_ylabel("ivme (g)")
    eksen[1, 0].set_ylabel("|a| (g)")
    for e in eksen.flat:
        e.grid(color=IZGARA, lw=0.8)
        e.set_axisbelow(True)
        e.tick_params(length=0)
        for kenar in e.spines.values():
            kenar.set_visible(False)
    sekil.legend(*eksen[0, 0].get_legend_handles_labels(), loc="outside upper right", ncols=3, frameon=False)
    os.makedirs(os.path.dirname(a.cikti) or ".", exist_ok=True)
    sekil.savefig(a.cikti, dpi=150, facecolor="white")
    print("Kaydedildi:", a.cikti)


if __name__ == "__main__":
    main()
