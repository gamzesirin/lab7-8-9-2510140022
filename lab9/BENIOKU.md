# Laboratuvar 9: uçtan uca sistem

`pi/cikarim.py` her 0,5 saniyede ESP32'den gelen son 1 saniyelik veriden tahmin yapar ve kararı ESP32'deki LED'e gönderir. Bu laboratuvarda eklenenler:

- **Olasılık eşiği ve çoğunluk oylaması** (`KararliKarar`, satır 60–75): olasılığı 0,6'nın altındaki tahmin oy vermez. Son 3 tahminden en az 2'si aynıysa karar değişir. LED komutu yalnızca LED durumu değişince gönderilir.
- **Yeniden bağlanma ve logging**: seri port hatasında 2 s sonra yeniden bağlanır. 5 s boyunca geçerli veri gelmezse LED'i söndürür (güvenli durum). Günlük `yz.log` dosyasına ve systemd günlüğüne yazılır.
- **systemd servisi** (`pi/yz.service`): Pi açılınca kendiliğinden başlar. Çökerse `Restart=on-failure` ile yeniden başlar.
- **Süre ölçümü**: `--sure-kaydi` ile her çıkarımın Pi içi süresi CSV'ye yazılır.

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `pi/cikarim.py`, `pi/yz.service` | güncellenmiş çıkarım programı ve servis dosyası |
| `pi/sim_esp32.py` | geliştirme için ESP32 benzeticisi (sanal port) |
| `deney/yz_ornek.txt` | `yz.log`'dan bir bölüm (USB çıkar-tak denemesi dahil) |
| `deney/yz_gunluk_tam.txt` | günlüğün tamamı |
| `deney/pi_ici_sure.csv` | her çıkarımın Pi içi işleme ve model süresi (ms) |
| `deney/tepki_suresi.csv`, `deney/tepki_analiz.py` | 120 kare/s videodan ölçülen uçtan uca tepki süresi |
| `deney/sistem_bilgisi.txt` | kart, sürümler, sıcaklık, `throttled` |
| `titreme_analizi.py`, `titreme_sonucu.txt` | kararlılık bloğu öncesi ve sonrası LED davranışı |
| `model/` | çıkarımda kullanılan model (Laboratuvar 8'deki modelin aynısı) |

## Ölçüm tablosu

| Ölçüm | N | Medyan | p95 / aralık |
| --- | --- | --- | --- |
| Pi içi işleme (satır okundu → LED komutu) | 7598 | 1,317 ms | p95 1,464 ms |
| Uçtan uca tepki, 1 s pencere | 14 | 1758 ms | 1200–2358 ms |
| Uçtan uca tepki, 0,5 s pencere | 11 | 1217 ms | 800–1433 ms |

`pi_ici_sure.csv` servis çalıştıkça büyür. Tablodaki N, rapor için ölçüm alındığı andaki değerdir.

## Komutlar

```
# servis kurulumu (Pi'de, pi/ klasöründe)
sudo cp yz.service /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now yz
systemctl status yz
journalctl -u yz -f -o cat

# tepki süresi özeti
python deney/tepki_analiz.py

# titreme analizi (lab9 klasöründe; veriyi ../lab8/veri'den okur)
python titreme_analizi.py
```

`yz.service` içindeki `WorkingDirectory` final deposundaki yolu (`/home/pi/final/pi`) gösterir, çünkü Pi'de çalışan sistem o klasörde. Bu depodan kurulacaksa yol, klasörün Pi'deki yerine göre değiştirilmelidir.
