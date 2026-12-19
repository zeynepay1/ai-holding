"""Emu Savaşı v2: 30 sn dilsiz Short üretici (katmanlı çizim, easing, parallax).
Kullanım: python uret.py ses | onizleme | video | hepsi
"""
import math
import random
import struct
import subprocess
import sys
import wave
from array import array
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 30.0
NF = int(DUR * FPS)
DIR = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_TEXT = ImageFont.truetype(FONT, 74)
F_SMALL = ImageFont.truetype(FONT, 40)
HZ = 1120  # ufuk çizgisi

# ---------------------------------------------------------------- palet
PAL = {
    "ink": (40, 33, 42),
    "sky_top": (96, 176, 236), "sky_bot": (198, 230, 250),
    "dusk_top": (120, 110, 190), "dusk_bot": (252, 186, 130),
    "night_top": (18, 22, 58), "night_bot": (58, 64, 120),
    "night_tint": (24, 30, 80),
    "cloud": (255, 255, 255), "cloud_ol": (196, 220, 240), "rain": (150, 160, 180),
    "hill_far": (156, 196, 178), "hill_mid": (124, 176, 98), "tree": (90, 140, 80), "trunk": (120, 90, 60),
    "field": (240, 198, 90), "field_d": (216, 168, 62), "field_l": (250, 216, 128),
    "wheat": (230, 180, 70), "shadow": (206, 160, 64), "dust": (238, 220, 176),
    "emu": (112, 88, 68), "emu_d": (80, 62, 48), "neck": (124, 146, 176), "beak": (96, 84, 74),
    "leg": (150, 140, 128), "leg_d": (120, 110, 100),
    "khaki": (180, 154, 100), "khaki_d": (140, 118, 74), "skin": (242, 198, 160), "boot": (84, 66, 50),
    "helmet": (104, 118, 74), "helmet_d": (78, 90, 56), "binoc": (64, 64, 74), "lens": (170, 210, 235),
    "truck": (98, 146, 88), "truck_d": (68, 104, 60), "window": (196, 228, 242),
    "tire": (52, 50, 56), "hub": (206, 204, 192), "light": (255, 226, 110),
    "sun": (255, 214, 84), "moon": (244, 242, 222), "star": (255, 255, 230),
    "white": (255, 255, 255), "text_bg": (255, 250, 236), "accent": (240, 92, 70), "spark": (255, 246, 170),
}
P_ = PAL
INK = PAL["ink"]


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, x):
    return a + (b - a) * x


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def e_io(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def e_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def e_in(x):
    x = clamp(x)
    return x ** 3


def e_back(x, k=1.70158):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def e_bounce(x):
    x = clamp(x)
    n, d = 7.5625, 2.75
    if x < 1 / d:
        return n * x * x
    if x < 2 / d:
        x -= 1.5 / d
        return n * x * x + 0.75
    if x < 2.5 / d:
        x -= 2.25 / d
        return n * x * x + 0.9375
    x -= 2.625 / d
    return n * x * x + 0.984375


def wob(t, t0, amp=0.2, freq=4.0, decay=6.0):
    """Çarpma sonrası sönümlü sıkışma (+) / uzama (-)."""
    if t < t0:
        return 0.0
    x = t - t0
    return amp * math.exp(-decay * x) * math.cos(2 * math.pi * freq * x)


def hop(t, t0, dur, h):
    """Zıplama: (yükseklik, squash)."""
    p = seg(t, t0, t0 + dur)
    air = 0 < p < 1
    up = h * math.sin(math.pi * p) if air else 0.0
    sq = -0.16 * math.sin(math.pi * p) if air else 0.0
    return up, sq + wob(t, t0 + dur, 0.2, 3.5, 7)


def peckv(t, ph):
    return e_io(clamp(math.sin(2 * math.pi * (t * 0.8 + ph)) * 1.5 - 0.3))


# ---------------------------------------------------------------- çizim yardımcıları
def OL(s):
    return max(3, int(round(6 * s)))


def circ(d, p, r, fill, outline=None, width=0):
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill, outline=outline, width=width)


def bx(a, b):
    return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]


def thick(d, pts, w, col, ol):
    w = max(2, int(w))
    d.line(pts, fill=INK, width=w + 2 * ol, joint="curve")
    for p in (pts[0], pts[-1]):
        circ(d, p, w / 2 + ol, INK)
    d.line(pts, fill=col, width=w, joint="curve")
    for p in pts:
        circ(d, p, w / 2 - 0.5, col)


def bezier(p0, p1, p2, n=12):
    out = []
    for i in range(n + 1):
        u = i / n
        out.append(((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                    (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]))
    return out


def helmet(d, cx, cy, s):
    ol = OL(s)
    d.pieslice([cx - 46 * s, cy - 50 * s, cx + 46 * s, cy + 44 * s], 180, 360,
               fill=P_["helmet"], outline=INK, width=ol)
    d.ellipse([cx - 70 * s, cy - 11 * s, cx + 70 * s, cy + 11 * s],
              fill=P_["helmet_d"], outline=INK, width=ol)


def exclaim(d, x, y, sc):
    if sc <= 0.02:
        return
    ol = max(3, int(6 * sc))
    d.rounded_rectangle([x - 18 * sc, y - 120 * sc, x + 18 * sc, y - 30 * sc], radius=16 * sc,
                        fill=P_["accent"], outline=INK, width=ol)
    circ(d, (x, y), 19 * sc, P_["accent"], INK, ol)


def sparkle(d, x, y, sc):
    if sc <= 0.02:
        return
    r1, r2 = 60 * sc, 14 * sc
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        r = r1 if i % 2 == 0 else r2
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    d.polygon(pts, fill=P_["spark"], outline=INK, width=max(2, int(4 * sc)))


def shadow(d, x, gy, rx, ry):
    d.ellipse([x - rx, gy - ry, x + rx, gy + ry], fill=P_["shadow"])


# ---------------------------------------------------------------- karakterler
def emu_head(d, hx, hy, s, f, look=(1.0, 0.0), blink=False, has_helmet=False):
    ol = OL(s)
    if not has_helmet:
        for k in range(3):
            thick(d, [(hx + f * (-14 + k * 11) * s, hy - 24 * s), (hx + f * (-24 + k * 13) * s, hy - 50 * s)],
                  6 * s, P_["emu_d"], max(2, ol // 2))
    d.polygon([(hx + f * 26 * s, hy - 10 * s), (hx + f * 80 * s, hy + 6 * s), (hx + f * 26 * s, hy + 18 * s)],
              fill=P_["beak"], outline=INK, width=ol)
    d.ellipse([hx - 40 * s, hy - 32 * s, hx + 40 * s, hy + 30 * s], fill=P_["neck"], outline=INK, width=ol)
    ex, ey = hx + f * 12 * s, hy - 6 * s
    circ(d, (ex, ey), 16 * s, P_["white"], INK, max(2, ol // 2))
    if blink:
        d.line([(ex - 13 * s, ey), (ex + 13 * s, ey)], fill=INK, width=max(3, ol))
    else:
        px, py = ex + look[0] * f * 6 * s, ey + look[1] * 6 * s
        circ(d, (px, py), 8 * s, INK)
        circ(d, (px - 3 * s, py - 3 * s), 2.6 * s, P_["white"])
    if has_helmet:
        helmet(d, hx - f * 2 * s, hy - 22 * s, s * 0.95)


def emu(d, x, y, s=1.0, f=1, run=None, peck=0.0, alert=0.0, sq=0.0, has_helmet=False,
        look=(1.0, 0.0), blink=False, gy=None):
    ol = OL(s)
    gy = y if gy is None else gy
    shadow(d, x, gy, 112 * s * (1 - clamp((gy - y) / 500) * 0.4), 15 * s)
    sx, sy = 1 + sq * 0.5, 1 - sq * 0.5

    def P(dx, dy):
        return (x + f * dx * s * sx, y - dy * s * sy)

    for k in (0, 1):
        if run is not None:
            a = math.sin(run + k * math.pi)
            lift = max(0.0, math.cos(run + k * math.pi)) * 45
        else:
            a, lift = (-0.18 if k == 0 else 0.18), 0
        hdx, fdx = -10 + k * 20, a * 75
        hip, foot = P(hdx, 190), P(fdx, lift + 6)
        knee = P((hdx + fdx) / 2 - 30, (190 + lift) / 2 + 6)
        col = P_["leg_d"] if k == 0 else P_["leg"]
        thick(d, [hip, knee, foot], 13 * s, col, ol)
        thick(d, [foot, P(fdx + 30, lift + 4)], 9 * s, col, ol)
    circ(d, P(-112, 262), 44 * s, P_["emu_d"], INK, ol)
    d.ellipse(bx(P(-122, 322), P(122, 165)), fill=P_["emu"], outline=INK, width=ol)
    for i in range(3):
        cx, cy = P(-60 + i * 40, 250 - (i % 2) * 20)
        d.arc([cx - 22 * s, cy - 14 * s, cx + 22 * s, cy + 14 * s], 20, 160, fill=P_["emu_d"], width=max(2, ol // 2))
    d.ellipse(bx(P(-58, 292), P(54, 212)), fill=P_["emu_d"], outline=INK, width=max(2, ol // 2))
    # boyun + kafa
    nd, ny = lerp(135, 215, peck), lerp(480, 55, peck)
    nd, ny = lerp(nd, 118, alert), lerp(ny, 540, alert)
    base = P(88, 282)
    ctrl = P(88 + (nd - 88) * 0.15 + 26, (282 + ny) / 2 + 20)
    hpos = P(nd, ny)
    thick(d, bezier(base, ctrl, hpos), 34 * s, P_["neck"], ol)
    emu_head(d, hpos[0], hpos[1], s, f, look, blink, has_helmet)


def soldier(d, x, y, s=1.0, f=1, walk=None, slump=0.0, binoc=0.0, sq=0.0, helmet_on=True, gy=None):
    ol = OL(s)
    gy = y if gy is None else gy
    shadow(d, x, gy, 70 * s, 12 * s)
    sx, sy = 1 + sq * 0.5, 1 - sq * 0.5
    sl = slump

    def P(dx, dy):
        return (x + f * dx * s * sx, y - dy * s * sy)

    sw0 = 0.0
    for k in (0, 1):
        sw = math.sin(walk + k * math.pi) * 26 if walk is not None else 0.0
        lift = max(0.0, math.cos(walk + k * math.pi)) * 14 if walk is not None else 0.0
        if k == 1:
            sw0 = sw
        hdx = -14 + k * 28
        thick(d, [P(hdx, 150), P(hdx + sw, lift + 16)], 30 * s, P_["khaki_d"], ol)
        d.ellipse(bx(P(hdx + sw - 20, lift + 26), P(hdx + sw + 32, lift)), fill=P_["boot"], outline=INK, width=ol)
    hy = 395 - sl * 45
    hdx = 6 + sl * 16
    bpos = P(lerp(40, 74 + sl * 16, e_out(binoc)), lerp(220, hy + 4, e_out(binoc)))
    # arka kol
    bh = P(-34 - sw0 * 0.5, 172 - sl * 20) if binoc < 0.01 else (
        lerp(P(-34, 172)[0], bpos[0] - f * 8 * s, binoc), lerp(P(-34, 172)[1], bpos[1] + 8 * s, binoc))
    thick(d, [P(-26, 300 - sl * 28), bh], 22 * s, P_["khaki_d"], ol)
    d.rounded_rectangle(bx(P(-50, 338 - sl * 28), P(50, 140)), radius=26 * s, fill=P_["khaki"], outline=INK, width=ol)
    d.line([P(-48, 178), P(48, 178)], fill=P_["khaki_d"], width=max(3, int(10 * s)))
    circ(d, P(12, 262 - sl * 20), 5 * s, INK)
    hc = P(hdx, hy)
    circ(d, hc, 52 * s, P_["skin"], INK, ol)
    circ(d, P(hdx - 22, hy - 4), 12 * s, P_["skin"], INK, max(2, ol // 2))
    if binoc < 0.6:
        circ(d, P(hdx + 26, hy + 10), 6.5 * s, INK)
    circ(d, P(hdx + 50, hy - 6), 12 * s, P_["skin"], INK, max(2, ol // 2))
    d.line([P(hdx + 28, hy - 22), P(hdx + 50, hy - 24)], fill=P_["boot"], width=max(3, int(9 * s)))
    if sl > 0.3:
        mx, my = P(hdx + 34, hy - 36)
        d.arc([mx - 12 * s, my, mx + 12 * s, my + 16 * s], 200, 340, fill=INK, width=max(2, int(4 * s)))
    if helmet_on:
        helmet(d, hc[0] - f * 2 * s, hc[1] - 28 * s, s)
    if binoc > 0.05:
        b0, b1 = bpos
        d.rounded_rectangle([b0 - 30 * s, b1 - 20 * s, b0 + 30 * s, b1 + 20 * s], radius=10 * s,
                            fill=P_["binoc"], outline=INK, width=ol)
        circ(d, (b0 + f * 30 * s, b1), 15 * s, P_["lens"], INK, max(2, ol // 2))
    fh = P(36 - sw0 * 0.6, 170 - sl * 20)
    if binoc > 0.01:
        fh = (lerp(fh[0], bpos[0] - f * 10 * s, binoc), lerp(fh[1], bpos[1] + 14 * s, binoc))
    thick(d, [P(18, 304 - sl * 28), fh], 24 * s, P_["khaki"], ol)
    circ(d, fh, 14 * s, P_["skin"], INK, max(2, ol // 2))


def truck(d, x, y, s=1.0, f=1, wheel=0.0, sq=0.0, crew=0, crew_binoc=False, bounce=0.0, t=0.0):
    ol = OL(s)
    shadow(d, x + f * 10 * s, y, 300 * s * (1 - clamp(bounce / 300) * 0.3), 20 * s)
    yb = y - bounce
    sx, sy = 1 + sq * 0.3, 1 - sq * 0.4

    def P(dx, dy):
        return (x + f * dx * s * sx, yb - 58 * s - dy * s * sy)

    for i in range(crew):
        dx = -230 + i * 95
        bob = 6 * math.sin(t * 9 + i * 1.7)
        hc = P(dx, 175 + bob)
        circ(d, hc, 42 * s, P_["skin"], INK, ol)
        circ(d, (hc[0] + f * 36 * s, hc[1] + 4 * s), 10 * s, P_["skin"], INK, max(2, ol // 2))
        if crew_binoc and i == crew - 1:
            d.rounded_rectangle([hc[0] + f * 10 * s - 26 * s, hc[1] - 16 * s, hc[0] + f * 10 * s + 26 * s,
                                 hc[1] + 16 * s], radius=8 * s, fill=P_["binoc"], outline=INK, width=ol)
        else:
            circ(d, (hc[0] + f * 20 * s, hc[1] - 4 * s), 5.5 * s, INK)
        helmet(d, hc[0], hc[1] - 22 * s, s * 0.85)
    d.rounded_rectangle(bx(P(-280, 140), P(40, 6)), radius=12 * s, fill=P_["truck"], outline=INK, width=ol)
    for i in range(3):
        d.line([P(-262, 100 - i * 36), P(22, 100 - i * 36)], fill=P_["truck_d"], width=max(2, int(5 * s)))
    d.rounded_rectangle(bx(P(30, 250), P(205, 6)), radius=22 * s, fill=P_["truck"], outline=INK, width=ol)
    d.rounded_rectangle(bx(P(110, 225), P(188, 140)), radius=10 * s, fill=P_["window"], outline=INK, width=ol)
    d.rounded_rectangle(bx(P(195, 150), P(300, 6)), radius=16 * s, fill=P_["truck"], outline=INK, width=ol)
    circ(d, P(286, 112), 15 * s, P_["light"], INK, max(2, ol // 2))
    d.rounded_rectangle(bx(P(-290, 20), P(312, -4)), radius=8 * s, fill=P_["truck_d"], outline=INK, width=ol)
    for dx in (-170, 180):
        c = (x + f * dx * s, yb - 58 * s)
        circ(d, c, 58 * s, P_["tire"], INK, ol)
        circ(d, c, 26 * s, P_["hub"], INK, max(2, ol // 2))
        for k in range(3):
            a = -f * wheel + k * 2 * math.pi / 3
            d.line([c, (c[0] + 24 * s * math.cos(a), c[1] + 24 * s * math.sin(a))], fill=INK, width=max(2, int(5 * s)))


def cloud(d, x, y, s, col=None, ol_col=None):
    col = col or P_["cloud"]
    ol_col = ol_col or P_["cloud_ol"]
    parts = [(-90, 10, 55), (-30, -25, 70), (45, -10, 62), (100, 15, 45), (0, 20, 60)]
    for dx, dy, r in parts:
        circ(d, (x + dx * s, y + dy * s), r * s + 5, ol_col)
    for dx, dy, r in parts:
        circ(d, (x + dx * s, y + dy * s), r * s, col)


# ---------------------------------------------------------------- arka plan katmanları
def gradient(top, bot, h):
    img = Image.new("RGB", (W, h))
    d = ImageDraw.Draw(img)
    for yy in range(h):
        u = yy / (h - 1)
        d.line([(0, yy), (W, yy)], fill=tuple(int(lerp(top[i], bot[i], u)) for i in range(3)))
    return img


def tile_x(x):
    return (x - W, x, x + W, x + 2 * W)


def build_layers():
    L = {}
    L["sky_day"] = gradient(P_["sky_top"], P_["sky_bot"], HZ)
    L["sky_dusk"] = gradient(P_["dusk_top"], P_["dusk_bot"], HZ)
    night = gradient(P_["night_top"], P_["night_bot"], HZ)
    d = ImageDraw.Draw(night)
    rnd = random.Random(5)
    for _ in range(70):
        sx_, sy_, r = rnd.uniform(0, W), rnd.uniform(40, 900), rnd.uniform(2, 5)
        circ(d, (sx_, sy_), r, P_["star"])
    L["sky_night"] = night

    cl = Image.new("RGBA", (2 * W, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(cl)
    for cx, cy, s in ((180, 120, 1.0), (700, 300, 0.8), (980, 90, 0.6), (420, 460, 0.55)):
        for xx in tile_x(cx):
            cloud(d, xx, cy, s)
    L["clouds"] = (cl, 80)

    y0 = 860
    far = Image.new("RGBA", (2 * W, HZ - y0 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(far)
    pts = [(xx, 150 + 40 * math.sin(2 * math.pi * 2 * xx / W) + 26 * math.sin(2 * math.pi * 3 * xx / W + 1))
           for xx in range(0, 2 * W + 11, 10)]
    d.polygon(pts + [(2 * W, far.height), (0, far.height)], fill=P_["hill_far"])
    d.line(pts, fill=INK, width=4)
    L["far"] = (far, y0)

    y0 = 960
    mid = Image.new("RGBA", (2 * W, HZ - y0 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(mid)
    def my(xx):
        return 110 + 26 * math.sin(2 * math.pi * 3 * xx / W + 2) + 12 * math.sin(2 * math.pi * 5 * xx / W)
    for tx in (120, 430, 880):
        for xx in tile_x(tx):
            ty = my(xx % W)
            d.rectangle([xx - 7, ty - 60, xx + 7, ty + 5], fill=P_["trunk"], outline=INK, width=3)
            for dx, dy, r in ((-22, -70, 30), (20, -78, 32), (0, -100, 34)):
                circ(d, (xx + dx, ty + dy), r, P_["tree"], INK, 3)
            for dx, dy, r in ((-22, -70, 27), (20, -78, 29), (0, -100, 31)):
                circ(d, (xx + dx, ty + dy), r, P_["tree"])
    pts = [(xx, my(xx)) for xx in range(0, 2 * W + 11, 10)]
    d.polygon(pts + [(2 * W, mid.height), (0, mid.height)], fill=P_["hill_mid"])
    d.line(pts, fill=INK, width=4)
    L["mid"] = (mid, y0)

    fh = H - HZ
    field = Image.new("RGB", (2 * W, fh), P_["field"])
    d = ImageDraw.Draw(field)
    d.rectangle([0, 0, 2 * W, 26], fill=P_["field_l"])
    d.line([(0, 0), (2 * W, 0)], fill=INK, width=4)
    for i in range(1, 14):
        yy = (i / 14) ** 1.7 * fh
        d.line([(0, yy), (2 * W, yy)], fill=P_["field_d"], width=int(2 + i * 0.5))
    rnd = random.Random(9)
    for _ in range(140):
        tx, ty = rnd.uniform(0, W), rnd.uniform(20, fh - 20)
        sc = 0.4 + 1.4 * ty / fh
        for xx in tile_x(tx):
            for a in (-0.5, 0, 0.5):
                d.line([(xx, ty), (xx + math.sin(a) * 22 * sc, ty - math.cos(a) * 26 * sc)],
                       fill=P_["field_d"], width=max(2, int(3 * sc)))
    L["field"] = (field, HZ)

    fg = Image.new("RGBA", (2 * W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    rnd = random.Random(3)
    for _ in range(26):
        tx, hgt = rnd.uniform(0, W), rnd.uniform(110, 230)
        lean = rnd.uniform(-25, 25)
        for xx in tile_x(tx):
            top = (xx + lean, 260 - hgt)
            d.line([(xx, 262), top], fill=INK, width=9)
            d.line([(xx, 262), top], fill=P_["wheat"], width=5)
            d.ellipse([top[0] - 13, top[1] - 34, top[0] + 13, top[1] + 8], fill=P_["wheat"], outline=INK, width=4)
    L["fg"] = (fg, H - 260)
    return L


LAYERS = build_layers()
NIGHT_SOLID = Image.new("RGB", (W, H), P_["night_tint"])


def put(img, key, camx, factor, extra=0.0):
    layer, y0 = LAYERS[key]
    off = int((camx * factor + extra) % W)
    piece = layer.crop((off, 0, off + W, layer.height))
    if piece.mode == "RGBA":
        img.paste(piece, (0, y0), piece)
    else:
        img.paste(piece, (0, y0))


def compose(camx, sky=None, t=0.0):
    img = Image.new("RGB", (W, H))
    img.paste(sky if sky is not None else LAYERS["sky_day"], (0, 0))
    put(img, "clouds", camx, 0.05, t * 18)
    put(img, "far", camx, 0.15)
    put(img, "mid", camx, 0.4)
    put(img, "field", camx, 1.0)
    return img


def fg(img, camx):
    put(img, "fg", camx, 1.5)


def dust(d, x, y, age, r0=18, r1=70):
    if 0 <= age < 1:
        r = lerp(r0, r1, e_out(age)) * (1 - age * 0.6)
        circ(d, (x, y - r * 0.6), r, P_["dust"], P_["field_d"], 3)


# ---------------------------------------------------------------- sahneler
CAM0 = (1.0, W / 2, H / 2, 0.0)


def depth_s(wy):
    return 0.42 + (wy - 1300) / 480 * 0.55


def s_hook(t):
    img = compose(0, t=t)
    d = ImageDraw.Draw(img)
    for k, x in enumerate((170, 340, 510)):
        tt = t - k * 0.06
        up, sq = hop(tt, 2.0, 0.34, 40)
        b = 1 - 0.85 * e_out(seg(tt, 1.85, 2.05))
        soldier(d, x, 1660 - up, 1.0, 1, binoc=b, sq=sq, gy=1660)
    p = seg(t, 0.55, 1.45)
    hx = lerp(W + 300, 800, e_back(p, 2.4))
    hy = 1070 + 12 * math.sin(t * 3.0)
    s = 3.1
    thick(d, bezier((W + 260, 1960), (W - 60, 1420), (hx + 40, hy + 60)), 34 * s, P_["neck"], OL(s))
    emu_head(d, hx, hy, s, -1, look=(1.0, 0.35), blink=1.62 < t < 1.74)
    exclaim(d, 340, 1010, 1.3 * e_back(seg(t, 2.1, 2.35), 3))
    fg(img, 0)
    zoom = 1 + 0.05 * e_io(seg(t, 0, 2.0)) + 0.07 * e_back(seg(t, 2.12, 2.45))
    shake = 16 * math.exp(-7 * (t - 2.15)) if t > 2.15 else 0.0
    return img, (zoom, 520, 1300, shake)


EMUS2 = [(130, 1340, 0.0), (330, 1340, 0.35), (530, 1340, 0.7), (730, 1340, 0.15), (930, 1340, 0.55)]


def s_tarla(t):
    lt = t - 3
    camx = 50 * e_io(lt / 4)
    img = compose(camx, t=t)
    d = ImageDraw.Draw(img)
    for wx, wy, ph in EMUS2:
        pk = peckv(lt, ph)
        emu(d, wx - camx, wy, 0.43, 1, peck=pk, sq=0.06 * pk)
    fg(img, camx)
    return img, CAM0


def s_kamyon(t):
    lt = t - 7
    camx = 50
    img = compose(camx, t=t)
    d = ImageDraw.Draw(img)
    p = seg(lt, 0, 1.5)
    tx = lerp(-480, 290, e_out(p))
    bounce = 7 * abs(math.sin(lt * 17)) * (1 - p)
    tsq = wob(lt, 1.5, 0.14, 3, 5)
    jumpers = []
    for k in range(3):
        tj = 2.0 + 0.4 * k
        if lt < tj:
            continue
        jp = seg(lt, tj, tj + 0.6)
        x0 = tx + (-230 + 95 * (2 - k))
        ex, ey = 1000 - 150 * k, 1690
        x = lerp(x0, ex, e_io(seg(jp, 0.3, 1.0)))
        y = lerp(1762, ey, jp) - 380 * math.sin(math.pi * jp)
        sq = (-0.18 * math.sin(math.pi * jp) if jp < 1 else 0) + wob(lt, tj + 0.6, 0.24, 3.5, 7)
        jumpers.append((jp < 0.35, dict(x=x, y=y, s=1.0, f=1, sq=sq, gy=ey)))
    for behind, kw in jumpers:
        if behind:
            # kasadan doğrulurken: kasa tabanının altı kırpılır (bacaklar kamyonun altından görünmesin)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            soldier(ImageDraw.Draw(lay), **kw)
            cut = int(1600 - bounce - 64)
            part = lay.crop((0, 0, W, cut))
            img.paste(part, (0, 0), part)
    truck(d, tx, 1600, 1.0, 1, wheel=tx / 58, sq=tsq, crew=3 - len(jumpers), bounce=bounce, t=lt)
    for behind, kw in jumpers:
        if not behind:
            soldier(d, **kw)
    fg(img, camx)
    shake = 8 * math.exp(-8 * (lt - 1.5)) if lt > 1.5 else 0.0
    return img, (1.0, W / 2, H / 2, shake)


# (x, y, başlangıç yönü, kaçış yönü x, kaçış yönü y)
EMUS4 = [(180, 1250, -1, -1, 0), (380, 1250, -1, -1, 0), (580, 1250, -1, 0, -1),
         (780, 1250, -1, 1, 0), (980, 1250, -1, 1, 0)]


def s_durbun(t):
    lt = t - 11
    camx = 50
    img = compose(camx, t=t)
    d = ImageDraw.Draw(img)
    s0 = 0.36
    for i, (ex, ey, f, vx, vy) in enumerate(EMUS4):
        if lt > 1.9:
            dust(d, ex, ey, (lt - 1.9 - i * 0.04) / 0.8, 10, 40)
    heads = []
    for i, (ex, ey, f, vx, vy) in enumerate(EMUS4):
        td = 1.9 + i * 0.05
        rp = seg(lt, td, td + 1.4)
        back = -18 * math.sin(math.pi * seg(lt, td - 0.25, td))
        dist = 1500 * e_in(rp) + back
        x = ex + vx * dist
        y = ey + vy * dist * 0.1
        s = s0 * (1 - 0.6 * e_in(rp)) if vy < 0 else s0
        face = (vx if vx != 0 else f) if lt > td - 0.25 else f
        up, sq = hop(lt, 1.4 + i * 0.03, 0.3, 24)
        running = lt > td
        emu(d, x, y - up, s, face, gy=y, run=(lt * 24 + i) if running else None,
            peck=0.0 if lt > 1.4 else peckv(lt, i * 0.3),
            alert=e_back(seg(lt, 1.4, 1.6)) if not running else 0.3,
            sq=(-0.16 if running else sq))
        heads.append((ex, ey, f))
    for k, sx_ in enumerate((130, 300, 470)):
        b = e_back(seg(lt, 0.25 + k * 0.12, 0.65 + k * 0.12))
        up, sq = hop(lt, 1.95 + k * 0.06, 0.25, 22)
        soldier(d, sx_, 1720 - up, 0.95, 1, binoc=b, sq=sq, gy=1720)
    for i, (ex, ey, f) in enumerate(heads):
        sc = 0.6 * e_back(seg(lt, 1.4 + i * 0.03, 1.6 + i * 0.03), 3) * (1 - seg(lt, 1.85, 1.95))
        exclaim(d, ex + f * 118 * s0, ey - 640 * s0 - 20, sc)
    fg(img, camx)
    zoom = 1 + 0.08 * e_io(seg(lt, 0, 1.2)) - 0.08 * e_io(seg(lt, 1.9, 2.6))
    shake = 12 * math.exp(-6 * (lt - 1.9)) if lt > 1.9 else 0.0
    return img, (zoom, 540, 1480, shake)


def s_kovala(t):
    lt = t - 15
    v = 1500

    def cx(tt):
        return 50 + v * (tt - (1 - math.exp(-3 * tt)) / 3)
    camx = cx(lt)
    img = compose(camx, t=t)
    d = ImageDraw.Draw(img)
    for i in range(5):
        yy = 300 + i * 150
        xx = (W - (lt * 2600 + i * 410) % (W + 600)) + 300
        d.line([(xx, yy), (xx + 220, yy)], fill=P_["white"], width=6)
    tsx = 230 + 20 * math.sin(lt * 2)
    for k in range(8):
        ts = math.floor(lt / 0.13) * 0.13 - k * 0.13
        if ts < 0:
            continue
        wx = cx(ts) + 230 + 20 * math.sin(ts * 2) - 220
        dust(d, wx - camx, 1690, (lt - ts) / 0.9, 14, 50)
    drift = 30 * math.sin(lt * 1.3)
    for i in range(5):
        ex, ph = 145 + 195 * i, i * 1.1
        run = lt * 24 + ph
        bob = abs(math.sin(run)) * 18
        lookback = i == 2 and 1.2 < lt < 2.8
        emu(d, ex + drift, 1380 - bob, 0.48, 1, run=run, sq=-0.1, gy=1380, alert=0.2,
            look=(-1.0, 0.0) if lookback else (1.0, 0.0), blink=lookback and 2.0 < lt < 2.1)
    bounce = abs(math.sin(lt * 6.5)) * 55
    sq = 0.16 * (1 - min(1.0, bounce / 14))
    truck(d, tsx, 1740, 0.7, 1, wheel=camx / 41, sq=sq, crew=3, crew_binoc=True, bounce=bounce, t=lt)
    fg(img, camx)
    shake = 5 + 3 * math.sin(lt * 20)
    return img, (1.04, W / 2, 1400, shake)


def s_gece(t):
    lt = t - 19
    fr = (lt / 2.0 + 0.25) % 1.0
    n = 0.5 + 0.5 * math.sin(2 * math.pi * (fr - 0.5))
    sky = Image.blend(LAYERS["sky_day"], LAYERS["sky_night"], n)
    sd = ImageDraw.Draw(sky)
    a = math.pi * (fr * 2 % 1.0)
    px, py = 540 - 430 * math.cos(a), 1000 - 680 * math.sin(a)
    if fr < 0.5:
        circ(sd, (px, py), 78, P_["sun"], INK, 5)
    else:
        circ(sd, (px, py), 64, P_["moon"], INK, 5)
        circ(sd, (px + 30, py - 18), 52, sky.getpixel((min(W - 1, int(px + 30)), max(0, int(py - 18 - 52 - 8)))))
    img = compose(0, sky=sky, t=t)
    d = ImageDraw.Draw(img)
    w = 2 * math.pi / 1.6
    ph = w * lt
    gx = 540 + 240 * math.sin(ph + 0.9)
    gf = 1 if math.cos(ph + 0.9) >= 0 else -1
    for i in range(5):
        emu(d, gx + (i - 2) * 105, 1290, 0.26, gf, run=lt * 22 + i, sq=-0.08, alert=0.2)
    tx = 540 + 330 * math.sin(ph)
    tf = 1 if math.cos(ph) >= 0 else -1
    truck(d, tx, 1520, 0.45, tf, wheel=lt * 12, bounce=abs(math.sin(lt * 10)) * 10, crew=3, t=lt)
    fg(img, 0)
    if n > 0.01:
        img = Image.blend(img, NIGHT_SOLID, 0.45 * n)
    return img, CAM0


def s_geri(t):
    lt = t - 23
    camx = 300 - 140 * e_io(lt / 3.5)
    sky = Image.blend(LAYERS["sky_day"], LAYERS["sky_dusk"], 0.55 * seg(lt, 0, 3.5))
    img = compose(camx, sky=sky, t=t)
    d = ImageDraw.Draw(img)
    truck(d, -60 - camx, 1600, 1.0, -1, crew=0)
    if lt > 1.5:
        hp = seg(lt, 1.5, 2.4)
        sx3 = 1060 - 100 * 1.5
        hx0, hy0 = sx3 - 23, 1706 - 1.05 * 350 - 29
        helmet(d, hx0 + 90 * e_out(hp) - camx, lerp(hy0, 1708, e_bounce(hp)), 1.0)
    walkers = []
    for k in range(3):
        wx = 700 + 180 * k - 100 * lt
        walkers.append(wx)
        soldier(d, wx - camx, 1690 + 8 * k, 1.05, -1, walk=lt * 6 + k, slump=1.0,
                helmet_on=not (k == 2 and lt > 1.5))
    cxw = sum(walkers) / 3 - camx
    cy = 1000 + 10 * math.sin(lt * 3)
    cloud(d, cxw, cy, 0.7, P_["rain"], P_["ink"])
    for i in range(5):
        dx = -70 + i * 35
        yy = cy + 50 + ((lt * 500 + i * 37) % 110)
        d.line([(cxw + dx, yy), (cxw + dx - 5, yy + 22)], fill=P_["lens"], width=6)
    fg(img, camx)
    return img, CAM0


def s_son(t):
    lt = t - 26.5
    camx = 300
    sky = Image.blend(LAYERS["sky_day"], LAYERS["sky_dusk"], 0.55)
    img = compose(camx, sky=sky, t=t)
    d = ImageDraw.Draw(img)
    for i, (sx_, f) in enumerate(((110, 1), (240, 1), (370, 1), (920, -1))):
        emu(d, sx_, 1180, 0.26, f, peck=peckv(lt, i * 0.3))
    d.ellipse([120, 1600, 960, 2240], fill=P_["field_l"], outline=INK, width=6)
    up, sq = hop(lt, 2.3, 0.36, 60)
    look = (1.0, 0.0) if lt < 1.6 else (lerp(1.0, -0.2, e_io(seg(lt, 1.6, 1.9))), 0.45 * e_io(seg(lt, 1.6, 1.9)))
    emu(d, 470, 1660 - up, 1.45, 1, has_helmet=True, look=look, blink=1.25 < lt < 1.37, sq=sq, gy=1660,
        alert=0.15)
    sparkle(d, 530, 820 - up, 0.85 * e_back(seg(lt, 2.6, 2.85), 3) * (1 - seg(lt, 3.1, 3.4)))
    fg(img, camx)
    zoom = 1 + 0.12 * e_io(seg(lt, 0.5, 2.2))
    return img, (zoom, 600, 1050, 0.0)


SCENES = [(0.0, 3.0, s_hook), (3.0, 7.0, s_tarla), (7.0, 11.0, s_kamyon), (11.0, 15.0, s_durbun),
          (15.0, 19.0, s_kovala), (19.0, 23.0, s_gece), (23.0, 26.5, s_geri), (26.5, 30.0, s_son)]
# Geçişler: crossfade yok. wipe = sağdan kaydırma, dip = tek renge kısa geçiş, cut = sert kesme
TRANS = {3.0: ("wipe", None), 7.0: ("dip", P_["text_bg"]), 11.0: ("cut", None), 15.0: ("wipe", None),
         19.0: ("dip", P_["night_top"]), 23.0: ("dip", P_["text_bg"]), 26.5: ("wipe", None)}
TW = 0.2

TEXTS = [
    (0.3, 6.8, "1932. Avustralya, emulara “savaş” açtı.", "big"),
    (3.3, 6.8, "Batı Avustralya", "small"),
    (7.4, 10.9, "Askerler kamyonla geldi.", "big"),
    (12.6, 14.9, "Emular dağıldı.", "big"),
    (19.3, 22.9, "Uzun bir kovalamaca.", "big"),
    (23.3, 26.4, "Askerler geri çekildi.", "big"),
    (27.0, 31.0, "Emular kazandı.", "big"),
]


# ---------------------------------------------------------------- kamera, yazı
def camera(img, cam, t):
    zoom, ax, ay, shake = cam
    if zoom <= 1.0001 and shake <= 0.01:
        return img
    if shake > 0.01:
        zoom = max(zoom, 1 + 2.5 * shake / W)
    w, h = W / zoom, H / zoom
    l, tp = ax - ax / zoom, ay - ay / zoom
    l += shake * math.sin(t * 71.3) * 0.9
    tp += shake * math.sin(t * 53.7 + 1.3) * 0.9
    l, tp = clamp(l, 0, W - w), clamp(tp, 0, H - h)
    return img.resize((W, H), Image.BILINEAR, box=(l, tp, l + w, tp + h))


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if font.getlength(trial) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


_TCACHE = {}


def text_img(text, kind):
    key = (text, kind)
    if key in _TCACHE:
        return _TCACHE[key]
    font = F_TEXT if kind == "big" else F_SMALL
    lines = wrap(text, font, 840)
    lh = font.size + 18
    tw = max(font.getlength(l) for l in lines)
    pad = 40 if kind == "big" else 24
    bw, bh = int(tw + 2 * pad), int(lh * len(lines) + pad * 1.2)
    im = Image.new("RGBA", (bw + 14, bh + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, bw + 10, bh + 10], radius=34, fill=INK + (255,))
    d.rounded_rectangle([2, 2, bw, bh], radius=34, fill=P_["text_bg"] + (255,), outline=INK + (255,), width=6)
    for i, l in enumerate(lines):
        d.text((bw / 2 + 1, pad * 0.6 + i * lh + lh / 2), l, font=font, fill=INK + (255,), anchor="mm")
    _TCACHE[key] = im
    return im


def overlay_text(img, t):
    for a, b, txt, kind in TEXTS:
        if not (a <= t < b):
            continue
        p = seg(t, a, a + 0.4)
        q = seg(t, b - 0.25, b)
        alpha = min(e_out(p * 1.6), 1 - q)
        if alpha <= 0:
            continue
        im = text_img(txt, kind)
        if kind == "big":
            x = (W - im.width) // 2
            y = int(470 - (1 - e_back(p, 2.2)) * 70)
        else:
            x = 60
            y = int(860 - (1 - e_back(p)) * 40)
        if alpha < 0.999:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        img.paste(im, (x, y), im)
    return img


def render_scene(i, t):
    img, cam = SCENES[i][2](t)
    return camera(img, cam, t)


def scene_index(t):
    idx = 0
    for i, (a, b, _) in enumerate(SCENES):
        if a <= t:
            idx = i
    return idx


def frame(t):
    for bnd, (kind, col) in TRANS.items():
        if kind == "cut" or abs(t - bnd) >= TW:
            continue
        old = scene_index(bnd - 0.001)
        new = old + 1
        if kind == "wipe":
            edge = int(W * (1 - e_io(seg(t, bnd - TW, bnd + TW))))
            img = render_scene(old, t)
            if edge < W:
                img.paste(render_scene(new, t).crop((edge, 0, W, H)), (edge, 0))
                ImageDraw.Draw(img).rectangle([edge - 7, 0, edge + 7, H], fill=INK)
        else:
            solid = Image.new("RGB", (W, H), col)
            if t < bnd:
                img = Image.blend(render_scene(old, t), solid, e_in(seg(t, bnd - TW, bnd)))
            else:
                img = Image.blend(render_scene(new, t), solid, 1 - e_out(seg(t, bnd, bnd + TW)))
        return overlay_text(img, t)
    return overlay_text(render_scene(scene_index(t), t), t)


def frame_bytes(i):
    return frame(i / FPS).tobytes()


# ---------------------------------------------------------------- önizleme
def onizleme():
    times = []
    for a, b, _ in SCENES:
        times += [a + 0.25 if a > 0 else 0.5, (a + b) / 2]
    for bnd in TRANS:
        times += [bnd - 0.1, bnd + 0.1]
    times.sort()
    cols, tw, th = 6, 216, 384
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    with Pool(8) as pool:
        frames = pool.map(_frame_img, times)
    fnt = ImageFont.truetype(FONT, 20)
    for k, (t, im) in enumerate(zip(times, frames)):
        x, y = (k % cols) * tw, (k // cols) * th
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 6, y + 4), f"{t:.2f}s", font=fnt, fill=(255, 0, 0))
    sheet.save(DIR / "onizleme.png")
    print("onizleme.png yazıldı")


def _frame_img(t):
    return frame(t)


# ---------------------------------------------------------------- ses
SR = 44100
NS = int(SR * DUR)


def lp(sig, fc, passes=2):
    a = 1 - math.exp(-2 * math.pi * fc / SR)
    for _ in range(passes):
        y = 0.0
        for i in range(len(sig)):
            y += a * (sig[i] - y)
            sig[i] = y
    return sig


def env(n, att, dec, rel=0.006):
    A, R = max(1, int(att * SR)), max(1, int(rel * SR))
    return [min(1.0, i / A) * math.exp(-dec * i / SR) * min(1.0, (n - i) / R) for i in range(n)]


def osc(freqs, harm):
    out, ph = [], 0.0
    for f in freqs:
        ph += 2 * math.pi * f / SR
        out.append(sum(a * math.sin(ph * k) for k, a in harm))
    return out


SOFT = ((1, 1.0), (2, 0.35), (3, 0.15))


def fx_pop(f0=520):
    n = int(0.12 * SR)
    fr = [f0 * (1 + 1.4 * (1 - math.exp(-40 * i / SR))) for i in range(n)]
    e = env(n, 0.002, 28)
    return lp([v * g for v, g in zip(osc(fr, SOFT), e)], 2600)


def fx_boing(f0=150, dur=0.75):
    n = int(dur * SR)
    fr = [f0 * (1 + 0.1 * i / n + 0.45 * math.exp(-4.5 * i / SR) * math.sin(2 * math.pi * 9 * i / SR)) for i in range(n)]
    e = env(n, 0.01, 4.0, 0.05)
    return lp([v * g for v, g in zip(osc(fr, ((1, 1.0), (2, 0.5), (3, 0.25))), e)], 1500)


def fx_hop(f0=260, f1=640):
    n = int(0.16 * SR)
    fr = [lerp(f0, f1, (i / n) ** 0.6) for i in range(n)]
    e = env(n, 0.004, 14)
    return lp([v * g for v, g in zip(osc(fr, SOFT), e)], 2200)


def fx_swoosh(dur=0.45, seed=1):
    rnd = random.Random(seed)
    n = int(dur * SR)
    out, y1, y2 = [], 0.0, 0.0
    for i in range(n):
        u = i / n
        bell = math.sin(math.pi * u) ** 2
        a = 1 - math.exp(-2 * math.pi * (300 + 2600 * bell) / SR)
        x = rnd.uniform(-1, 1)
        y1 += a * (x - y1)
        y2 += a * (y1 - y2)
        out.append(y2 * bell * 1.8)
    return out


def fx_putt(dur, rate=0.1, seed=2):
    rnd = random.Random(seed)
    n = int(dur * SR)
    out = [0.0] * n
    k = 0
    while k * rate < dur:
        i0 = int(k * rate * SR)
        m = int(0.07 * SR)
        e = env(m, 0.002, 45)
        th = lp([rnd.uniform(-1, 1) * e[j] + 0.8 * math.sin(2 * math.pi * 70 * j / SR) * e[j] for j in range(m)], 380)
        for j in range(m):
            if i0 + j < n:
                out[i0 + j] += th[j]
        k += 1
    return out


def fx_tock(f=900):
    n = int(0.08 * SR)
    e = env(n, 0.001, 60)
    s = [(math.sin(2 * math.pi * f * i / SR) + 0.3 * math.sin(2 * math.pi * f * 2.7 * i / SR)) * e[i] for i in range(n)]
    return lp(s, 3500)


def fx_wah():
    out = []
    notes = [(196, 0.32), (185, 0.32), (175, 0.32), (165, 1.1)]
    for idx, (f, dur) in enumerate(notes):
        n = int(dur * SR)
        last = idx == len(notes) - 1
        fr = [f * (1 + (0.025 * math.sin(2 * math.pi * 5 * i / SR) if last else 0)) for i in range(n)]
        raw = osc(fr, tuple((k, 1.0 / k) for k in range(1, 8)))
        e = env(n, 0.02, 1.5 if last else 2.0, 0.06)
        y1 = y2 = 0.0
        sig = []
        for i in range(n):
            fc = 350 + 1300 * math.sin(math.pi * min(1.0, i / (0.25 * SR))) ** 2 if not last else 350 + 1100 * math.exp(-2 * i / SR)
            a = 1 - math.exp(-2 * math.pi * fc / SR)
            y1 += a * (raw[i] * e[i] - y1)
            y2 += a * (y1 - y2)
            sig.append(y2)
        out += sig
    return out


def fx_chime(freqs, gap=0.12, dur=1.2):
    n = int((gap * len(freqs) + dur) * SR)
    out = [0.0] * n
    for k, f in enumerate(freqs):
        i0 = int(k * gap * SR)
        m = int(dur * SR)
        e = env(m, 0.003, 4.5, 0.05)
        for j in range(m):
            ph = 2 * math.pi * f * j / SR
            out[i0 + j] += (math.sin(ph) + 0.35 * math.sin(2.76 * ph) + 0.15 * math.sin(5.4 * ph)) * e[j]
    return lp(out, 5500, 1)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def music():
    buf = array("f", [0.0]) * NS
    rnd = random.Random(7)

    def add(t0, sig, vol):
        i0 = int(t0 * SR)
        for j, v in enumerate(sig):
            if 0 <= i0 + j < NS:
                buf[i0 + j] += v * vol

    beat = 60 / 112
    bar = 4 * beat
    prog = [(48, (0, 4, 7)), (53, (0, 4, 7)), (55, (0, 4, 7)), (48, (0, 4, 7))]
    sad = [(45, (0, 3, 7)), (41, (0, 4, 7))]
    melody_pat = [0, 2, 1, None, 2, 1, 0, None]
    t = 0.0
    b = 0
    while t < DUR:
        sad_part = 23.0 <= t < 26.4
        root, tri = (sad if sad_part else prog)[b % 2 if sad_part else b % 4]
        for k in range(4):
            bt = t + k * beat
            if bt >= DUR:
                break
            if k in (0, 2):
                n = int(beat * 1.6 * SR)
                f = midi(root - 12 + (7 if k == 2 else 0))
                sig = lp([v * g for v, g in zip(osc([f] * n, ((1, 1.0), (2, 0.25), (3, 0.11), (5, 0.04))),
                                                env(n, 0.01, 3.0, 0.05))], 700)
                add(bt, sig, 0.55)
            if k == 0 and not sad_part:
                n = int(0.12 * SR)
                fr = [lerp(110, 48, (i / n) ** 0.5) for i in range(n)]
                add(bt, lp([v * g for v, g in zip(osc(fr, SOFT), env(n, 0.002, 25))], 400), 0.35)
            for h in range(2):
                ht = bt + h * beat / 2
                if h == 1 and not sad_part:
                    m = int(0.03 * SR)
                    nz = [rnd.uniform(-1, 1) for _ in range(m)]
                    low = lp(list(nz), 2000)
                    e = env(m, 0.002, 60)
                    add(ht, [(a - c) * g for a, c, g in zip(nz, low, e)], 0.06)
                if not sad_part and ht < 29.0:
                    step = melody_pat[(k * 2 + h + b) % 8]
                    if step is not None and rnd.random() < 0.85:
                        f = midi(root + 12 + tri[step] + (12 if rnd.random() < 0.3 else 0))
                        n = int(0.28 * SR)
                        sig = lp([v * g for v, g in zip(osc([f] * n, ((1, 1.0), (2, 0.4), (3, 0.15))),
                                                        env(n, 0.005, 9))], 2600)
                        add(ht, sig, 0.22)
        t += bar
        b += 1
    # final akor
    for m in (60, 64, 67, 72):
        n = int(1.0 * SR)
        add(29.0, lp([v * g for v, g in zip(osc([midi(m)] * n, SOFT), env(n, 0.02, 2.0, 0.3))], 2000), 0.12)
    for i in range(NS):
        tt = i / SR
        buf[i] *= min(1.0, tt / 1.0) * min(1.0, (DUR - tt) / 1.0)
    return buf


def effects():
    buf = array("f", [0.0]) * NS

    def add(t0, sig, vol):
        i0 = int(t0 * SR)
        for j, v in enumerate(sig):
            if 0 <= i0 + j < NS:
                buf[i0 + j] += v * vol

    # yazı girişleri: yumuşak pop
    for a, _, _, kind in TEXTS:
        if kind == "big" and a < DUR:
            add(a, fx_pop(700), 0.28)
    # 1 hook
    add(0.55, fx_swoosh(0.6, 1), 0.7)
    add(1.25, fx_boing(140, 0.8), 0.6)
    add(1.62, fx_pop(900), 0.25)
    add(1.98, fx_hop(), 0.45)
    add(2.12, fx_pop(480), 0.6)
    # 2 gagalar
    for i, tt in enumerate([3.4 + 0.31 * k for k in range(11)]):
        add(tt, fx_tock(800 + (i % 3) * 140), 0.22)
    # 3 kamyon
    add(7.0, fx_putt(1.6), 0.55)
    add(8.5, fx_boing(90, 0.6), 0.5)
    for k in range(3):
        add(9.0 + 0.4 * k, fx_hop(240 + 40 * k, 560 + 60 * k), 0.45)
        add(9.5 + 0.4 * k, fx_tock(500), 0.3)
    # 4 dürbün + dağılma
    for k in range(3):
        add(11.25 + 0.12 * k, fx_tock(1500), 0.18)
    for k in range(5):
        add(12.4 + 0.03 * k, fx_pop(600 + 90 * k), 0.3)
    add(12.85, fx_swoosh(0.5, 3), 0.7)
    add(13.0, fx_swoosh(0.6, 4), 0.55)
    add(12.9, fx_hop(300, 900), 0.3)
    # 5 kovalamaca
    add(15.0, fx_putt(4.0, 0.08, 5), 0.45)
    k = 0
    while True:
        tt = 15.0 + k * math.pi / 6.5
        if tt > 18.9:
            break
        if k > 0:
            add(tt, fx_boing(110, 0.35), 0.35)
        k += 1
    add(16.2, fx_swoosh(0.4, 6), 0.4)
    add(17.0, fx_pop(800), 0.25)
    # 6 gün-gece
    for k in range(2):
        add(19.3 + k * 2.0, fx_swoosh(0.9, 7 + k), 0.45)
        add(20.0 + k * 2.0, fx_chime([1568, 2093], 0.1, 0.6), 0.12)
    for k in range(12):
        add(19.1 + k * 0.33, fx_tock(700 + (k % 2) * 200), 0.12)
    # 7 geri çekilme
    add(23.15, fx_wah(), 0.5)
    add(24.5, fx_boing(200, 0.7), 0.45)
    for tt in (24.75, 24.98, 25.15):
        add(tt, fx_tock(1100), 0.15)
    # 8 son
    add(26.4, fx_swoosh(0.5, 9), 0.4)
    add(27.75, fx_pop(1000), 0.25)
    add(28.1, fx_pop(650), 0.3)
    add(28.8, fx_hop(300, 760), 0.45)
    add(29.1, fx_chime([1047, 1319, 1568, 2093], 0.07, 0.8), 0.22)
    return buf


def ses():
    mu = music()
    fx = effects()
    mix = [m * 0.45 + f for m, f in zip(mu, fx)]
    peak = max(abs(v) for v in mix) or 1.0
    g = 0.89 / peak
    with wave.open(str(DIR / "ses.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(v * g * 32767)) for v in mix))
    print("ses.wav yazıldı")


# ---------------------------------------------------------------- video
def video():
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(DIR / "ses.wav"),
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
           str(DIR / "video.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(10) as pool:
        for k, b in enumerate(pool.imap(frame_bytes, range(NF), chunksize=6)):
            proc.stdin.write(b)
            if k % 150 == 0:
                print("kare", k, flush=True)
    proc.stdin.close()
    proc.wait()
    print("video.mp4 yazıldı", proc.returncode)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    if arg in ("ses", "hepsi"):
        ses()
    if arg in ("onizleme", "hepsi"):
        onizleme()
    if arg in ("video", "hepsi"):
        video()
