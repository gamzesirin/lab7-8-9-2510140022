# Laboratuvar 7: Pi'de görüntü sınıflandırma

Raspberry Pi 4 üzerinde ImageNet ile eğitilmiş MobileNetV2 (ONNX) modeliyle 5 görüntü sınıflandırıldı. Aynı modelde çıkarım süresi 1, 2 ve 4 iş parçacığıyla ölçüldü. Ön işleme deneyi iki şekilde yapıldı: normalizasyon kaldırılarak ve kanal sırası BGR yapılarak.

## Kurulum (Pi'de, bir kez)

```
mkdir -p ~/lab7/resimler && cd ~/lab7
source ~/yz/bin/activate
pip install onnxruntime numpy pillow
wget -O mobilenetv2-12.onnx https://github.com/onnx/models/raw/main/validated/vision/classification/mobilenet/model/mobilenetv2-12.onnx
wget -O synset.txt https://raw.githubusercontent.com/onnx/models/main/validated/vision/classification/synset.txt
```

Görüntüler `~/lab7/resimler/` klasörüne konur. Model (14 MB) ve fotoğraflar depoda yok.

## Çalıştırma

```
python goruntu_siniflandir.py resimler/*.jpeg                      # sınıflandırma, ilk 3 sınıf
python goruntu_siniflandir.py resimler/*.jpeg --onisleme normsuz   # normalizasyon yok
python goruntu_siniflandir.py resimler/*.jpeg --onisleme bgr       # kanal sırası ters
python goruntu_siniflandir.py resimler/kitap.jpeg --olc            # 1, 2, 4 thread, 100 tekrar
```

Süre ölçümünden önce `sudo systemctl stop yz` ile final servisi durduruldu, ölçüm bitince `sudo systemctl start yz` ile yeniden açıldı.

## Sonuçlar (27 Aralık 2026)

`sonuclar/` klasöründe:

- `siniflandirma_normal.txt`, `siniflandirma_normsuz.txt`, `siniflandirma_bgr.txt`: her görüntü için ilk 3 sınıf ve olasılıkları
- `sure_tablosu.txt`: kart, işletim sistemi, sürümler, ön işleme süresi, süre tablosu, başlangıç ve bitiş sıcaklığı

| İş parçacığı | Ortalama (ms) | Medyan (ms) | p95 (ms) | En büyük (ms) |
| --- | --- | --- | --- | --- |
| 1 | 119,1 | 119,2 | 119,6 | 120,5 |
| 2 | 69,5 | 69,5 | 69,7 | 70,6 |
| 4 | 50,7 | 50,6 | 50,9 | 52,9 |

Sıcaklık 51,1 °C'den 58,9 °C'ye çıktı. `throttled=0x0`. Ön işleme süresi 499,7 ms.
