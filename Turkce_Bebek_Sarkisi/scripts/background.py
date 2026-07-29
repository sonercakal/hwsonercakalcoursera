"""
Pastel arkaplan: gokyuzu gradyani, gunes, bulutlar, yildizlar, balonlar.
Performans icin statik gradyan+gunes bir kez uretilip her karede kopyalanir;
sadece bulut/yildiz/balon gibi hareketli ogeler kare basina yeniden cizilir.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920

SKY_TOP = np.array([191, 214, 250])
SKY_BOTTOM = np.array([255, 231, 214])

CLOUD_COLOR = (255, 255, 255, 235)
STAR_COLOR = (255, 244, 200)
SUN_COLOR = (255, 213, 110)

BALLOON_COLORS = [(255, 138, 148), (140, 200, 255), (180, 235, 160), (255, 205, 120)]


def _make_sky_gradient():
    grad = np.linspace(0, 1, H).reshape(H, 1, 1)
    col = SKY_TOP.reshape(1, 1, 3) * (1 - grad) + SKY_BOTTOM.reshape(1, 1, 3) * grad
    col = np.repeat(col, W, axis=1).astype(np.uint8)
    alpha = np.full((H, W, 1), 255, dtype=np.uint8)
    return Image.fromarray(np.concatenate([col, alpha], axis=2), "RGBA")


_BASE_SKY = _make_sky_gradient()


def _draw_sun(draw, cx, cy, r):
    for i in range(8):
        ang = math.radians(i * 45 + 22.5)
        x1, y1 = cx + math.cos(ang) * r * 1.15, cy + math.sin(ang) * r * 1.15
        x2, y2 = cx + math.cos(ang) * r * 1.5, cy + math.sin(ang) * r * 1.5
        draw.line([x1, y1, x2, y2], fill=(*SUN_COLOR, 200), width=10)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*SUN_COLOR, 255))
    draw.ellipse([cx - r*0.6, cy - r*0.6, cx + r*0.35, cy + r*0.35], fill=(255, 232, 170, 160))


STARS = [(120, 260, 16), (940, 200, 12), (860, 420, 10), (90, 520, 11), (990, 640, 14), (150, 760, 9)]
CLOUDS = [(0.15, 0.16, 1.0), (0.72, 0.30, 0.8), (0.40, 0.10, 0.65)]
BALLOONS = [(-0.08, 0.62, 0), (1.08, 0.70, 1), (-0.05, 0.85, 2)]


def _draw_cloud(draw, cx, cy, scale):
    puffs = [(-1.0, 0.0, 0.55), (-0.45, -0.35, 0.7), (0.25, -0.4, 0.75), (0.9, -0.1, 0.6), (0.3, 0.15, 0.9), (-0.4, 0.2, 0.75)]
    base_r = 55 * scale
    for dx, dy, s in puffs:
        r = base_r * s
        draw.ellipse([cx + dx*base_r*1.3 - r, cy + dy*base_r*1.3 - r, cx + dx*base_r*1.3 + r, cy + dy*base_r*1.3 + r], fill=CLOUD_COLOR)


def _draw_balloon(draw, cx, cy, color, t, idx):
    bob = math.sin(2*math.pi*0.35*t + idx*1.7) * 14
    cy = cy + bob
    rw, rh = 46, 58
    draw.line([cx, cy + rh, cx - 10, cy + rh + 90], fill=(120, 110, 110, 200), width=3)
    draw.polygon([(cx - 8, cy + rh - 4), (cx + 8, cy + rh - 4), (cx, cy + rh + 14)], fill=color)
    draw.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=color, outline=_darken(color), width=4)
    draw.ellipse([cx - rw*0.4, cy - rh*0.55, cx - rw*0.05, cy - rh*0.15], fill=(255, 255, 255, 120))


def _darken(c):
    return tuple(max(0, int(v*0.75)) for v in c)


def make_background(t, seed=0):
    img = _BASE_SKY.copy()
    d = ImageDraw.Draw(img, "RGBA")
    _draw_sun(d, W*0.78, H*0.14, 95)

    for (sx, sy, r) in STARS:
        tw = 0.5 + 0.5 * math.sin(2*math.pi*(0.5*t) + sx*0.01)
        a = int(120 + 120 * tw)
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(*STAR_COLOR, a))

    drift = (t * 14) % (W + 400) - 200
    for (fx, fy, sp) in CLOUDS:
        cx = (fx * W + drift * sp) % (W + 400) - 200
        _draw_cloud(d, cx, fy * H, 1.0)

    for (fx, fy, idx) in BALLOONS:
        _draw_balloon(d, fx * W, fy * H, BALLOON_COLORS[idx % len(BALLOON_COLORS)], t, idx)

    grass_h = H * 0.10
    d.rectangle([0, H - grass_h, W, H], fill=(178, 224, 158, 255))
    d.ellipse([-40, H - grass_h - 18, W*0.35, H - grass_h + 40], fill=(190, 232, 172, 255))
    d.ellipse([W*0.5, H - grass_h - 24, W*1.1, H - grass_h + 40], fill=(190, 232, 172, 255))

    return img
