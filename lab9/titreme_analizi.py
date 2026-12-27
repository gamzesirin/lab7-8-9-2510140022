"""Laboratuvar 9, adim 1: kararlilik blogu oncesi ve sonrasi LED davranisi.

Test kayitlarini (her sinifin son kaydi) pencere pencere modele verir ve LED'in
  - ham tahminle (esik ve oylama yok)
  - kararlilik bloguyla (esik 0,6, son 3 tahminden 2'si)
kac kez degistigini ve kac pencerede yanlis karar verildigini sayar.

Kullanim (lab9 klasorunde):
  python titreme_analizi.py
Veri ../lab8/veri klasorunden, model lab9/model klasorunden okunur.
"""
import glob
import json
import os
import sys

import numpy as np
import onnxruntime as ort

BURADA = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(BURADA, "..", "lab8", "veri")
sys.path.insert(0, os.path.join(BURADA, "..", "lab8", "pi"))  # egit.py (kayit_oku)
sys.path.insert(0, os.path.join(BURADA, "pi"))  # cikarim.py, ozellik.py
from cikarim import KararliKarar  # noqa: E402
from egit import kayit_oku  # noqa: E402
from ozellik import ozellik_cikar, pencerele  # noqa: E402

TETIK = "sallama"

meta = json.load(open(os.path.join(BURADA, "model", "etiketler.json"), encoding="utf-8"))
etiketler = meta["etiketler"]
oturum = ort.InferenceSession(os.path.join(BURADA, "model", "model.onnx"), providers=["CPUExecutionProvider"])
giris = oturum.get_inputs()[0].name

print(f"{'kayit':<14}{'pencere':>8}{'ham yanlis':>12}{'ham LED degisimi':>18}"
      f"{'kararli yanlis':>16}{'kararli LED degisimi':>22}")
toplam = np.zeros(5, int)
for sinif in etiketler:
    dosya = sorted(glob.glob(os.path.join(VERI, sinif, "*.csv")))[-1]
    X = np.array([ozellik_cikar(p) for p in pencerele(kayit_oku(dosya))])
    tahmin, olasilik = oturum.run(None, {giris: X})
    blok = KararliKarar(0.6, 3, 2)
    ham_led, kararli_led, kararlar = [], [], []
    for k, p in zip(tahmin, olasilik):
        k = int(k)
        ham_led.append(int(etiketler[k] == TETIK))
        karar = blok.guncelle(k, float(p[k]))
        kararlar.append(karar)
        kararli_led.append(int(karar is not None and etiketler[karar] == TETIK))
    satir = np.array([
        len(tahmin),
        sum(etiketler[int(k)] != sinif for k in tahmin),
        int(np.sum(np.diff(ham_led) != 0)),
        sum(c is not None and etiketler[c] != sinif for c in kararlar),
        int(np.sum(np.diff(kararli_led) != 0)),
    ])
    toplam += satir
    print(f"{sinif:<14}{satir[0]:>8}{satir[1]:>12}{satir[2]:>18}{satir[3]:>16}{satir[4]:>22}")
print(f"{'toplam':<14}{toplam[0]:>8}{toplam[1]:>12}{toplam[2]:>18}{toplam[3]:>16}{toplam[4]:>22}")
