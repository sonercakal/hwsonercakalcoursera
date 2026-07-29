"""
Ozgun enstrumantal muzik + vokal miksi - tamamen numpy/scipy ile sentezlenir (ucretsiz/yerel).
- "Ukulele" benzeri arpej: birkac harmonigin toplami + orta hizli sonme (decay)
- "Ksilofon" benzeri vurus: saf sinuse yakin + hizli sonme
- "Piyano" benzeri pad: kok+besli nota, yavas sonme
- Yumusak alkis SFX: zarfli (enveloped) beyaz gurultu, clap sahnelerinde
Hicbir mevcut sarkinin melodisi kullanilmamistir; nota dizisi bu proje icin ozgun bestelenmistir.
"""
import json
import os
import numpy as np
from scipy.io import wavfile
from scipy import signal

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100

with open(os.path.join(PROJ, "audio", "timeline.json"), encoding="utf-8") as f:
    TL = json.load(f)

TOTAL_DUR = TL["total_duration"] + 0.4  # kucuk tampon
N = int(TOTAL_DUR * SR)

# ---------- Nota frekanslari (C majör pentatonik - basit, neseli, ozgun dizilim) ----------
NOTES = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "G4": 392.00, "A4": 440.00,
    "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99,
    "C3": 130.81, "G3": 196.00, "A3": 220.00, "F3": 174.61,
}


def env_pluck(n, sr, decay=3.2, attack=0.004):
    t = np.arange(n) / sr
    a = np.clip(t / attack, 0, 1)
    d = np.exp(-decay * t)
    return a * d


def tone_ukulele(freq, dur, sr=SR, vol=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    wave = (np.sin(2*np.pi*freq*t) +
            0.5*np.sin(2*np.pi*2*freq*t + 0.3) +
            0.25*np.sin(2*np.pi*3*freq*t + 0.6) +
            0.12*np.sin(2*np.pi*4.01*freq*t))
    wave *= env_pluck(n, sr, decay=3.0)
    return (wave * vol).astype(np.float64)


def tone_xylophone(freq, dur, sr=SR, vol=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    wave = (np.sin(2*np.pi*freq*t) +
            0.18*np.sin(2*np.pi*2.76*freq*t))
    wave *= env_pluck(n, sr, decay=7.5, attack=0.002)
    return (wave * vol).astype(np.float64)


def tone_piano_pad(freq, dur, sr=SR, vol=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    wave = (np.sin(2*np.pi*freq*t) +
            0.35*np.sin(2*np.pi*2*freq*t) +
            0.15*np.sin(2*np.pi*3*freq*t))
    wave *= env_pluck(n, sr, decay=1.1, attack=0.01)
    return (wave * vol).astype(np.float64)


def soft_clap(sr=SR, vol=0.9):
    dur = 0.11
    n = int(dur * sr)
    noise = np.random.default_rng(42).standard_normal(n)
    # basit alcak-gecirgen yumusatma (birkac kez hareketli ortalama) -> sert olmayan "clap" hissi
    kernel = np.ones(18) / 18
    noise = np.convolve(noise, kernel, mode="same")
    t = np.arange(n) / sr
    env = np.exp(-t / 0.028)
    env[: int(0.002*sr)] *= np.linspace(0, 1, int(0.002*sr))
    return (noise * env * vol).astype(np.float64)


def mix_add(buf, sound, start_sample):
    end = start_sample + len(sound)
    if end > len(buf):
        sound = sound[: len(buf) - start_sample]
        end = len(buf)
    if start_sample < 0:
        return
    buf[start_sample:end] += sound


# ---------- Enstrumantal yatak: arpej dongusu ----------
music = np.zeros(N, dtype=np.float64)

BAR_PATTERNS = [
    ["C4", "E4", "G4", "E4", "A4", "G4", "E4", "D4"],
    ["G3", "C4", "E4", "G4", "C5", "G4", "E4", "C4"],
    ["A3", "C4", "E4", "A4", "C5", "A4", "E4", "C4"],
    ["F3", "A3", "C4", "F3", "G3", "C4", "E4", "D4"],
]
TEMPO = 106.0
EIGHTH = 60.0 / TEMPO / 2.0

t_cursor = 0.0
bar_i = 0
while t_cursor < TOTAL_DUR:
    pattern = BAR_PATTERNS[bar_i % len(BAR_PATTERNS)]
    for step, note_name in enumerate(pattern):
        if t_cursor >= TOTAL_DUR:
            break
        freq = NOTES[note_name]
        s = tone_ukulele(freq, EIGHTH * 1.9, vol=0.16)
        mix_add(music, s, int(t_cursor * SR))
        if step % 4 == 0:
            s2 = tone_xylophone(freq * 2, EIGHTH * 1.4, vol=0.10)
            mix_add(music, s2, int(t_cursor * SR))
        t_cursor += EIGHTH
    # her cubuk (bar) basina yumusak piyano pad
    root = NOTES[pattern[0]] / 2 if NOTES[pattern[0]] > 200 else NOTES[pattern[0]]
    pad = tone_piano_pad(root, EIGHTH * 8, vol=0.09)
    mix_add(music, pad, int((t_cursor - EIGHTH * 8) * SR))
    bar_i += 1

# ---------- Vokal parcasini olustur (satir wav dosyalarini zaman cizelgesine yerlestir) ----------
vocal = np.zeros(N, dtype=np.float64)
vocal_active = np.zeros(N, dtype=bool)

for line in TL["lines"]:
    path = os.path.join(PROJ, "audio", "vocals", f"{line['id']}.wav")
    line_sr, data = wavfile.read(path)
    data = data.astype(np.float64) / 32768.0
    if line_sr != SR:
        n_new = int(round(len(data) * SR / line_sr))
        data = signal.resample(data, n_new)
    start = int(line["start"] * SR)
    end = start + len(data)
    if end > N:
        data = data[: N - start]
        end = N
    vocal[start:end] += data * 1.05
    vocal_active[max(0, start - int(0.05*SR)): min(N, end + int(0.15*SR))] = True

    # clap / fast_repeat sahnelerinde satir suresine yayilmis 3 hafif alkis sfx
    if line.get("action") in ("clap", "fast_repeat"):
        dur = line["end"] - line["start"]
        for k in range(3):
            ct = line["start"] + dur * (0.15 + 0.32 * k)
            mix_add(music, soft_clap(vol=0.5), int(ct * SR))

# ---------- Vokal aktifken muzigi hafifce kis (basit ducking) ----------
duck_gain = np.where(vocal_active, 0.45, 1.0)
# yumusak gecis icin kisa bir hareketli ortalama uygula
smooth_kernel = np.ones(int(0.05 * SR)) / int(0.05 * SR)
duck_gain = np.convolve(duck_gain, smooth_kernel, mode="same")
music *= duck_gain

mixed = music + vocal

# ---------- Normalize (clipping onleme) ----------
peak = np.max(np.abs(mixed)) + 1e-9
target_peak = 0.92
mixed = mixed * (target_peak / peak)

stereo = np.stack([mixed, mixed], axis=1)
stereo_i16 = np.clip(stereo * 32767, -32768, 32767).astype(np.int16)

os.makedirs(os.path.join(PROJ, "audio", "mixed"), exist_ok=True)
out_path = os.path.join(PROJ, "audio", "mixed", "minik_ellerim_audio.wav")
wavfile.write(out_path, SR, stereo_i16)
print("Yazildi:", out_path, "sure:", len(stereo_i16)/SR, "sn")
