# İleri Gömülü Sistemler – Laboratuvar 8

**Öğrenci:** Berkay Derin – 2510140024  
**Ders:** İleri Gömülü Sistemler (Dr. Murat Sürücü)  
**Kartlar:** ESP32-S3-N16R8 (DevKitC-1 düzeni), Raspberry Pi 4 Model B, GY-521 sensör modülü  
**Araçlar:** Raspberry Pi OS Lite 64-bit (Debian 13 trixie), Python 3, scikit-learn, ONNX Runtime  

Lab 8'de breadboard üzerindeki MPU-6050'den etiketli hareket verisi toplanır, bu veriyle bir Random Forest modeli eğitilir, model ONNX'e dönüştürülür ve Raspberry Pi'de canlı veriye uygulanır.

| Görev | Dosya | Kayıt |
|---|---|---|
| 1. Veri toplama ve kayıt defteri | `lab8/topla.sh`, `lab8/veri_topla.py` | `lab8/veri/`, `lab8/veri/kayit_defteri.csv` |
| 2. Kayıt grafiği | `lab8/grafik.py` | `lab8/olcum/grafik.png` |
| 3. Eğitim, karışıklık matrisi, sınıf başına ölçütler | `lab8/egit.py` | `lab8/olcum/egitim.txt` |
| 4. En önemli 5 özellik | `lab8/egit.py` | `lab8/olcum/egitim.txt` |
| 5. ONNX doğrulaması ve canlı çıkarım | `lab8/egit.py`, `lab8/cikarim.py` | `lab8/olcum/egitim.txt`, `lab8/olcum/canli.txt` |

## Sonuçlar

Üç sınıfın her birinden 30 saniyelik üç kayıt alındı (toplam 9 kayıt, 531 pencere). İlk iki kayıt eğitim, son kayıt test içindir.

| Sınıf | Kesinlik | Duyarlılık | F1 | Test penceresi |
|---|---|---|---|---|
| `durgun` | 1,00 | 0,97 | 0,98 | 59 |
| `sallama` | 0,98 | 1,00 | 0,99 | 59 |
| `yuruyus` | 0,97 | 0,98 | 0,97 | 59 |

Test doğruluğu 0,98 (177 pencereden 174'ü doğru). Karışıklık matrisi:

| Gerçek \ Tahmin | durgun | sallama | yuruyus |
|---|---|---|---|
| **durgun** | 57 | 0 | 2 |
| **sallama** | 0 | 59 | 0 |
| **yuruyus** | 0 | 1 | 58 |

Test turu değiştirildiğinde doğruluk 1. turda 0,87, 2. turda 1,00, 3. turda 0,98 oldu. 1. turdaki düşüşün nedeni `sallama` pencerelerinin yalnızca 0,61'inin tanınmasıdır. Kayıtlar tek kişiden ve aynı gün alındı; başka kişide sonuç daha düşük olabilir.

**En önemli 5 özellik:** `max_gz_dps` (0,106), `std_ax_g` (0,104), `std_gz_dps` (0,087), `min_gz_dps` (0,071), `max_ax_g` (0,065). Beşi de sağa sola sallamada büyüyen z ekseni dönüşü ve x ekseni ivmesiyle ilgilidir.

**ONNX doğrulaması:** scikit-learn ve ONNX modeli test pencerelerinin tamamında aynı etiketi verdi; en büyük olasılık farkı 2,0e-07.

### Kayıtların grafiği

![Üç sınıfın ivme grafikleri](lab8/olcum/grafik.png)

- `durgun`: üç eksen de düzdür, |a| yaklaşık 1,02 g'de sabittir.
- `sallama`: en büyük salınım ax eksenindedir (-0,94 ile 0,57 g arası), baskın frekans yaklaşık 4 Hz'dir.
- `yuruyus`: salınım az ve |a| üzerinde belirgindir, baskın frekans yaklaşık 1,4 Hz'dir; ax çok az değişir.

`sallama` ve `yuruyus` için |a| değişimi birbirine yakındır (standart sapma 0,13 ve 0,12 g). İki sınıfı ayıran, hareketin hangi eksende olduğudur.

### Canlı çıkarım

Model Raspberry Pi'de, benzetici kullanılmadan, MPU-6050'den gelen canlı veriyle 60 saniye çalıştırıldı (`lab8/olcum/canli.txt`). Yarım saniyede bir tahmin üretildi, toplam 118 çıkarım yapıldı. Tahminlerin sırası:

| Süre (s) | Tahmin | Ortalama olasılık |
|---|---|---|
| 1–18 | `durgun` | 0,96 |
| 18–25 | `yuruyus` | 0,92 |
| 25–32 | `sallama` | 0,98 |
| 32–38 | `durgun`, `yuruyus` ve `sallama` arasında değişti | 0,51–1,00 |
| 38–60 | `durgun` | 1,00 |

- `sallama` tahmin edildiğinde ESP32'deki LED yandı.
- Çıkarım süresi: medyan 0,23 ms, p95 0,39 ms. İlk çıkarım 6,88 ms sürdü.
- Hareket değişirken tahmin kısa süre kararsız kaldı. Olasılık eşiği ve çoğunluk oylaması Lab 9'da eklenecek.
- Hareketlerin gerçek başlama ve bitiş anları kaydedilmediği için bu denemeden doğruluk hesaplanmadı.

## Bağlantılar

Vize düzeneğiyle aynı. ESP32'de [vize firmware'i](https://github.com/berkayderin/vize-2510140024) değiştirilmeden çalışır. MPU-6050 (GY-521), direnç ve LED breadboard üzerindedir; ESP32 ve Raspberry Pi breadboard'un dışındadır. ESP32 elektriğini Raspberry Pi'nin USB girişinden alır; veri yine UART kablolarından geçer.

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
| `durgun` | breadboard masada, hareketsiz |
| `yuruyus` | yerinde yürüyüş, el de sallanır |
| `sallama` | hızlıca sağa sola sallama (yaklaşık 10 cm) |

- Kayıtlar 50 Hz ve 30 saniyedir. `topla.sh` her turda üç hareketten birer kayıt alır; böylece aynı sınıfın kayıtları art arda gelmez.
- MPU-6050 bütün kayıtlarda breadboard'da aynı yerdedir; hareketli kayıtlarda aynı elle ve aynı yönde tutulur.
- `veri_topla.py` her kaydı denetler: eksik örnek, donmuş sensör, I²C hatası veya sınıfına uymayan hareket gücü varsa kayıt silinmez, defterde `hatali` olarak işaretlenir ve eğitimde kullanılmaz.
- Hareket gücü, 1 saniyelik pencerelerde ivmenin standart sapmasının ortancasıdır. Sınırlar: `durgun` en çok 0,06 g; `yuruyus` en az 0,10 g; `sallama` en az 0,25 g. Bu denetim, 13 kayıtlık ilk denemede hareketler çok hafif olduğu ve model sınıfları ayıramadığı (test doğruluğu 0,25) için eklendi; o kayıtlar kullanılmadı.
- Başta dördüncü sınıf olarak `daire` de denendi. Yalnızca bir geçerli kaydı alındığı için eğitime katılmadı; kayıtları `veri/daire/` altında durur.
- Defterdeki `kirpilma_yuzde`, ölçüm aralığının (±2 g, ±250 °/s) sınırına dayanan örneklerin yüzdesidir.
- Test ayrımı kayıt düzeyindedir: her sınıfın son geçerli kaydı yalnızca test için kullanılır.

## Çalıştırma

Raspberry Pi'de (`lab8/` klasöründe, sanal ortam açıkken):

```
python kontrol.py                    # bağlantı denetimi
./topla.sh kisi1                     # bir tur: 3 hareket x 30 s; en az 3 tur
```

Eğitim (bilgisayarda veya Pi'de):

```
pip install -r ../gereksinimler.txt
python grafik.py
python egit.py | tee olcum/egitim.txt
```

Canlı çıkarım (Pi'de):

```
python -u cikarim.py --model model/model.onnx --etiketler model/etiketler.json --tetik sallama --sure 60 | tee olcum/canli.txt
```

## Şablondan farklar

- `protokol.py`: Vize firmware'i ölçümleri ham değer yerine g ve °/s olarak gönderdiği için `imu_coz` ondalık sayı okur, birim çevirisi yapmaz.
- `sim_esp32.py`: aynı biçimde gönderir, okuyan yokken veri biriktirmez; `daire` hareketi eklendi. Yalnızca kod denemesi içindir, `veri/` altında benzetici verisi yoktur.
- `veri_topla.py`: kayıt ve hareket gücü denetimi, kayıt defteri. `egit.py`: defteri okur, en önemli özellikleri ve ONNX karşılaştırmasını yazar.
- `ozellik.py` ve `cikarim.py` değiştirilmedi.

---

Not: Kod yazarken yapay zekâdan yardım alınmıştır.
