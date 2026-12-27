# Laboratuvar 8: sensör verisi toplama ve model eğitimi

Dört sınıf: durgun, sallama, daire, yukarı-aşağı. Her sınıftan 5 kayıt, her biri 30 saniye (50 Hz, yaklaşık 1500 örnek). 16 Aralık'ta sınıf başına 4 kayıt eğitim için, 18 Aralık'ta sınıf başına 1 kayıt test için alındı.

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `veri/<sınıf>/*.csv` | 20 kayıt: `t_ms, ax, ay, az, gx, gy, gz` (g ve °/s) |
| `veri/kayit_defteri.csv` | her kaydın dosyası, sınıfı, kişisi, tarihi, süresi, örnek sayısı ve notu |
| `deney/siniflar.png` | her sınıfın ilk kaydının ax, ay, az ve \|a\| grafiği |
| `deney/egitim_sonucu.txt` | kayıt listesi, sınıf başına ölçütler, karışıklık matrisi, en önemli 5 özellik, ONNX doğrulaması |
| `deney/karisiklik_matrisi.png` | karışıklık matrisi |
| `deney/ozellik_onemi.csv` | 28 özelliğin `feature_importances_` değerleri |
| `model/model.onnx`, `model/etiketler.json` | eğitilmiş model ve sınıf adları |
| `pi/` | `veri_topla.py`, `egit.py`, `ozellik.py`, `protokol.py`, `grafik_ciz.py` |

## Komutlar (`pi/` klasöründe)

```
python veri_topla.py --etiket sallama --sure 30 --kisi gamze --not "bilek hizli saga sola"
python grafik_ciz.py --her-siniftan-bir --cikti ../deney/siniflar.png
python egit.py
```

`egit.py` her sınıfın tarihe göre son kaydını test kümesine ayırır (`egit.py`, satır 41). `random_state=0` olduğu için yeniden çalıştırıldığında aynı sonucu verir: doğruluk 0,983, makro F1 0,983.
