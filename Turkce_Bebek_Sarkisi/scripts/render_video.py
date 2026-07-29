"""
Ana video render scripti - MoviePy + PIL, tamamen yerel/ucretsiz.
Arkaplan + karakter animasyonu + Turkce altyazi/baslik kareleri prosedurel olarak uretilir,
sesle (audio/mixed/minik_ellerim_audio.wav) senkronize edilip MP4 olarak export edilir.
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from background import make_background, W, H
from characters import draw_character

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(PROJ, "audio", "timeline.json"), encoding="utf-8") as f:
    TL = json.load(f)

LINES = TL["lines"]
TOTAL_DUR = TL["total_duration"]

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_sub_font = ImageFont.truetype(FONT_BOLD, 68)
_banner_font = ImageFont.truetype(FONT_BOLD, 92)
_title_font = ImageFont.truetype(FONT_BOLD, 120)

SIDE_CHARACTER_IDS = {"l01", "l18", "l16", "l17"}


def line_index_at(t):
    idx = 0
    for i, ln in enumerate(LINES):
        if ln["start"] <= t:
            idx = i
        else:
            break
    return idx


def _rounded_box(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def _draw_text_center(draw, cx, y, text, font, fill, stroke_fill=None, stroke_width=0):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = cx - tw / 2 - bbox[0]
    draw.text((x, y), text, font=font, fill=fill, stroke_fill=stroke_fill, stroke_width=stroke_width)
    return th


def compose_frame(t):
    bg = make_background(t)

    idx = line_index_at(t)
    line = LINES[idx]
    action = line["action"]
    show_side_chars = line["id"] in SIDE_CHARACTER_IDS

    rabbit_size = (560, 760) if not show_side_chars else (620, 840)
    rabbit_img = draw_character("rabbit", rabbit_size, action, t, look=(0, 0))
    rx = int(W/2 - rabbit_size[0]/2)
    ry = int(H*0.92 - rabbit_size[1])
    bg.alpha_composite(rabbit_img, (rx, ry))

    if show_side_chars:
        side_size = (380, 520)
        bear_img = draw_character("bear", side_size, "wave_hello" if line["id"] in ("l01", "l18") else action, t + 0.3)
        cat_img = draw_character("cat", side_size, "wave_hello" if line["id"] in ("l01", "l18") else action, t + 0.6)
        bg.alpha_composite(bear_img, (int(W*0.06), int(H*0.95 - side_size[1])))
        bg.alpha_composite(cat_img, (int(W*0.94 - side_size[0]), int(H*0.95 - side_size[1])))

    d = ImageDraw.Draw(bg, "RGBA")

    if t < 1.0:
        alpha = int(255 * min(1.0, t / 0.6))
        _draw_text_center(d, W/2, H*0.06, "Minik Ellerim", _title_font, (255, 255, 255, alpha),
                           stroke_fill=(255, 120, 140, alpha), stroke_width=6)

    banner = line.get("banner")
    active = (line["start"] - 0.1) <= t <= (line["end"] + max(line.get("gap_after", 0.3) - 0.1, 0.15))
    if banner and active:
        pulse = 1.0 + 0.04 * np.sin(2 * np.pi * 2.0 * (t - line["start"]))
        f = ImageFont.truetype(FONT_BOLD, int(92 * pulse))
        bbox = d.textbbox((0, 0), banner, font=f)
        bw, bh = bbox[2]-bbox[0], bbox[3]-bbox[1]
        box = [W/2 - bw/2 - 40, H*0.10 - 20, W/2 + bw/2 + 40, H*0.10 + bh + 40]
        _rounded_box(d, box, 40, (255, 214, 120, 235))
        _draw_text_center(d, W/2, H*0.10, banner, f, (110, 60, 20, 255))

    subtitle_active = line["start"] - 0.05 <= t <= line["end"] + 0.25
    if subtitle_active:
        text = line["text"]
        box_top, box_bottom = H*0.815, H*0.92
        max_w = W - 100
        font = _sub_font
        bbox = d.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        if tw > max_w:
            size = int(68 * max_w / tw)
            font = ImageFont.truetype(FONT_BOLD, max(size, 34))
            bbox = d.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
        pad = 46
        box = [W/2 - tw/2 - pad, box_top, W/2 + tw/2 + pad, box_bottom]
        if box[0] < 24:
            box[0] = 24
        if box[2] > W - 24:
            box[2] = W - 24
        _rounded_box(d, box, 34, (40, 30, 60, 175))
        ty = box_top + (box_bottom - box_top - (bbox[3]-bbox[1])) / 2 - bbox[1]
        _draw_text_center(d, W/2, ty, text, font, (255, 255, 255, 255))

    return bg


def make_frame_rgb(t):
    frame = compose_frame(t).convert("RGB")
    return np.array(frame)


def render(out_path, fps=30, preview_seconds=None):
    from moviepy import VideoClip, AudioFileClip

    duration = TOTAL_DUR if preview_seconds is None else preview_seconds
    clip = VideoClip(lambda t: make_frame_rgb(t), duration=duration)
    audio_path = os.path.join(PROJ, "audio", "mixed", "minik_ellerim_audio.wav")
    audio = AudioFileClip(audio_path).subclipped(0, duration)
    clip = clip.with_audio(audio)
    clip.write_videofile(
        out_path,
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        audio_bitrate="160k",
        bitrate="4500k",
        ffmpeg_params=["-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart"],
        threads=4,
    )


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=os.path.join(PROJ, "output", "minik_ellerim.mp4"))
    p.add_argument("--preview", type=float, default=None)
    p.add_argument("--fps", type=int, default=30)
    args = p.parse_args()
    render(args.out, fps=args.fps, preview_seconds=args.preview)
