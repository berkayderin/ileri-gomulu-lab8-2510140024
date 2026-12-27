# İleri Gömülü Sistemler – Laboratuvar 8

**Öğrenci:** Berkay Derin – 2510140024  
**Ders:** İleri Gömülü Sistemler (Dr. Murat Sürücü)  
**Kartlar:** ESP32-S3-N16R8 (DevKitC-1 düzeni), Raspberry Pi 4 Model B, GY-521 sensör modülü  
**Araçlar:** Raspberry Pi OS Lite 64-bit (Debian 13 trixie), Python 3, scikit-learn, ONNX Runtime  

Lab 8'de elde tutulan breadboard üzerindeki MPU-6050'den etiketli hareket verisi toplanır, bu veriyle bir Random Forest modeli eğitilir, model ONNX'e dönüştürülür ve Raspberry Pi'de canlı veriye uygulanır.

| Görev | Dosya | Kayıt |
|---|---|---|
| 1. Veri toplama ve kayıt defteri | `lab8/topla.sh`, `lab8/veri_topla.py` | `lab8/veri/`, `lab8/veri/kayit_defteri.csv` |
| 2. Kayıt grafiği | `lab8/grafik.py` | `lab8/olcum/grafik.png` |
| 3. Eğitim, karışıklık matrisi, sınıf başına ölçütler | `lab8/egit.py` | `lab8/olcum/egitim.txt` |
| 4. En önemli 5 özellik | `lab8/egit.py` | `lab8/olcum/egitim.txt` |
| 5. ONNX doğrulaması ve canlı çıkarım | `lab8/egit.py`, `lab8/cikarim.py` | `lab8/olcum/egitim.txt`, `lab8/olcum/canli.txt` |

## Sonuçlar

Gerçek sensör kayıtları henüz alınmadı; alındığında bu bölüme eklenecek.

## Bağlantılar

Vize düzeneğiyle aynı. ESP32'de [vize firmware'i](https://github.com/berkayderin/vize-2510140024) değiştirilmeden çalışır. MPU-6050 (GY-521), direnç ve LED breadboard üzerindedir; ESP32 ve Raspberry Pi breadboard'un dışındadır.

![Lab 8 bağlantı çizimi](lab8/baglanti.png)

| ESP32-S3 | Nereye |
|---|---|
| GPIO17 (TX) | Pi pin 10 (RXD) |
| GPIO18 (RX) | Pi pin 8 (TXD) |
| GND | Pi pin 6 (GND) |
| GPIO4 | 330 Ω → LED → GND |
| 3V3 / GND | MPU-6050 VCC / GND |
| GPIO8 / GPIO9 | MPU-6050 SDA / SCL |

## Veri toplama planı

| Sınıf | Hareket |
|---|---|
| `durgun` | breadboard elde, hareketsiz |
| `yuruyus` | yerinde yürüyüş, el de sallanır |
| `sallama` | hızlıca sağa sola sallama (yaklaşık 10 cm) |
| `daire` | havada yaklaşık 20 cm çapında daire çizme |

- Kayıtlar 50 Hz ve 30 saniyedir. `topla.sh` her turda dört hareketten birer kayıt alır; böylece aynı sınıfın kayıtları art arda gelmez.
- MPU-6050 bütün kayıtlarda breadboard'da aynı yerdedir; breadboard aynı elle ve aynı yönde tutulur.
- `veri_topla.py` her kaydı denetler: eksik örnek, donmuş sensör, I²C hatası veya sınıfına uymayan hareket gücü varsa kayıt silinmez, defterde `hatali` olarak işaretlenir ve eğitimde kullanılmaz.
- Hareket gücü, 1 saniyelik pencerelerde ivmenin standart sapmasının ortancasıdır. Sınırlar: `durgun` en çok 0,06 g; `yuruyus` en az 0,10 g; `daire` en az 0,15 g; `sallama` en az 0,25 g. Bu denetim, 13 kayıtlık ilk denemede hareketler çok hafif olduğu ve model sınıfları ayıramadığı (test doğruluğu 0,25) için eklendi; o kayıtlar kullanılmadı.
- Defterdeki `kirpilma_yuzde`, ölçüm aralığının (±2 g, ±250 °/s) sınırına dayanan örneklerin yüzdesidir.
- Test ayrımı kayıt düzeyindedir: her sınıfın son geçerli kaydı yalnızca test için kullanılır.

## Çalıştırma

Raspberry Pi'de (`lab8/` klasöründe, sanal ortam açıkken):

```
python kontrol.py                    # bağlantı denetimi
./topla.sh kisi1                     # bir tur: 4 hareket x 30 s; en az 3 tur
```

Eğitim (bilgisayarda veya Pi'de):

```
pip install -r ../gereksinimler.txt
python grafik.py
python egit.py | tee olcum/egitim.txt
```

Canlı çıkarım (Pi'de):

```
python cikarim.py --model model/model.onnx --etiketler model/etiketler.json --tetik sallama --sure 60 | tee olcum/canli.txt
```

## Şablondan farklar

- `protokol.py`: Vize firmware'i ölçümleri ham değer yerine g ve °/s olarak gönderdiği için `imu_coz` ondalık sayı okur, birim çevirisi yapmaz.
- `sim_esp32.py`: aynı biçimde gönderir, okuyan yokken veri biriktirmez; `daire` hareketi eklendi. Yalnızca kod denemesi içindir, `veri/` altında benzetici verisi yoktur.
- `veri_topla.py`: kayıt ve hareket gücü denetimi, kayıt defteri. `egit.py`: defteri okur, en önemli özellikleri ve ONNX karşılaştırmasını yazar.
- `ozellik.py` ve `cikarim.py` değiştirilmedi.

---

Not: Kod yazarken yapay zekâdan yardım alınmıştır.
