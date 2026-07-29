"""
Satir satir Turkce vokal (TTS) uretir - espeak-ng + mbrola tr2 (kadin ses), ucretsiz/yerel.
Cikti: audio/vocals/<id>.wav  ve  audio/timeline.json (zamanlama)
"""
import json
import subprocess
import wave
import contextlib
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lyrics import LINES, INTRO_SILENCE, OUTRO_SILENCE

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCALS_DIR = os.path.join(PROJ, "audio", "vocals")
os.makedirs(VOCALS_DIR, exist_ok=True)

VOICE = "mb-tr2"   # Turkce, kadin, mbrola (diphone - formant sentezden daha az robotik)
FALLBACK_VOICE = "tr+f3"  # espeak formant kadin sesi (mbrola calismazsa)
BASE_SPEED = 128   # kelime/dk - yavas ve anlasilir
BASE_PITCH = 60    # sicak/yumusak ton (asiri tiz "robotik" hissi azaltir)

# Robotik/monoton hissi kirmak icin satirdan satira hafif dogal varyasyon.
_PITCH_WOBBLE = [0, 3, -2, 4, -3, 2, 0, -2, 3, 1, -1, 2, -3, 1, 0, 3, -2, 2, 0, -1, 2, -2, 1]
_SPEED_WOBBLE = [0, -4, 3, -2, 4, 0, -3, 2, -2, 3, 0, -4, 2, 0, -2, 3, -3, 1, 0, -2, 2, 0, -1]

# Doğal olmayan "buzzy/robotik" tınıyı yumuşatan, sıcaklık katan ffmpeg efekt zinciri:
# - highpass/lowpass: asiri tiz kazinti ve alt gurultu temizlenir
# - iki equalizer: alt-orta sicaklik eklenir, sert 3-5kHz "robot" bolgesi bastirilir
# - chorus: tek notali/duz sentetik tona hafif dogal genislik/kalinlik katar
# - aecho (kisa): kuru/steril hissi azaltip hafif oda/sicaklik katar
# - acompressor: mbrola'nin ani seviye sicramalarini yumusatir
VOCAL_FX = (
    "highpass=f=90,"
    "equalizer=f=300:t=o:w=1.2:g=4,"
    "equalizer=f=3800:t=o:w=1.3:g=-6,"
    "lowpass=f=7600,"
    "chorus=0.55:0.9:50:0.4:0.25:2,"
    "aecho=0.5:0.55:35:0.2,"
    "acompressor=threshold=-20dB:ratio=2.2:attack=8:release=200,"
    "loudnorm=I=-16:TP=-1.5:LRA=6"
)


def synth_line(text, out_path, idx=0):
    raw_path = out_path + ".raw.wav"
    pitch = BASE_PITCH + _PITCH_WOBBLE[idx % len(_PITCH_WOBBLE)]
    speed = BASE_SPEED + _SPEED_WOBBLE[idx % len(_SPEED_WOBBLE)]
    cmd = ["espeak-ng", "-v", VOICE, "-s", str(speed), "-p", str(pitch), "-a", "180", text, "-w", raw_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    ok = os.path.exists(raw_path) and os.path.getsize(raw_path) > 500
    if not ok:
        cmd = ["espeak-ng", "-v", FALLBACK_VOICE, "-s", str(speed), "-p", str(pitch), "-a", "180", text, "-w", raw_path]
        subprocess.run(cmd, capture_output=True, text=True)

    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", raw_path, "-af", VOCAL_FX, "-ar", "22050", out_path],
        check=True,
    )
    os.remove(raw_path)
    return result


def wav_duration(path):
    with contextlib.closing(wave.open(path, 'r')) as f:
        frames = f.getnframes()
        rate = f.getframerate()
        return frames / float(rate)


def main():
    timeline = []
    t = INTRO_SILENCE
    for idx, line in enumerate(LINES):
        out_path = os.path.join(VOCALS_DIR, f"{line['id']}.wav")
        synth_line(line["text"], out_path, idx)
        dur = wav_duration(out_path)
        entry = dict(line)
        entry["start"] = round(t, 3)
        entry["dur"] = round(dur, 3)
        entry["end"] = round(t + dur, 3)
        timeline.append(entry)
        t = entry["end"] + line.get("gap_after", 0.3)
        print(f"{line['id']:5s} [{entry['start']:6.2f} - {entry['end']:6.2f}]  {line['text']}")

    total_duration = round(t + OUTRO_SILENCE, 3)
    with open(os.path.join(PROJ, "audio", "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(dict(total_duration=total_duration, intro_silence=INTRO_SILENCE,
                        outro_silence=OUTRO_SILENCE, lines=timeline), f, ensure_ascii=False, indent=2)

    print(f"\nToplam video suresi (intro+outro dahil): {total_duration:.2f} sn")


if __name__ == "__main__":
    main()
