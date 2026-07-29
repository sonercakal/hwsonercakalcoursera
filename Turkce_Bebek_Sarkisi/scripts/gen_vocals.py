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

VOICE = "mb-tr2"   # Turkce, kadin, mbrola (sicak/dogal ses)
FALLBACK_VOICE = "tr+f3"  # espeak formant kadin sesi (mbrola calismazsa)
SPEED = 120   # kelime/dk - yavas ve anlasilir
PITCH = 62    # hafif tiz, cocuk dostu sicak ton


def synth_line(text, out_path):
    cmd = ["espeak-ng", "-v", VOICE, "-s", str(SPEED), "-p", str(PITCH), "-a", "180", text, "-w", out_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    ok = os.path.exists(out_path) and os.path.getsize(out_path) > 500
    if not ok:
        cmd = ["espeak-ng", "-v", FALLBACK_VOICE, "-s", str(SPEED), "-p", str(PITCH), "-a", "180", text, "-w", out_path]
        subprocess.run(cmd, capture_output=True, text=True)
    return result


def wav_duration(path):
    with contextlib.closing(wave.open(path, 'r')) as f:
        frames = f.getnframes()
        rate = f.getframerate()
        return frames / float(rate)


def main():
    timeline = []
    t = INTRO_SILENCE
    for line in LINES:
        out_path = os.path.join(VOCALS_DIR, f"{line['id']}.wav")
        synth_line(line["text"], out_path)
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
