"""
Ozgun enstrumantal muzik + vokal miksi - tamamen numpy/scipy ile sentezlenir (ucretsiz/yerel).
v2: daha sicak/dolgun tonlar (detune unison + harmonik yigin), insan eli hissi veren hafif
zamanlama/velocity rastgeleligi (humanize), stereo pan, basit konvolusyon reverb ve
I-vi-IV-V ilerlemesine dayali daha zengin bir akor/melodi yapisi.
Hicbir mevcut sarkinin melodisi kullanilmamistir; nota dizisi bu proje icin ozgun bestelenmistir.
"""
import json
import os
import numpy as np
from scipy.io import wavfile
from scipy import signal

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100
RNG = np.random.default_rng(7)

with open(os.path.join(PROJ, "audio", "timeline.json"), encoding="utf-8") as f:
    TL = json.load(f)

TOTAL_DUR = TL["total_duration"] + 0.4
N = int(TOTAL_DUR * SR)

# ---------- Nota frekanslari (C major - I-vi-IV-V ilerlemesi icin gereken notalar) ----------
NOTES = {
    "C2": 65.41, "F2": 87.31, "G2": 98.00, "A2": 110.00,
    "C3": 130.81, "D3": 146.83, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
    "C5": 523.25, "D5": 587.33, "E5": 659.25,
}


def _raised_cos_attack(n, attack_n):
    a = np.ones(n)
    an = min(attack_n, n)
    a[:an] = 0.5 - 0.5 * np.cos(np.pi * np.arange(an) / an)
    return a


def _triangle_partials(freq, t, n_partials=4):
    """Ucgen dalgaya yakin, yumusak/sicak bir spektrum (sadece tek harmonikler, 1/n^2 sonumlu)."""
    wave = np.zeros_like(t)
    for k in range(n_partials):
        n_h = 2 * k + 1
        sign = -1.0 if (k % 2) else 1.0
        wave += (sign / (n_h ** 2)) * np.sin(2 * np.pi * freq * n_h * t)
    return wave


def tone_ukulele(freq, dur, sr=SR, vol=1.0, decay=2.6):
    n = int(dur * sr)
    t = np.arange(n) / sr
    detune = 0.006
    w1 = _triangle_partials(freq * (1 - detune), t)
    w2 = _triangle_partials(freq * (1 + detune), t)
    wave = 0.5 * (w1 + w2)
    env = _raised_cos_attack(n, int(0.006 * sr)) * np.exp(-decay * t)
    return (wave * env * vol).astype(np.float64)


def tone_xylophone(freq, dur, sr=SR, vol=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    wave = np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(2 * np.pi * 2.76 * freq * t)
    env = _raised_cos_attack(n, int(0.003 * sr)) * np.exp(-7.0 * t)
    return (wave * env * vol).astype(np.float64)


def tone_piano_pad(freq, dur, sr=SR, vol=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    wave = (np.sin(2*np.pi*freq*t) +
            0.45*np.sin(2*np.pi*2*freq*t) +
            0.22*np.sin(2*np.pi*3*freq*t) +
            0.10*np.sin(2*np.pi*4*freq*t))
    env = _raised_cos_attack(n, int(0.02 * sr)) * np.exp(-1.0 * t)
    return (wave * env * vol).astype(np.float64)


def tone_subbass(freq, dur, sr=SR, vol=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    wave = np.sin(2 * np.pi * freq * t)
    env = _raised_cos_attack(n, int(0.03 * sr)) * np.exp(-0.9 * t)
    return (wave * env * vol).astype(np.float64)


def soft_clap(sr=SR, vol=0.9):
    dur = 0.11
    n = int(dur * sr)
    noise = RNG.standard_normal(n)
    kernel = np.ones(18) / 18
    noise = np.convolve(noise, kernel, mode="same")
    t = np.arange(n) / sr
    env = np.exp(-t / 0.026)
    env[: int(0.002*sr)] *= np.linspace(0, 1, int(0.002*sr))
    return (noise * env * vol).astype(np.float64)


def pan_gains(pan):
    pan = np.clip(pan, -1.0, 1.0)
    left = np.sqrt(0.5 * (1 - pan))
    right = np.sqrt(0.5 * (1 + pan))
    return left, right


def mix_add_stereo(buf, mono_sound, start_sample, pan=0.0):
    left, right = pan_gains(pan)
    n = len(mono_sound)
    end = start_sample + n
    if start_sample < 0 or start_sample >= len(buf):
        return
    if end > len(buf):
        mono_sound = mono_sound[: len(buf) - start_sample]
        end = len(buf)
    buf[start_sample:end, 0] += mono_sound * left
    buf[start_sample:end, 1] += mono_sound * right


# ---------- Enstrumantal yatak (stereo) ----------
music = np.zeros((N, 2), dtype=np.float64)

# I - vi - IV - V ilerlemesi (C majör) - sicak, tanidik ve neseli, tamamen ozgun bir melodik
# cizgi ile aranje edilmis (mevcut hicbir sarkidan alinti degildir).
PROGRESSION = [
    dict(bass="C3", pattern=["C4", "E4", "G4", "E4", "C5", "G4", "E4", "D4"]),
    dict(bass="A2", pattern=["A3", "C4", "E4", "C4", "A4", "E4", "C4", "B3"]),
    dict(bass="F2", pattern=["F3", "A3", "C4", "A3", "F4", "C4", "A3", "G3"]),
    dict(bass="G2", pattern=["G3", "B3", "D4", "B3", "G4", "D4", "B3", "A3"]),
]
TEMPO = 100.0
EIGHTH = 60.0 / TEMPO / 2.0

t_cursor = 0.0
bar_i = 0
pan_cycle = [-0.35, 0.1, 0.35, -0.1]
while t_cursor < TOTAL_DUR:
    chord = PROGRESSION[bar_i % len(PROGRESSION)]
    pattern = chord["pattern"]
    for step, note_name in enumerate(pattern):
        if t_cursor >= TOTAL_DUR:
            break
        jitter = RNG.uniform(-0.012, 0.012)
        vel = RNG.uniform(0.88, 1.05)
        start_t = max(0.0, t_cursor + jitter)
        freq = NOTES[note_name]
        pan = pan_cycle[step % len(pan_cycle)] + RNG.uniform(-0.05, 0.05)
        s = tone_ukulele(freq, EIGHTH * 2.1, vol=0.15 * vel)
        mix_add_stereo(music, s, int(start_t * SR), pan=pan)
        if step % 4 == 0:
            s2 = tone_xylophone(freq * 2, EIGHTH * 1.4, vol=0.085 * vel)
            mix_add_stereo(music, s2, int(start_t * SR), pan=-pan * 0.6)
        t_cursor += EIGHTH
    pad = tone_piano_pad(NOTES[pattern[0]], EIGHTH * 8, vol=0.10)
    mix_add_stereo(music, pad, int((t_cursor - EIGHTH * 8) * SR), pan=0.0)
    bass = tone_subbass(NOTES[chord["bass"]], EIGHTH * 8, vol=0.075)
    mix_add_stereo(music, bass, int((t_cursor - EIGHTH * 8) * SR), pan=0.0)
    bar_i += 1

# ---------- Vokal parcasini olustur (satir wav dosyalarini zaman cizelgesine yerlestir) ----------
vocal = np.zeros((N, 2), dtype=np.float64)
vocal_active = np.zeros(N, dtype=bool)

for line in TL["lines"]:
    path = os.path.join(PROJ, "audio", "vocals", f"{line['id']}.wav")
    line_sr, data = wavfile.read(path)
    data = data.astype(np.float64) / 32768.0
    if data.ndim > 1:
        data = data.mean(axis=1)
    if line_sr != SR:
        n_new = int(round(len(data) * SR / line_sr))
        data = signal.resample(data, n_new)
    start = int(line["start"] * SR)
    end = start + len(data)
    if end > N:
        data = data[: N - start]
        end = N
    vocal[start:end, 0] += data
    vocal[start:end, 1] += data
    vocal_active[max(0, start - int(0.05*SR)): min(N, end + int(0.15*SR))] = True

    if line.get("action") in ("clap", "fast_repeat"):
        dur = line["end"] - line["start"]
        for k in range(3):
            ct = line["start"] + dur * (0.15 + 0.32 * k)
            mix_add_stereo(music, soft_clap(vol=0.38), int(ct * SR), pan=0.0)

# ---------- Vokal aktifken muzigi hafifce kis (basit ducking, yumusak gecisli) ----------
duck_gain = np.where(vocal_active, 0.55, 1.0)
smooth_kernel = np.ones(int(0.08 * SR)) / int(0.08 * SR)
duck_gain = np.convolve(duck_gain, smooth_kernel, mode="same")
music *= duck_gain[:, None]

# ---------- Muzik icin basit/sicak konvolusyon reverb (kuru sentetik hissi azaltir) ----------
def make_reverb_ir(sr=SR, dur=1.1, tau=0.35, seed=11):
    n = int(dur * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(seed)
    ir_l = rng.standard_normal(n) * np.exp(-t / tau)
    ir_r = rng.standard_normal(n) * np.exp(-t / tau)
    ir_l[0] = 1.0
    ir_r[0] = 1.0
    return ir_l, ir_r


ir_l, ir_r = make_reverb_ir()
wet_l = signal.fftconvolve(music[:, 0], ir_l, mode="full")[:N]
wet_r = signal.fftconvolve(music[:, 1], ir_r, mode="full")[:N]
dry_peak = np.max(np.abs(music)) + 1e-9
wet_peak = max(np.max(np.abs(wet_l)), np.max(np.abs(wet_r))) + 1e-9
wet_l *= dry_peak / wet_peak
wet_r *= dry_peak / wet_peak

WET_MIX = 0.22
music[:, 0] = (1 - WET_MIX) * music[:, 0] + WET_MIX * wet_l
music[:, 1] = (1 - WET_MIX) * music[:, 1] + WET_MIX * wet_r

mixed = music + vocal * 1.05

# ---------- Normalize (clipping onleme) ----------
peak = np.max(np.abs(mixed)) + 1e-9
target_peak = 0.92
mixed = mixed * (target_peak / peak)

stereo_i16 = np.clip(mixed * 32767, -32768, 32767).astype(np.int16)

os.makedirs(os.path.join(PROJ, "audio", "mixed"), exist_ok=True)
out_path = os.path.join(PROJ, "audio", "mixed", "minik_ellerim_audio.wav")
wavfile.write(out_path, SR, stereo_i16)
print("Yazildi:", out_path, "sure:", len(stereo_i16)/SR, "sn")
