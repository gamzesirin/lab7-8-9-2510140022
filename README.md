# İleri Gömülü Sistemler: Laboratuvar 7, 8, 9 ve final proje önerisi

Gamze Şirin, 2510140022, Yazılım Mühendisliği, Mehmet Akif Ersoy Üniversitesi
Öğretim üyesi: Doktor Öğretim Üyesi Murat Sürücü

Rapor: `laboratuvar_raporu.pdf`. Raporda final proje önerisi (bir paragraf ve blok şema) ile üç laboratuvarın sonuçları ve yorumları var.

Final projesi ayrı bir depoda: github.com/gamzesirin/final-2510140022

## Donanım

ESP32-S3 ve MPU-6050 (vize sistemi, ESP32 yazılımı değiştirilmedi). ESP32, UART ile Raspberry Pi 4'e bağlı (GPIO17 TX → Pi GPIO15, GPIO18 RX → Pi GPIO14, Pi'de `/dev/serial0`, 115200 baud). ESP32 50 Hz'de `$IMU,ms,ax,ay,az,gx,gy,gz*CS` satırı gönderir. Pi'den gelen `$LED,0|1` komutuyla GPIO4'teki LED'i yakar.

## Klasörler

| Klasör | Laboratuvar | Teslim istenen | Dosyalar |
| --- | --- | --- | --- |
| `lab7/` | 7: Pi'de görüntü sınıflandırma | süre tablosu, sıcaklık değeri, ön işleme deneyinin çıktısı | `goruntu_siniflandir.py`, `sonuclar/` |
| `lab8/` | 8: veri toplama ve model eğitimi | veri klasörü, kayıt defteri, eğitim çıktısı, model.onnx | `veri/`, `veri/kayit_defteri.csv`, `deney/`, `model/`, `pi/` |
| `lab9/` | 9: uçtan uca sistem | güncellenmiş cikarim.py, yz.service, yz.log'dan bir bölüm, ölçüm tablosu | `pi/cikarim.py`, `pi/yz.service`, `deney/yz_ornek.txt`, `deney/` |

Her klasörde kendi `BENIOKU.md` dosyası ve çalıştırma komutları var.

## Kurulum (Pi'de)

```
python3 -m venv ~/yz && source ~/yz/bin/activate
pip install -r lab8/pi/gereksinimler.txt
```
