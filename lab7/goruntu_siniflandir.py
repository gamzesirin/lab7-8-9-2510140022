"""Laboratuvar 7: MobileNetV2 (ONNX) ile goruntu siniflandirma ve sure olcumu.

Kullanim (Pi'de, ~/lab7 klasorunde, sanal ortam acikken):
  python goruntu_siniflandir.py resimler/*.jpg                    # 1) siniflandirma, ilk 3 sinif
  python goruntu_siniflandir.py resimler/*.jpg --onisleme normsuz # 3) normalizasyon yok
  python goruntu_siniflandir.py resimler/*.jpg --onisleme bgr     # 3) kanal sirasi ters
  python goruntu_siniflandir.py resimler/kopek.jpg --olc          # 2) 1, 2, 4 thread ile 100 tekrar

Tum ciktilar ekrana yazilir ve sonuclar/ klasorune kaydedilir.
"""
import argparse
import os
import platform
import subprocess
import time

import numpy as np
import onnxruntime as ort
from PIL import Image

ORT = np.array([0.485, 0.456, 0.406], dtype=np.float32)  # ImageNet ortalamasi (R, G, B)
SS = np.array([0.229, 0.224, 0.225], dtype=np.float32)   # ImageNet standart sapmasi


def on_isle(resim, kip="normal"):
    """Resmi modelin bekledigi (1, 3, 224, 224) float32 tensore cevirir."""
    x = np.asarray(resim.convert("RGB").resize((224, 224)), dtype=np.float32) / 255.0  # (224,224,3), 0..1
    if kip == "bgr":
        x = x[:, :, ::-1]            # kanal sirasi ters: RGB -> BGR (deney)
    if kip != "normsuz":
        x = (x - ORT) / SS           # egitimdeki normalizasyonun aynisi
    return np.ascontiguousarray(x.transpose(2, 0, 1)[None, :])  # HWC -> CHW, basa toplu boyutu


def oturum_ac(model, thread=None):
    secenek = ort.SessionOptions()
    if thread:
        secenek.intra_op_num_threads = thread
    return ort.InferenceSession(model, secenek, providers=["CPUExecutionProvider"])


def softmax(z):
    p = np.exp(z - z.max())  # max cikarilir: tasmayi onler
    return p / p.sum()


def komut(k):
    try:
        return subprocess.run(k, shell=True, capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return "?"


def siniflandir(a, yaz):
    with open(a.etiketler, encoding="utf-8") as f:
        etiketler = [s.strip() for s in f]
    oturum = oturum_ac(a.model)
    giris = oturum.get_inputs()[0]
    yaz(f"model: {a.model} | giris: {giris.name} {giris.shape} | on isleme: {a.onisleme}")
    for yol in a.resimler:
        x = on_isle(Image.open(yol), a.onisleme)
        t0 = time.perf_counter()
        cikti = oturum.run(None, {giris.name: x})[0][0]  # (1000,) ham skor
        ms = (time.perf_counter() - t0) * 1000
        p = softmax(cikti)
        yaz(f"\n{os.path.basename(yol)}  ({ms:.1f} ms)")
        for k in p.argsort()[::-1][:3]:
            yaz(f"  {p[k]:.3f}  {etiketler[k]}")


def olc(a, yaz):
    x = on_isle(Image.open(a.resimler[0]))
    t0 = time.perf_counter()
    on_isle(Image.open(a.resimler[0]))
    onisleme_ms = (time.perf_counter() - t0) * 1000

    yaz(f"kart: {komut('cat /proc/device-tree/model').rstrip(chr(0))}")
    yaz(f"isletim sistemi: {komut('. /etc/os-release && echo $PRETTY_NAME')}")
    yaz(f"python: {platform.python_version()} | onnxruntime: {ort.__version__}")
    yaz(f"sicaklik (baslangic): {komut('vcgencmd measure_temp')} | {komut('vcgencmd get_throttled')}")
    yaz(f"resim: {os.path.basename(a.resimler[0])} | on isleme suresi: {onisleme_ms:.1f} ms\n")
    yaz(f"{'thread':>6}{'ortalama':>10}{'medyan':>9}{'p95':>9}{'en buyuk':>10}   (ms, N={a.tekrar})")
    for thread in (1, 2, 4):
        oturum = oturum_ac(a.model, thread)
        giris = oturum.get_inputs()[0].name
        oturum.run(None, {giris: x})  # isinma: olcume katilmaz
        sureler = []
        for _ in range(a.tekrar):
            t0 = time.perf_counter()
            oturum.run(None, {giris: x})
            sureler.append((time.perf_counter() - t0) * 1000)
        s = np.array(sureler)
        yaz(f"{thread:>6}{s.mean():>10.1f}{np.median(s):>9.1f}{np.percentile(s, 95):>9.1f}{s.max():>10.1f}")
    yaz(f"\nsicaklik (bitis): {komut('vcgencmd measure_temp')} | {komut('vcgencmd get_throttled')}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("resimler", nargs="+")
    p.add_argument("--model", default="mobilenetv2-12.onnx")
    p.add_argument("--etiketler", default="synset.txt")
    p.add_argument("--onisleme", choices=["normal", "normsuz", "bgr"], default="normal")
    p.add_argument("--olc", action="store_true", help="1, 2, 4 thread ile sure olc")
    p.add_argument("--tekrar", type=int, default=100)
    a = p.parse_args()

    os.makedirs("sonuclar", exist_ok=True)
    ad = "sure_tablosu.txt" if a.olc else f"siniflandirma_{a.onisleme}.txt"
    with open(os.path.join("sonuclar", ad), "w", encoding="utf-8") as f:
        def yaz(s):
            print(s)
            f.write(s + "\n")
        (olc if a.olc else siniflandir)(a, yaz)
    print(f"\nkaydedildi: sonuclar/{ad}")


if __name__ == "__main__":
    main()
