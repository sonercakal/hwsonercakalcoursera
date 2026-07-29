"""
Ozgun, basit sekilli, buyuk gozlu, korkutucu olmayan cocuk dostu karakterler.
Tum sekiller PIL ImageDraw ilkelleriyle (ellipse/polygon/line) prosedurel olarak cizilir.
Hicbir hazir gorsel/varlik kullanilmaz - tamamen bu proje icin ozgun tasarlanmistir.
"""
import math
from PIL import Image, ImageDraw


def _lighten(c, amt):
    return tuple(min(255, int(v + (255 - v) * amt)) for v in c)


def _darken(c, amt):
    return tuple(max(0, int(v * (1 - amt))) for v in c)


def draw_big_eye(draw, cx, cy, r, look=(0, 0)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(40, 30, 30, 255), width=max(2, int(r // 12)))
    pr = r * 0.56
    px, py = cx + look[0] * r * 0.28, cy + look[1] * r * 0.28
    draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(45, 32, 30, 255))
    hr = r * 0.22
    draw.ellipse([px - pr * 0.35 - hr, py - pr * 0.35 - hr, px - pr * 0.35 + hr, py - pr * 0.35 + hr], fill=(255, 255, 255, 230))


def draw_blush(draw, cx, cy, r, color=(255, 160, 170)):
    draw.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(*color, 130))


def draw_smile(draw, cx, cy, w, h, width=6, color=(60, 40, 40)):
    draw.arc([cx - w, cy - h, cx + w, cy + h], start=15, end=165, fill=color, width=width)


def _arm(draw, shoulder, angle_deg, length, hand_r, color, outline, wiggle_fingers=False, finger_phase=0.0):
    """Kol: omuzdan verilen aciyla uzanan kalin cizgi + uctaki el (daire)."""
    ang = math.radians(angle_deg)
    sx, sy = shoulder
    hx = sx + length * math.sin(ang)
    hy = sy + length * math.cos(ang)
    draw.line([sx, sy, hx, hy], fill=color, width=int(hand_r * 1.5))
    draw.ellipse([sx - hand_r*0.6, sy - hand_r*0.6, sx + hand_r*0.6, sy + hand_r*0.6], fill=color)
    draw.ellipse([hx - hand_r, hy - hand_r, hx + hand_r, hy + hand_r], fill=color, outline=outline, width=3)
    if wiggle_fingers:
        for i in range(3):
            fa = ang + math.radians(-28 + 28 * i) + 0.5 * math.sin(finger_phase + i * 1.7)
            fx = hx + hand_r * 1.15 * math.sin(fa)
            fy = hy - hand_r * 1.15 * math.cos(fa)
            draw.line([hx, hy, fx, fy], fill=outline, width=4)
    return (hx, hy)


def arm_angle_for_action(action, t, side, bpm_phase):
    """side: 'L' ya da 'R'. Deger derece cinsinden, 0=asagi sarkik, 180=yukari, +sag/-sol disari acilir."""
    w = 2 * math.pi
    if action == "wave_hello" or action == "wave_bye" or action == "wave_hand":
        if side == "R":
            return 130 + 30 * math.sin(w * 1.7 * t)
        return 25 + 8 * math.sin(w * 0.9 * t + 1.0)
    if action == "present_hands":
        base = 95
        return (base if side == "R" else -base) + 6 * math.sin(w * 0.8 * t)
    if action == "clap":
        # eller bas ustunde, gokyuzune karsi net gorunecek sekilde birlesip acilir
        base = 140 + 35 * (0.5 + 0.5 * math.cos(w * 2.3 * t))
        return base if side == "R" else -base
    if action == "side_to_side":
        return (35 if side == "R" else -35) + 10 * math.sin(w * 0.7 * t)
    if action == "hands_up":
        return 170 if side == "R" else -170
    if action == "hands_down":
        return 12 if side == "R" else -12
    if action == "updown_dance":
        v = 0.5 + 0.5 * math.sin(w * 1.0 * t)
        ang = 12 + v * (170 - 12)
        return ang if side == "R" else -ang
    if action == "wiggle_fingers":
        base = 100
        return (base if side == "R" else -base) + 5 * math.sin(w * 1.2 * t)
    if action == "fast_repeat":
        cycle = ["clap", "hands_up", "hands_down", "wave_hand"]
        idx = int(t * 2.4) % len(cycle)
        return arm_angle_for_action(cycle[idx], t, side, bpm_phase)
    # idle
    return (20 if side == "R" else -20) + 8 * math.sin(w * 0.6 * t)


PALETTES = {
    "rabbit": dict(body=(255, 250, 244), body_o=(230, 210, 195), ear_in=(255, 190, 205), belly=(255, 236, 214)),
    "bear":   dict(body=(214, 168, 122), body_o=(160, 118, 80), ear_in=(255, 214, 200), belly=(250, 230, 205)),
    "cat":    dict(body=(255, 214, 150), body_o=(214, 160, 100), ear_in=(255, 200, 200), belly=(255, 245, 230)),
}


def draw_character(kind, size, action, t, look=(0, 0), scale=1.0, bounce=True):
    """kind: 'rabbit' | 'bear' | 'cat'. size=(w,h) RGBA canvas. Karakter alt-orta hizali cizilir."""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pal = PALETTES[kind]
    cx = w / 2
    if action == "side_to_side":
        cx += math.sin(2 * math.pi * 0.55 * t) * 0.09 * w
    base_y = h * 0.90
    bob = math.sin(2 * math.pi * 0.9 * t) * (10 if bounce else 0) * scale
    body_w, body_h = 0.42 * w, 0.40 * h
    body_top = base_y - body_h + bob
    d.ellipse([cx - body_w/2, body_top, cx + body_w/2, body_top + body_h], fill=pal["body"], outline=pal["body_o"], width=5)
    belly_w, belly_h = body_w * 0.55, body_h * 0.5
    d.ellipse([cx - belly_w/2, body_top + body_h*0.32, cx + belly_w/2, body_top + body_h*0.32 + belly_h], fill=pal["belly"])

    head_r = 0.24 * w
    head_cy = body_top - head_r * 0.62
    shoulder_l = (cx - body_w*0.34, body_top + body_h*0.22)
    shoulder_r = (cx + body_w*0.34, body_top + body_h*0.22)
    arm_len = head_r * 1.55
    hand_r = head_r * 0.42
    finger_phase = 2 * math.pi * 2.0 * t

    foot_y = body_top + body_h - 6
    for fx in (cx - body_w*0.22, cx + body_w*0.22):
        d.ellipse([fx - head_r*0.22, foot_y - head_r*0.12, fx + head_r*0.22, foot_y + head_r*0.22], fill=pal["body"], outline=pal["body_o"], width=3)

    # kafa
    d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=pal["body"], outline=pal["body_o"], width=5)

    if kind == "rabbit":
        ear_w, ear_h = head_r * 0.42, head_r * 1.55
        for dx, tilt in ((-1, -8), (1, 8)):
            ex = cx + dx * head_r * 0.5
            ey = head_cy - head_r * 0.55
            d.ellipse([ex - ear_w/2, ey - ear_h, ex + ear_w/2, ey], fill=pal["body"], outline=pal["body_o"], width=4)
            d.ellipse([ex - ear_w*0.28, ey - ear_h*0.82, ex + ear_w*0.28, ey - ear_h*0.15], fill=pal["ear_in"])
    elif kind == "bear":
        er = head_r * 0.34
        for dx in (-1, 1):
            ex = cx + dx * head_r * 0.72
            ey = head_cy - head_r * 0.78
            d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=pal["body"], outline=pal["body_o"], width=4)
            d.ellipse([ex - er*0.5, ey - er*0.5, ex + er*0.5, ey + er*0.5], fill=pal["ear_in"])
    elif kind == "cat":
        ear_w = head_r * 0.62
        for dx in (-1, 1):
            ex = cx + dx * head_r * 0.62
            ey = head_cy - head_r * 0.78
            d.polygon([(ex - ear_w/2, ey + ear_w*0.35), (ex + ear_w/2, ey + ear_w*0.35), (ex, ey - ear_w*0.55)],
                      fill=pal["body"], outline=pal["body_o"])
            d.polygon([(ex - ear_w*0.22, ey + ear_w*0.18), (ex + ear_w*0.22, ey + ear_w*0.18), (ex, ey - ear_w*0.15)],
                      fill=pal["ear_in"])
        tail_x = cx + body_w*0.42
        tail_y = body_top + body_h*0.55
        d.arc([tail_x - head_r*0.9, tail_y - head_r*1.2, tail_x + head_r*0.9, tail_y + head_r*1.2], start=250, end=350, fill=pal["body_o"], width=10)

    ang_r = arm_angle_for_action(action, t, "R", t)
    ang_l = arm_angle_for_action(action, t, "L", t)
    wiggle = (action == "wiggle_fingers")
    _arm(d, shoulder_l, -abs(ang_l) if ang_l < 0 else -ang_l, arm_len, hand_r, pal["body"], pal["body_o"], wiggle, finger_phase)
    _arm(d, shoulder_r, ang_r, arm_len, hand_r, pal["body"], pal["body_o"], wiggle, finger_phase + 0.8)

    er = head_r * 0.32
    draw_big_eye(d, cx - head_r*0.34, head_cy - head_r*0.05, er, look)
    draw_big_eye(d, cx + head_r*0.34, head_cy - head_r*0.05, er, look)
    draw_blush(d, cx - head_r*0.62, head_cy + head_r*0.28, head_r*0.22)
    draw_blush(d, cx + head_r*0.62, head_cy + head_r*0.28, head_r*0.22)

    if kind == "rabbit":
        d.polygon([(cx - head_r*0.09, head_cy + head_r*0.22), (cx + head_r*0.09, head_cy + head_r*0.22), (cx, head_cy + head_r*0.36)], fill=(255, 150, 165))
    elif kind == "bear":
        d.ellipse([cx - head_r*0.16, head_cy + head_r*0.18, cx + head_r*0.16, head_cy + head_r*0.4], fill=(90, 60, 55))
    elif kind == "cat":
        d.polygon([(cx - head_r*0.08, head_cy + head_r*0.2), (cx + head_r*0.08, head_cy + head_r*0.2), (cx, head_cy + head_r*0.3)], fill=(230, 140, 150))

    draw_smile(d, cx, head_cy + head_r*0.18, head_r*0.32, head_r*0.22)
    return img
