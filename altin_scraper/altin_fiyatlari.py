#!/usr/bin/env python3
"""BigPara sitesinden güncel altın fiyatlarını çeken basit web scraping programı."""

import argparse
import csv
import sys
from datetime import datetime

import requests
from bs4 import BeautifulSoup

URL = "https://bigpara.hurriyet.com.tr/altin/"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
}

# Sayfadaki tabloda görülebilecek altın ürünü isimleri. Satır başlığı bu
# isimlerden birini içeriyorsa o satır bir altın fiyatı satırı sayılır.
ALTIN_ANAHTAR_KELIMELERI = [
    "gram altın",
    "çeyrek altın",
    "yarım altın",
    "tam altın",
    "cumhuriyet altını",
    "ata altın",
    "reşat altın",
    "ons altın",
    "gremese altın",
    "22 ayar",
    "14 ayar",
]


def sayfayi_getir(url: str = URL, timeout: int = 15) -> str:
    """Verilen URL'den HTML içeriğini indirir."""
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    response.encoding = response.apparent_encoding
    return response.text


def satir_altin_mi(baslik: str) -> bool:
    baslik_kucuk = baslik.strip().lower()
    return any(anahtar in baslik_kucuk for anahtar in ALTIN_ANAHTAR_KELIMELERI)


def fiyatlari_ayikla(html: str) -> list[dict]:
    """HTML içindeki tüm tablolarda gezip altın fiyatı satırlarını çıkarır."""
    soup = BeautifulSoup(html, "html.parser")
    sonuclar = []

    for tablo in soup.find_all("table"):
        satirlar = tablo.find_all("tr")
        for satir in satirlar:
            hucreler = satir.find_all(["td", "th"])
            if len(hucreler) < 2:
                continue

            metinler = [h.get_text(strip=True) for h in hucreler]
            ad = metinler[0]
            if not ad or not satir_altin_mi(ad):
                continue

            kayit = {"Ürün": ad}
            diger_sutunlar = [m for m in metinler[1:] if m]
            if len(diger_sutunlar) >= 1:
                kayit["Alış"] = diger_sutunlar[0]
            if len(diger_sutunlar) >= 2:
                kayit["Satış"] = diger_sutunlar[1]
            if len(diger_sutunlar) >= 3:
                kayit["Değişim"] = diger_sutunlar[2]

            sonuclar.append(kayit)

    return sonuclar


def sonuclari_yazdir(sonuclar: list[dict]) -> None:
    if not sonuclar:
        print("Altın fiyatı bulunamadı. Site yapısı değişmiş olabilir.")
        return

    baslik = f"{'Ürün':<20}{'Alış':<15}{'Satış':<15}{'Değişim':<10}"
    print(baslik)
    print("-" * len(baslik))
    for kayit in sonuclar:
        print(
            f"{kayit.get('Ürün', ''):<20}"
            f"{kayit.get('Alış', ''):<15}"
            f"{kayit.get('Satış', ''):<15}"
            f"{kayit.get('Değişim', ''):<10}"
        )


def csv_kaydet(sonuclar: list[dict], dosya_adi: str) -> None:
    alanlar = ["Ürün", "Alış", "Satış", "Değişim"]
    with open(dosya_adi, "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.DictWriter(f, fieldnames=alanlar)
        yazici.writeheader()
        for kayit in sonuclar:
            yazici.writerow({alan: kayit.get(alan, "") for alan in alanlar})
    print(f"\nSonuçlar '{dosya_adi}' dosyasına kaydedildi.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="BigPara sitesinden güncel altın fiyatlarını çeker."
    )
    parser.add_argument("--url", default=URL, help="Kazınacak sayfa adresi")
    parser.add_argument(
        "--csv",
        metavar="DOSYA",
        help="Sonuçları belirtilen CSV dosyasına kaydeder",
    )
    args = parser.parse_args()

    print(f"BigPara altın fiyatları çekiliyor... ({datetime.now():%Y-%m-%d %H:%M:%S})")
    try:
        html = sayfayi_getir(args.url)
    except requests.RequestException as exc:
        print(f"Sayfa alınamadı: {exc}", file=sys.stderr)
        return 1

    sonuclar = fiyatlari_ayikla(html)
    sonuclari_yazdir(sonuclar)

    if args.csv and sonuclar:
        csv_kaydet(sonuclar, args.csv)

    return 0 if sonuclar else 2


if __name__ == "__main__":
    raise SystemExit(main())
