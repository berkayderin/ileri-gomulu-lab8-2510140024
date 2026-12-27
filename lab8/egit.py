"""
Model eğitimi, değerlendirme ve ONNX doğrulaması. Final şablonundaki egit.py temel alındı.

Test ayrımı kayıt düzeyindedir: her sınıfın son geçerli kaydı yalnızca test içindir,
eğitimde hiç kullanılmaz. Defterde "hatali" yazan kayıtlar atlanır.

Kullanım:  python egit.py                  # veri/ -> model/model.onnx, model/etiketler.json
"""
import argparse
import json
import os

import numpy as np
import onnxruntime as ort
import pandas as pd
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

from ozellik import OZELLIK_ADLARI, SUTUNLAR, ozellik_cikar, pencerele

EN_AZ_KAYIT = 3
SINIFLAR = ["durgun", "sallama", "yuruyus"]


def veri_yukle(klasor, siniflar):
    defter = pd.read_csv(os.path.join(klasor, "kayit_defteri.csv"))
    defter = defter[defter["durum"] == "tamam"].sort_values("dosya")
    etiketler = sorted(siniflar)
    X, y, test_mi = [], [], []
    for k, etiket in enumerate(etiketler):
        dosyalar = list(defter.loc[defter["sinif"] == etiket, "dosya"])
        if len(dosyalar) < EN_AZ_KAYIT:
            raise SystemExit(f"'{etiket}' için en az {EN_AZ_KAYIT} geçerli kayıt gerekli (bulunan: {len(dosyalar)})")
        print(f"{etiket:<9} eğitim: {len(dosyalar) - 1} kayıt, test: {dosyalar[-1]}")
        for dosya in dosyalar:
            veri = pd.read_csv(os.path.join(klasor, dosya))[SUTUNLAR].to_numpy(np.float32)
            for p in pencerele(veri):
                X.append(ozellik_cikar(p))
                y.append(k)
                test_mi.append(dosya == dosyalar[-1])
    return np.array(X), np.array(y), np.array(test_mi), etiketler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--klasor", default="veri")
    ap.add_argument("--cikti", default="model")
    ap.add_argument("--siniflar", nargs="+", default=SINIFLAR)
    a = ap.parse_args()

    X, y, test_mi, etiketler = veri_yukle(a.klasor, a.siniflar)
    X_egitim, y_egitim, X_test, y_test = X[~test_mi], y[~test_mi], X[test_mi], y[test_mi]
    print(f"\n{len(X)} pencere, {X.shape[1]} özellik | eğitim: {len(X_egitim)}, test: {len(X_test)}\n")

    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=0)
    model.fit(X_egitim, y_egitim)
    tahmin = model.predict(X_test)
    print(classification_report(y_test, tahmin, labels=range(len(etiketler)),
                                target_names=etiketler, zero_division=0))
    print("Karışıklık matrisi (satır: gerçek, sütun: tahmin):")
    print(pd.DataFrame(confusion_matrix(y_test, tahmin, labels=range(len(etiketler))), etiketler, etiketler))

    print("\nEn önemli 5 özellik:")
    for i in model.feature_importances_.argsort()[::-1][:5]:
        print(f"  {OZELLIK_ADLARI[i]:<16} {model.feature_importances_[i]:.3f}")

    os.makedirs(a.cikti, exist_ok=True)
    yol = os.path.join(a.cikti, "model.onnx")
    onnx_model = convert_sklearn(model, initial_types=[("ozellik", FloatTensorType([None, X.shape[1]]))],
                                 options={id(model): {"zipmap": False}})
    with open(yol, "wb") as f:
        f.write(onnx_model.SerializeToString())
    with open(os.path.join(a.cikti, "etiketler.json"), "w", encoding="utf-8") as f:
        json.dump(etiketler, f, ensure_ascii=False)

    # Aynı test verisi iki modele de verilir; sonuçlar aynı olmalı
    oturum = ort.InferenceSession(yol, providers=["CPUExecutionProvider"])
    etiket, olasilik = oturum.run(None, {"ozellik": X_test})
    print(f"\nONNX doğrulama: aynı etiket oranı {(etiket == tahmin).mean():.4f}, "
          f"en büyük olasılık farkı {np.abs(olasilik - model.predict_proba(X_test)).max():.1e}")
    print(f"Kaydedildi: {yol} ({os.path.getsize(yol) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
