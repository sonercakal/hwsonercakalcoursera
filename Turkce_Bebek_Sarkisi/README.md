# Minik Ellerim — Türkçe Bebek/Çocuk Şarkısı Videosu

1–4 yaş arası bebek ve küçük çocuklar için hazırlanmış, tamamen özgün, tekrarlayan
yapılı bir Türkçe şarkı videosu. Söz, beste, karakter tasarımı ve animasyon bu proje
için sıfırdan üretilmiştir; hiçbir mevcut ticari şarkı/karakter/görsel kopyalanmamıştır.

Süreç tamamen **ücretsiz ve yerel (offline) araçlarla**, uçtan uca **otomatik** olarak
üretilmiştir — ücretli API, ücretli AI video servisi veya ücretli stok içerik kullanılmamıştır.

## Sonuç dosyası

```
output/minik_ellerim.mp4
```

| Özellik            | Değer |
|--------------------|-------|
| Süre               | 72.5 saniye (60–90 sn hedefinde, 2 dk sınırının altında) |
| Çözünürlük         | 1080 x 1920 (dikey 9:16 — YouTube Shorts) |
| FPS                | 30 |
| Video codec        | H.264 (yuv420p, High profile) |
| Ses codec          | AAC, 44.1 kHz, stereo, 160 kbps |
| Dosya boyutu       | ~18.1 MB |
| Konteyner          | MP4 (faststart) |

Kalite kontrolü `ffprobe`/`ffmpeg volumedetect` ile doğrulanmıştır: süre, çözünürlük,
FPS, video/ses codec'leri ve ses seviyesi (clipping yok, mean ≈ -18.1 dB, max ≈ -0.8 dB)
hedeflerle uyumludur.

## Kullanılan araçlar (hepsi ücretsiz/yerel)

- **Python 3.11**
- **Pillow** — karakterlerin (tavşan, ayıcık, kedi), arkaplanın (gökyüzü gradyanı,
  güneş, bulutlar, yıldızlar, balonlar) ve Türkçe altyazı/başlıkların prosedürel çizimi
- **NumPy / SciPy** — enstrümantal müziğin (ukulele/piyano/ksilofon benzeri sentezlenmiş
  notalar) ve alkış efektlerinin sıfırdan sentezlenmesi, ses miksajı, konvolüsyon reverb,
  ses yeniden örnekleme
- **MoviePy 2.x** — kare kare üretilen animasyonun sesle senkronize edilip video olarak export edilmesi
- **espeak-ng + mbrola (tr2 — Türkçe kadın ses)** — vokal seslendirme (TTS), tamamen yerel/çevrimdışı
- **FFmpeg / ffprobe** — vokal son-işleme (EQ, chorus, echo, compressor, loudnorm), video encode (H.264/AAC) ve otomatik kalite kontrolü

Ücretli hiçbir servis veya API anahtarı kullanılmamıştır.

### Ses kalitesi güncellemesi (v2)

İlk sürümdeki sesin "robotik" ve düz bulunması üzerine ses hattı baştan gözden geçirildi:

- **Vokal:** Gerçek bir nötral/insansı Türkçe TTS motoru (ör. Piper neural TTS) araştırıldı;
  Piper motoru yerel olarak kurulabildi, fakat Türkçe ses modelleri yalnızca huggingface.co
  üzerinden dağıtılıyor ve bu oturumun ağ erişimi (yalnızca pypi/npm/GitHub gibi paket
  kaynaklarına izin veren bir allowlist üzerinden çalışıyor) o adrese bağlanmaya izin
  vermiyor — bu nedenle ücretli olmayan, tamamen yerel tek seçenek espeak-ng + mbrola
  (tr2) olarak kaldı. Robotik hissi elden geldiğince azaltmak için:
  - satırdan satıra hafif perde/hız varyasyonu eklendi (tek düze/monoton okuma hissi kırıldı),
  - her satır ffmpeg ile işlendi: EQ (sıcaklık ekleme + sert 3-4 kHz "robot" bandını bastırma),
    hafif chorus (doğal genişlik), kısa echo (kuru/steril hissi azaltma), compressor (ani
    seviye sıçramalarını yumuşatma) ve loudnorm (tutarlı ses seviyesi).
- **Müzik:** Tamamen yeniden bestelendi/sentezlendi — tekil pentatonik döngü yerine
  I-vi-IV-V akor ilerlemesi üzerine kurulu, akor değişimleriyle hareket eden bir melodi;
  "ukulele" tonu artık iki hafif detune edilmiş sesin (unison) toplamı ile daha dolgun;
  her nota için küçük rastgele zamanlama/velocity/pan farkları eklenerek (humanize) mekanik
  hissi azaltıldı; her ölçüye yumuşak bir sub-bass eklendi; tüm müzik yatağına basit bir
  konvolüsyon reverb uygulanarak kuru/sentetik "test tonu" hissi giderildi.

## Proje yapısı

```
Turkce_Bebek_Sarkisi/
├── assets/                 (yedek/ek varlıklar için ayrılmış, boş)
├── audio/
│   ├── vocals/              satır satır TTS ile üretilen vokal wav dosyaları
│   ├── music/                (bu projede müzik doğrudan bellekte sentezlenip mix'e eklendi)
│   ├── mixed/                nihai mikslenmiş şarkı sesi (audio/mixed/minik_ellerim_audio.wav)
│   └── timeline.json         satır satır zamanlama (TTS süresine göre otomatik hesaplanmış)
├── images/                  (bu projede kareler bellekte üretildiği için boş bırakıldı)
├── video/                   (ara video dosyaları için ayrılmış, boş)
├── output/
│   └── minik_ellerim.mp4     NİHAİ VİDEO
├── scripts/
│   ├── lyrics.py             şarkı sözleri + sahne/hareket planı (özgün içerik)
│   ├── gen_vocals.py         TTS ile vokal üretimi + zaman çizelgesi hesaplama
│   ├── gen_music.py          enstrümantal müzik sentezi + miksaj (numpy/scipy)
│   ├── characters.py         tavşan/ayıcık/kedi karakter çizimi (Pillow, prosedürel)
│   ├── background.py         pastel arkaplan: gökyüzü, güneş, bulut, yıldız, balon
│   └── render_video.py       ana video render + altyazı/başlık kompozisyonu (MoviePy)
└── README.md
```

> Not: Bu görev bulut tabanlı, masaüstü ortamı olmayan bir Claude Code oturumunda
> çalıştırıldığından proje `~/Desktop` yerine depo kökünde (`Turkce_Bebek_Sarkisi/`)
> oluşturulmuştur. Yerel bir bilgisayarda çalıştırıldığında aynı klasör yapısı
> `~/Desktop/Turkce_Bebek_Sarkisi` altında birebir kullanılabilir.

## Şarkı hakkında

**Konu:** "Minik Ellerim" — çocukların ellerini, parmaklarını ve basit hareketlerini
(alkış, yukarı-aşağı, parmak oynatma, el sallama) öğrenmesini sağlayan tekrarlayan
yapılı bir şarkı. "Super Simple Songs" tarzı basitlik/tekrar hissinden ilham alınmış,
fakat melodi, sözler, karakterler ve görseller tamamen özgündür.

**Sahne akışı:** açılış selamlaşma → eller burada / alkış / sağa-sola → alkış korosu →
yukarı/aşağı dans → parmak kıpırdatma / el sallama → tekrar bölümü (pekiştirme) →
hızlı final tekrarı (tüm hareketler + 3 karakter birlikte) → veda.

## Yeniden üretmek için (tam otomatik pipeline)

Gerekli sistem paketleri (Ubuntu/Debian, tek seferlik):

```bash
apt-get update && apt-get install -y ffmpeg espeak-ng mbrola mbrola-tr1 mbrola-tr2 \
    fonts-dejavu-core
pip install --break-system-packages pillow numpy scipy moviepy
```

Ardından sırasıyla:

```bash
cd Turkce_Bebek_Sarkisi/scripts

# 1) Vokali (TTS) satır satır üret + zaman çizelgesini hesapla
python3 gen_vocals.py

# 2) Enstrümantal müziği sentezle ve vokal ile mikslе
python3 gen_music.py

# 3) Görsel animasyonu + altyazıları oluştur, sesle senkronize et, MP4 export et
python3 render_video.py --out ../output/minik_ellerim.mp4 --fps 30

# (İsteğe bağlı) kısa bir önizleme render'ı için:
python3 render_video.py --out /tmp/preview.mp4 --preview 10
```

Kalite kontrolü (otomatik olarak da doğrulanmıştır, elle tekrar kontrol için):

```bash
ffprobe -v error -show_format -show_streams ../output/minik_ellerim.mp4
ffmpeg -i ../output/minik_ellerim.mp4 -af volumedetect -f null -
```

## Özgünlük notu

- Sözler ve sahne planı bu proje için yazılmıştır (`scripts/lyrics.py`).
- Müzik, numpy/scipy ile üretilen özgün bir nota dizisinden (C majör pentatonik üzerine
  kurulu basit bir arpej + ksilofon/piyano dokunuşları) sentezlenmiştir; hiçbir mevcut
  kaydın örneklemesi (sample) veya melodisi kullanılmamıştır.
- Karakterler (tavşan, ayıcık, kedi) ve arkaplan unsurları (güneş, bulut, yıldız, balon)
  Pillow ile geometrik ilkellerden (elips, çokgen, çizgi) sıfırdan çizilmiştir.
- Vokal, espeak-ng + mbrola'nın Türkçe kadın sesi (tr2) ile yerel olarak seslendirilmiştir.
