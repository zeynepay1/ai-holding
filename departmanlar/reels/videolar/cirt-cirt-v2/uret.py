"""Cırt Cırtın Doğuşu v2: 30 sn dilsiz Short üretici (katmanlı çizim, easing, parallax).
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
F_SMALL = ImageFont.truetype(FONT, 44)
HZ = 1150  # ufuk çizgisi

# ---------------------------------------------------------------- palet
PAL = {
    "ink": (40, 33, 42),
    "sky_top": (104, 184, 240), "sky_bot": (210, 236, 250),
    "cloud": (255, 255, 255), "cloud_ol": (196, 220, 240),
    "mount": (150, 170, 204), "snow": (248, 250, 255),
    "hill": (120, 186, 96), "pine": (58, 128, 84), "trunk": (120, 90, 60),
    "grass": (140, 202, 92), "grass_d": (112, 172, 70), "path": (226, 200, 152), "path_d": (200, 172, 124),
    "flower": (255, 250, 240), "flower_c": (255, 210, 80), "shadow": (0, 0, 0),
    "bush": (78, 150, 80), "bush_l": (104, 176, 96),
    "burr": (138, 120, 60), "burr_d": (100, 86, 44),
    "fur": (232, 150, 72), "fur_d": (196, 118, 52), "cream": (252, 230, 196), "ear": (150, 88, 48),
    "collar_red": (222, 64, 60), "collar_blue": (70, 120, 220),
    "skin": (242, 198, 160), "jacket": (150, 100, 64), "jacket_d": (118, 76, 48),
    "trouser": (128, 132, 144), "trouser_d": (100, 104, 116), "boot": (84, 66, 50),
    "hat": (70, 120, 80), "hat_d": (50, 92, 60), "hair": (110, 74, 50),
    "wall": (250, 236, 210), "wall_s": (242, 226, 198), "floor": (196, 146, 98), "floor_d": (170, 122, 80),
    "wood": (168, 112, 70), "wood_d": (130, 84, 52), "glass": (214, 236, 246),
    "metal": (120, 128, 140), "metal_l": (180, 188, 200),
    "band_g": (80, 176, 110), "band_g_d": (52, 132, 80), "band_o": (246, 150, 60), "band_o_d": (206, 112, 36),
    "mag_bg": (30, 40, 70), "mag_in": (236, 244, 238),
    "shoe": (230, 80, 74), "shoe_d": (186, 56, 54), "sole": (250, 250, 246),
    "white": (255, 255, 255), "text_bg": (255, 250, 236), "accent": (240, 92, 70), "spark": (255, 246, 170),
}
P_ = PAL
INK = PAL["ink"]


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, x):
    return a + (b - a) * x


def lerp2(p, q, x):
    return (lerp(p[0], q[0], x), lerp(p[1], q[1], x))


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


def wob(t, t0, amp=0.2, freq=4.0, decay=6.0):
    if t < t0:
        return 0.0
    x = t - t0
    return amp * math.exp(-decay * x) * math.cos(2 * math.pi * freq * x)


def hop(t, t0, dur, h):
    p = seg(t, t0, t0 + dur)
    air = 0 < p < 1
    up = h * math.sin(math.pi * p) if air else 0.0
    sq = -0.16 * math.sin(math.pi * p) if air else 0.0
    return up, sq + wob(t, t0 + dur, 0.2, 3.5, 7)


def kf(t, keys):
    """Anahtar kareler arasında yumuşak geçiş: keys = [(zaman, (x, y)), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, pa), (b, pb) in zip(keys, keys[1:]):
        if t <= b:
            return lerp2(pa, pb, e_io(seg(t, a, b)))
    return keys[-1][1]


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
    d.ellipse([x - rx, gy - ry, x + rx, gy + ry], fill=(0, 0, 0, 0) if False else P_["grass_d"])


def burr(d, x, y, r):
    """Pıtrak: dikenli yuvarlak tohum."""
    pts = []
    n = 14
    for i in range(2 * n):
        a = i * math.pi / n
        rr = r if i % 2 == 0 else r * 0.68
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=P_["burr"], outline=INK, width=max(2, int(r / 6)))
    circ(d, (x - r * 0.2, y - r * 0.2), r * 0.22, P_["burr_d"])


# ---------------------------------------------------------------- karakterler
BURR_OFF = [(-95, 180), (-45, 200), (5, 198), (38, 182), (-70, 140), (25, 135)]
COLLAR_PT = (105, 172)


def dog_pt(x, y, s, f, off):
    return (x + f * off[0] * s, y - off[1] * s)


def dog(d, x, y, s=1.0, f=1, walk=None, sq=0.0, burrs=(), look=(1.0, 0.0), blink=False,
        collar="red", wag=0.0, gy=None, mouth=False, pull=None, collar_burr=False, ground=None):
    """Köpek. burrs: gövdede duran pıtrak indeksleri. pull: (indeks, (x, y)) çekilen pıtrak."""
    ol = OL(s)
    gy = y if gy is None else gy
    circ_sh = ground or P_["grass_d"]
    d.ellipse([x - 150 * s, gy - 14 * s, x + 150 * s, gy + 14 * s], fill=circ_sh)
    sx, sy = 1 + sq * 0.5, 1 - sq * 0.5

    def P(dx, dy):
        return (x + f * dx * s * sx, y - dy * s * sy)

    # kuyruk
    wa = math.sin(wag) * 26
    thick(d, bezier(P(-122, 168), P(-178, 196), P(-170 + wa, 252)), 18 * s, P_["fur_d"], ol)
    # bacaklar (uzak taraf koyu)
    for hdx, ph, col in ((-80, 0.0, P_["fur_d"]), (75, math.pi, P_["fur_d"]),
                         (-100, math.pi, P_["fur"]), (95, 0.0, P_["fur"])):
        sw = math.sin(walk + ph) * 24 if walk is not None else 0.0
        lift = max(0.0, math.cos(walk + ph)) * 14 if walk is not None else 0.0
        foot = P(hdx + sw, lift + 10)
        thick(d, [P(hdx, 125), foot], 26 * s, col, ol)
        d.ellipse(bx(P(hdx + sw - 14, lift + 22), P(hdx + sw + 26, lift)), fill=col, outline=INK, width=ol)
    # gövde
    d.ellipse(bx(P(-140, 210), P(125, 95)), fill=P_["fur"], outline=INK, width=ol)
    d.chord(bx(P(-90, 150), P(90, 100)), 0, 180, fill=P_["cream"])
    # tasma
    ccol = P_["collar_red"] if collar == "red" else P_["collar_blue"]
    thick(d, [P(84, 206), P(128, 158)], 18 * s, ccol, ol)
    if collar != "red":
        a, b = P(96, 192), P(116, 170)
        d.line([a, b], fill=P_["band_o"], width=max(2, int(6 * s)))
    # kafa
    hc = P(150, 240)
    circ(d, hc, 58 * s, P_["fur"], INK, ol)
    d.ellipse(bx(P(168, 236), P(234, 188)), fill=P_["cream"], outline=INK, width=ol)
    circ(d, P(228, 222), 11 * s, INK)
    if mouth:
        d.arc(bx(P(186, 204), P(222, 180)), 0, 180, fill=INK, width=max(2, ol // 2 + 1))
    ex, ey = P(166, 256)
    circ(d, (ex, ey), 13 * s, P_["white"], INK, max(2, ol // 2))
    if blink:
        d.line([(ex - 11 * s, ey), (ex + 11 * s, ey)], fill=INK, width=max(3, ol))
    else:
        px, py = ex + look[0] * f * 5 * s, ey + look[1] * 5 * s
        circ(d, (px, py), 7 * s, INK)
        circ(d, (px - 2.5 * s, py - 2.5 * s), 2.2 * s, P_["white"])
    # kulak (yüzün arka tarafında, gözden ayrık)
    d.ellipse(bx(P(104, 296), P(146, 196)), fill=P_["ear"], outline=INK, width=ol)
    # pıtraklar
    for i in burrs:
        bp = P(*BURR_OFF[i])
        burr(d, bp[0], bp[1], 17 * s)
    if pull is not None:
        i, (px_, py_) = pull
        base = P(*BURR_OFF[i])
        if math.hypot(px_ - base[0], py_ - base[1]) > 4:
            for k in (-1, 0, 1):
                d.line([(base[0] + k * 8 * s, base[1]), (px_ + k * 3 * s, py_)], fill=P_["fur_d"],
                       width=max(2, int(5 * s)))
        burr(d, px_, py_, 17 * s)
    if collar_burr:
        cp = P(*COLLAR_PT)
        burr(d, cp[0], cp[1], 17 * s)


MAN_LEG = [(0, 0.45), (1, 0.62), (0, 0.78)]


def man_parts(x, y, s, f, walk, sq):
    sx, sy = 1 + sq * 0.5, 1 - sq * 0.5

    def P(dx, dy):
        return (x + f * dx * s * sx, y - dy * s * sy)
    legs = []
    for k in (0, 1):
        sw = math.sin(walk + k * math.pi) * 26 if walk is not None else 0.0
        lift = max(0.0, math.cos(walk + k * math.pi)) * 14 if walk is not None else 0.0
        hdx = -14 + k * 28
        legs.append((P(hdx, 150), P(hdx + sw, lift + 16), sw, lift, hdx))
    return P, legs


def man_burr_pt(x, y, s, f, walk, sq, i):
    _, legs = man_parts(x, y, s, f, walk, sq)
    k, fr = MAN_LEG[i]
    return lerp2(legs[k][0], legs[k][1], fr)


def man(d, x, y, s=1.0, f=1, walk=None, sq=0.0, hand=None, hand2=None, burrs=0, happy=0.0, gy=None,
        ground=None):
    ol = OL(s)
    gy = y if gy is None else gy
    d.ellipse([x - 70 * s, gy - 12 * s, x + 70 * s, gy + 12 * s], fill=ground or P_["grass_d"])
    P, legs = man_parts(x, y, s, f, walk, sq)
    sw0 = legs[1][2]
    for hip, foot, sw, lift, hdx in legs:
        thick(d, [hip, foot], 30 * s, P_["trouser"], ol)
        d.ellipse(bx(P(hdx + sw - 20, lift + 26), P(hdx + sw + 34, lift)), fill=P_["boot"], outline=INK, width=ol)
    for i in range(burrs):
        k, fr = MAN_LEG[i]
        bp = lerp2(legs[k][0], legs[k][1], fr)
        burr(d, bp[0], bp[1], 14 * s)
    # arka kol
    sh2 = P(-26, 300)
    h2 = hand2 if hand2 is not None else P(-34 - sw0 * 0.5, 172)
    thick(d, [sh2, h2], 22 * s, P_["jacket_d"], ol)
    circ(d, h2, 13 * s, P_["skin"], INK, max(2, ol // 2))
    # gövde (ceket)
    d.rounded_rectangle(bx(P(-52, 338), P(52, 136)), radius=26 * s, fill=P_["jacket"], outline=INK, width=ol)
    d.line([P(10, 330), P(20, 150)], fill=P_["jacket_d"], width=max(3, int(6 * s)))
    for by in (260, 210):
        circ(d, P(30, by), 5 * s, INK)
    # kafa
    hy, hdx = 395, 6
    hc = P(hdx, hy)
    circ(d, hc, 52 * s, P_["skin"], INK, ol)
    circ(d, P(hdx - 22, hy - 4), 12 * s, P_["skin"], INK, max(2, ol // 2))
    ex, ey = P(hdx + 26, hy + 10)
    if happy > 0.5:
        d.arc([ex - 9 * s, ey - 4 * s, ex + 9 * s, ey + 10 * s], 200, 340, fill=INK, width=max(3, int(5 * s)))
    else:
        circ(d, (ex, ey), 6.5 * s, INK)
    circ(d, P(hdx + 50, hy - 6), 12 * s, P_["skin"], INK, max(2, ol // 2))
    d.ellipse(bx(P(hdx + 24, hy - 14), P(hdx + 60, hy - 30)), fill=P_["hair"], outline=INK, width=max(2, ol // 2))
    mx, my = P(hdx + 38, hy - 40)
    d.arc([mx - 13 * s, my - 10 * s, mx + 13 * s, my + 6 * s], 20, 160, fill=INK, width=max(2, int(4 * s)))
    # şapka
    bc = (hc[0] - f * 2 * s, hc[1] - 34 * s)
    d.rounded_rectangle([bc[0] - 44 * s, bc[1] - 50 * s, bc[0] + 44 * s, bc[1] + 4 * s], radius=18 * s,
                        fill=P_["hat"], outline=INK, width=ol)
    d.rectangle([bc[0] - 42 * s, bc[1] - 14 * s, bc[0] + 42 * s, bc[1] - 2 * s], fill=P_["hat_d"])
    d.ellipse([bc[0] - 74 * s, bc[1] - 9 * s, bc[0] + 74 * s, bc[1] + 11 * s], fill=P_["hat"], outline=INK, width=ol)
    # ön kol
    sh = P(18, 304)
    h1 = hand if hand is not None else P(36 - sw0 * 0.6, 170)
    thick(d, [sh, h1], 24 * s, P_["jacket"], ol)
    circ(d, h1, 14 * s, P_["skin"], INK, max(2, ol // 2))


def big_arm(d, sh, hand, s=1.0):
    """Kadraj dışındaki mühendisin kolu ve eli (yakın plan)."""
    ol = OL(s)
    thick(d, [sh, hand], 46 * s, P_["jacket"], ol)
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    cuff = (hand[0] - ux * 30 * s, hand[1] - uy * 30 * s)
    thick(d, [cuff, (cuff[0] - ux * 6 * s, cuff[1] - uy * 6 * s)], 52 * s, P_["jacket_d"], ol)
    circ(d, hand, 28 * s, P_["skin"], INK, ol)
    circ(d, (hand[0] + uy * 24 * s, hand[1] - ux * 24 * s), 12 * s, P_["skin"], INK, max(2, ol // 2))


def bush(d, x, gy, s, nburr):
    ol = OL(s)
    parts = [(-70, -50, 55), (0, -85, 70), (70, -50, 55), (-30, -30, 50), (35, -30, 50)]
    for dx, dy, r in parts:
        circ(d, (x + dx * s, gy + dy * s), r * s + ol, INK)
    for dx, dy, r in parts:
        circ(d, (x + dx * s, gy + dy * s), r * s, P_["bush"])
    for dx, dy, r in ((-10, -105, 26), (-60, -64, 18), (55, -70, 20)):
        circ(d, (x + dx * s, gy + dy * s), r * s, P_["bush_l"])
    for i in range(nburr):
        bxp, byp = BUSH_BURR[i]
        burr(d, x + bxp * s, gy + byp * s, 15 * s)


BUSH_BURR = [(-40, -120), (15, -150), (60, -100)]


def bush_burr_pt(x, gy, s, i):
    return (x + BUSH_BURR[i][0] * s, gy + BUSH_BURR[i][1] * s)


def cloud(d, x, y, s):
    parts = [(-90, 10, 55), (-30, -25, 70), (45, -10, 62), (100, 15, 45), (0, 20, 60)]
    for dx, dy, r in parts:
        circ(d, (x + dx * s, y + dy * s), r * s + 5, P_["cloud_ol"])
    for dx, dy, r in parts:
        circ(d, (x + dx * s, y + dy * s), r * s, P_["cloud"])


# ---------------------------------------------------------------- arka plan katmanları
def gradient(top, bot, h, w=W):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for yy in range(h):
        u = yy / (h - 1)
        d.line([(0, yy), (w, yy)], fill=tuple(int(lerp(top[i], bot[i], u)) for i in range(3)))
    return img


def tile_x(x):
    return (x - W, x, x + W, x + 2 * W)


PEAKS = [(0, 300), (360, 220), (720, 260)]


def build_layers():
    L = {}
    L["sky"] = gradient(P_["sky_top"], P_["sky_bot"], HZ)

    cl = Image.new("RGBA", (2 * W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(cl)
    for cx, cy, s in ((180, 120, 0.9), (700, 260, 0.7), (980, 80, 0.55)):
        for xx in tile_x(cx):
            cloud(d, xx, cy, s)
    L["clouds"] = (cl, 60)

    y0, base = 700, 420
    far = Image.new("RGBA", (2 * W, HZ - y0 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(far)
    peaks = [(px + k * W, h) for k in range(-1, 3) for px, h in PEAKS]

    def my(xx):
        return base - max(0.0, max(h - abs(xx - px) * 0.8 for px, h in peaks))
    pts = [(xx, my(xx)) for xx in range(0, 2 * W + 1, 6)]
    d.polygon(pts + [(2 * W, far.height), (0, far.height)], fill=P_["mount"])
    d.line(pts, fill=INK, width=4)
    for px, h in peaks:
        top = base - h
        ch, cw = 64, 80
        cap = [(px, top), (px + cw, top + ch), (px + cw / 2, top + ch - 16), (px, top + ch + 8),
               (px - cw / 2, top + ch - 16), (px - cw, top + ch)]
        d.polygon(cap, fill=P_["snow"], outline=INK, width=3)
    L["far"] = (far, y0)

    y0 = 960
    mid = Image.new("RGBA", (2 * W, HZ - y0 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(mid)

    def hy(xx):
        return 120 + 24 * math.sin(2 * math.pi * 2 * xx / W + 1) + 10 * math.sin(2 * math.pi * 5 * xx / W)
    pts = [(xx, hy(xx)) for xx in range(0, 2 * W + 11, 10)]
    d.polygon(pts + [(2 * W, mid.height), (0, mid.height)], fill=P_["hill"])
    d.line(pts, fill=INK, width=4)
    for tx in (90, 300, 560, 830, 960):
        for xx in tile_x(tx):
            ty = hy(xx % W) + 18
            d.rectangle([xx - 6, ty - 20, xx + 6, ty + 4], fill=P_["trunk"], outline=INK, width=3)
            for k, (w_, h_) in enumerate(((44, 50), (36, 46), (26, 40))):
                yb = ty - 14 - k * 30
                d.polygon([(xx - w_, yb), (xx + w_, yb), (xx, yb - h_ - 10)], fill=P_["pine"], outline=INK, width=3)
    L["mid"] = (mid, y0)

    fh = H - HZ
    field = Image.new("RGB", (2 * W, fh), P_["grass"])
    d = ImageDraw.Draw(field)
    d.line([(0, 0), (2 * W, 0)], fill=INK, width=4)
    for i in range(1, 10):
        yy = (i / 10) ** 1.7 * fh
        d.line([(0, yy), (2 * W, yy)], fill=P_["grass_d"], width=int(2 + i * 0.4))
    py0, py1 = 1570 - HZ, 1770 - HZ
    d.rectangle([0, py0, 2 * W, py1], fill=P_["path"])
    d.line([(0, py0), (2 * W, py0)], fill=P_["path_d"], width=6)
    d.line([(0, py1), (2 * W, py1)], fill=P_["path_d"], width=6)
    rnd = random.Random(9)
    for _ in range(110):
        tx, ty = rnd.uniform(0, W), rnd.uniform(20, fh - 20)
        if py0 - 10 < ty < py1 + 10:
            continue
        sc = 0.4 + 1.2 * ty / fh
        for xx in tile_x(tx):
            for a in (-0.5, 0, 0.5):
                d.line([(xx, ty), (xx + math.sin(a) * 20 * sc, ty - math.cos(a) * 24 * sc)],
                       fill=P_["grass_d"], width=max(2, int(3 * sc)))
    for _ in range(30):
        tx, ty = rnd.uniform(0, W), rnd.uniform(py0 + 20, py1 - 20)
        for xx in tile_x(tx):
            d.ellipse([xx - 9, ty - 5, xx + 9, ty + 5], fill=P_["path_d"])
    L["field"] = (field, HZ)

    fg = Image.new("RGBA", (2 * W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    rnd = random.Random(3)
    for _ in range(22):
        tx, hgt = rnd.uniform(0, W), rnd.uniform(70, 160)
        for xx in tile_x(tx):
            for a in (-0.35, 0.0, 0.35):
                top = (xx + math.sin(a) * hgt * 0.6, 200 - hgt * math.cos(a))
                d.line([(xx, 202), top], fill=INK, width=11)
                d.line([(xx, 202), top], fill=P_["grass_d"], width=6)
    for _ in range(10):
        tx, ty = rnd.uniform(0, W), rnd.uniform(110, 170)
        for xx in tile_x(tx):
            for k in range(5):
                a = k * 2 * math.pi / 5
                circ(d, (xx + 12 * math.cos(a), ty + 12 * math.sin(a)), 9, P_["flower"], INK, 2)
            circ(d, (xx, ty), 8, P_["flower_c"], INK, 2)
    L["fg"] = (fg, H - 200)
    return L


def build_room():
    img = Image.new("RGB", (W, H), P_["wall"])
    d = ImageDraw.Draw(img)
    for xx in range(0, W, 90):
        d.rectangle([xx, 0, xx + 40, 1500], fill=P_["wall_s"])
    # pencere: dışarıda dağlar
    x0, y0, x1, y1 = 600, 680, 960, 1080
    win = gradient(P_["sky_top"], P_["sky_bot"], y1 - y0, x1 - x0)
    wd = ImageDraw.Draw(win)
    for px, h in ((60, 170), (200, 230), (330, 160)):
        wd.polygon([(px - 200, 400), (px, 400 - h), (px + 200, 400)], fill=P_["mount"], outline=INK, width=3)
        wd.polygon([(px, 400 - h), (px + 45, 400 - h + 50), (px, 400 - h + 40), (px - 45, 400 - h + 50)],
                   fill=P_["snow"])
    wd.rectangle([0, 340, x1 - x0, 400], fill=P_["hill"])
    img.paste(win, (x0, y0))
    d.rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], outline=P_["wood"], width=20)
    d.rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], outline=INK, width=5)
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], outline=INK, width=4)
    d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=P_["wood"], width=14)
    d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=P_["wood"], width=14)
    d.rectangle([x0 - 40, y1 + 20, x1 + 40, y1 + 46], fill=P_["wood"], outline=INK, width=4)
    # duvar çerçevesi
    d.rectangle([120, 760, 360, 950], fill=P_["glass"], outline=P_["wood_d"], width=16)
    d.rectangle([110, 750, 370, 960], outline=INK, width=4)
    d.polygon([(150, 930), (240, 820), (330, 930)], fill=P_["hill"], outline=INK, width=3)
    circ(d, (310, 810), 22, P_["flower_c"], INK, 3)
    # zemin
    d.rectangle([0, 1500, W, H], fill=P_["floor"])
    for i, yy in enumerate(range(1500, H, 70)):
        d.line([(0, yy), (W, yy)], fill=P_["floor_d"], width=4)
        off = (i % 2) * 180
        for xx in range(off, W + 360, 360):
            d.line([(xx, yy), (xx, yy + 70)], fill=P_["floor_d"], width=4)
    d.rectangle([0, 1470, W, 1500], fill=P_["wood"])
    d.line([(0, 1470), (W, 1470)], fill=INK, width=5)
    d.line([(0, 1500), (W, 1500)], fill=INK, width=5)
    return img


LAYERS = build_layers()
ROOM = build_room()
FLOOR_SH = (172, 124, 82)


def put(img, key, camx, factor, extra=0.0):
    layer, y0 = LAYERS[key]
    off = int((camx * factor + extra) % W)
    piece = layer.crop((off, 0, off + W, layer.height))
    if piece.mode == "RGBA":
        img.paste(piece, (0, y0), piece)
    else:
        img.paste(piece, (0, y0))


def compose(camx, t=0.0):
    img = Image.new("RGB", (W, H))
    img.paste(LAYERS["sky"], (0, 0))
    put(img, "clouds", camx, 0.05, t * 16)
    put(img, "far", camx, 0.12)
    put(img, "mid", camx, 0.4)
    put(img, "field", camx, 1.0)
    return img


def fg(img, camx):
    put(img, "fg", camx, 1.5)


# ---------------------------------------------------------------- sahneler
CAM0 = (1.0, W / 2, H / 2, 0.0)


def s_hook(t):
    img = compose(0, t=t)
    d = ImageDraw.Draw(img)
    dx, dy, s = 470, 1660, 2.2
    B = dog_pt(dx, dy, s, 1, BURR_OFF[1])
    G0 = (B[0] - 10, B[1] - 20)
    pulled = (B[0] - 110, B[1] - 230)
    H0 = (-200, 700)
    if t < 0.95:
        hand = lerp2(H0, G0, e_out(seg(t, 0.35, 0.85)))
        bp = B
    elif t < 1.75:
        p = e_io(seg(t, 0.95, 1.75))
        tr = 4 * math.sin(t * 60) * p
        bp = (lerp(B[0], pulled[0], p) + tr, lerp(B[1], pulled[1], p))
        hand = (bp[0] - 10, bp[1] - 20)
    else:
        hand = lerp2((pulled[0] - 10, pulled[1] - 20), (-400, 500), e_in(seg(t, 1.75, 2.15)))
        r = e_back(seg(t, 1.75, 2.0), 2.5)
        bp = lerp2(pulled, B, r)
    sq = wob(t, 1.95, 0.12, 3.5, 6) + 0.015 * math.sin(t * 4)
    look = (-0.9, -0.6) if t < 2.1 else (0.2, 0.7)
    others = [i for i in range(6) if i != 1]
    dog(d, dx, dy, s, 1, sq=sq, burrs=others + ([1] if t >= 2.0 else []), look=look,
        blink=2.35 < t < 2.47, wag=t * 6, pull=(1, bp) if 0.95 <= t < 2.0 else None)
    if t < 2.15:
        big_arm(d, (-320, 560), hand, 1.4)
    fg(img, 0)
    zoom = 1 + 0.06 * e_io(seg(t, 0, 1.8)) + 0.05 * e_back(seg(t, 1.95, 2.3))
    shake = 12 * math.exp(-7 * (t - 1.95)) if t > 1.95 else 0.0
    return img, (zoom, 540, 1250, shake)


BUSHES = [1180, 1756, 2332]
V2 = 480
DOG2 = (700, 1700, 0.75)
MAN2 = (330, 1650, 1.0)


def walk_events():
    ev = []  # (zaman, çalı, hedef, indeks)
    for i, bxw in enumerate(BUSHES):
        td = (bxw - DOG2[0]) / V2
        tm = (bxw - MAN2[0]) / V2
        ev.append((td, i, "dog", 2 * i, 0))
        ev.append((td + 0.1, i, "dog", 2 * i + 1, 1))
        ev.append((tm, i, "man", i, 2))
    return ev


EV2 = walk_events()
FLY = 0.38


def s_yuruyus(t):
    lt = t - 3
    camx = V2 * lt
    img = compose(camx, t=t)
    d = ImageDraw.Draw(img)
    dwalk, mwalk = lt * 13, lt * 8
    dbob = abs(math.sin(dwalk)) * 6
    dpos = (DOG2[0], DOG2[1] - dbob)
    dog_burrs, man_burrs, flying = [], 0, []
    left = [3, 3, 3]
    for te, bi, who, idx, slot in EV2:
        t0 = te - 0.2
        if lt < t0:
            continue
        left[bi] -= 1
        if lt >= t0 + FLY:
            if who == "dog":
                dog_burrs.append(idx)
            else:
                man_burrs += 1
            continue
        p = seg(lt, t0, t0 + FLY)
        start = bush_burr_pt(BUSHES[bi] - V2 * t0, 1580, 0.9, slot)
        if who == "dog":
            end = dog_pt(dpos[0], dpos[1], DOG2[2], 1, BURR_OFF[idx])
        else:
            end = man_burr_pt(MAN2[0], MAN2[1], MAN2[2], 1, mwalk, 0.0, idx)
        pos = lerp2(start, end, e_io(p))
        flying.append((pos[0], pos[1] - 150 * math.sin(math.pi * p), 15 if who == "man" else 13))
    for bi, bxw in enumerate(BUSHES):
        sxp = bxw - camx
        if -200 < sxp < W + 200:
            bush(d, sxp, 1580, 0.9, left[bi])
    man(d, MAN2[0], MAN2[1], MAN2[2], 1, walk=mwalk, burrs=man_burrs, ground=P_["path_d"])
    dog(d, dpos[0], dpos[1], DOG2[2], 1, walk=dwalk, burrs=sorted(dog_burrs), gy=DOG2[1], wag=lt * 9,
        ground=P_["path_d"])
    for fx_, fy_, r in flying:
        burr(d, fx_, fy_, r)
    fg(img, camx)
    return img, (1.03, W / 2, 1400, 0.0)


DOG3 = (470, 1720, 1.6)
PICK3 = [3, 2, 1, 0, 5, 4]
JAR = (135, 1700)


def s_ev(t):
    lt = t - 8
    img = ROOM.copy()
    d = ImageDraw.Draw(img)
    x, y, s = DOG3
    picks = [0.35 + 0.5 * k for k in range(6)]
    bpos = {i: dog_pt(x, y, s, 1, BURR_OFF[i]) for i in range(6)}
    keys = [(0.0, (-200, 900))]
    for k, pk in enumerate(picks):
        b = bpos[PICK3[k]]
        keys.append((pk - 0.05, (b[0] - 10, b[1] - 18)))
        keys.append((pk + 0.15, (b[0] - 30, b[1] - 90)))
    keys.append((3.2, (300, 1180)))
    hand = kf(lt, keys)
    if lt > 3.2:
        hand = (hand[0] + 38 * math.sin(2 * math.pi * 5 * (lt - 3.2)) * (1 - seg(lt, 3.7, 3.95)), hand[1])
    on_dog, in_jar, flying, pull = [], 0, [], None
    for k, pk in enumerate(picks):
        i = PICK3[k]
        b = bpos[i]
        if lt < pk:
            on_dog.append(i)
        elif lt < pk + 0.15:
            pull = (i, lerp2(b, (b[0] - 20, b[1] - 72), e_out(seg(lt, pk, pk + 0.15))))
        elif k == 5:
            pass  # parmağa yapıştı
        elif lt < pk + 0.5:
            p = seg(lt, pk + 0.15, pk + 0.5)
            st = (b[0] - 20, b[1] - 72)
            pos = lerp2(st, (JAR[0], JAR[1] - 40), e_io(p))
            flying.append((pos[0], pos[1] - 220 * math.sin(math.pi * p)))
        else:
            in_jar += 1
    # kavanoz
    jx, jy = JAR
    d.ellipse([jx - 90, jy + 50, jx + 90, jy + 76], fill=FLOOR_SH)
    d.rounded_rectangle([jx - 70, jy - 110, jx + 70, jy + 62], radius=26, fill=P_["glass"], outline=INK, width=6)
    d.rectangle([jx - 60, jy - 132, jx + 60, jy - 104], fill=P_["wood"], outline=INK, width=5)
    for k in range(in_jar):
        burr(d, jx - 36 + (k % 3) * 36, jy + 30 - (k // 3) * 34, 17)
    d.line([(jx - 46, jy - 84), (jx - 46, jy + 20)], fill=P_["white"], width=8)
    look = (-1.0, -0.4) if lt < 3.1 else (0.2, 0.7)
    dog(d, x, y, s, 1, sq=0.015 * math.sin(lt * 4), burrs=on_dog, look=look, blink=1.9 < lt < 2.02,
        wag=lt * 8, pull=pull, ground=FLOOR_SH)
    for fx_, fy_ in flying:
        burr(d, fx_, fy_, 27)
    big_arm(d, (-300, 700), hand, 1.25)
    if lt >= picks[5] + 0.15:
        burr(d, hand[0] + 26, hand[1] - 30, 22)
    zoom = 1 + 0.07 * e_io(seg(lt, 3.0, 4.0))
    return img, (zoom, 400, 1300, 0.0)


EYE4 = (345, 1268)


def mag_view(lt):
    img = Image.new("RGB", (W, H), P_["mag_bg"])
    d = ImageDraw.Draw(img)
    cx, cy, R = 540, 1150, 470
    inner = Image.new("RGB", (W, H), P_["mag_in"])
    di = ImageDraw.Draw(inner)
    # dev pıtrak gövdesi (üstte)
    circ(di, (540, 420), 420, P_["burr"], INK, 10)
    circ(di, (440, 330), 70, P_["burr_d"])
    # kumaş bandı (altta)
    di.rectangle([0, 1380, W, H], fill=P_["band_o"])
    di.line([(0, 1380), (W, 1380)], fill=INK, width=8)
    for yy in range(1430, 1700, 50):
        di.line([(0, yy), (W, yy)], fill=P_["band_o_d"], width=5)
    down = e_out(seg(lt, 2.2, 2.9))
    tug = max(0.0, math.sin(2 * math.pi * 1.1 * (lt - 3.0))) * e_io(seg(lt, 3.0, 3.3)) if lt > 3.0 else 0.0
    hooked = lt > 2.85
    xs = [110 + 108 * i for i in range(9)]
    for i, x0 in enumerate(xs):
        top = 1250 - (70 * tug if (hooked and i % 2 == 1) else 0)
        di.arc([x0 - 42, top, x0 + 42, 1380 + (1380 - top) * 0.2], 180, 360, fill=INK, width=24)
        di.arc([x0 - 42, top, x0 + 42, 1380 + (1380 - top) * 0.2], 180, 360, fill=P_["band_o_d"], width=14)
    for i, x0 in enumerate(xs):
        if i % 2 == 0:
            continue
        yb = lerp(980, 1236, down) - 70 * tug
        hx = x0 - 10
        thick(di, [(hx, 700), (hx, yb)], 22, P_["burr"], 6)
        thick(di, bezier((hx, yb), (hx + 10, yb + 52), (hx + 52, yb + 26), 10), 20, P_["burr"], 6)
    # halkanın ön yarısı (kanca halkanın içinden geçer)
    for i, x0 in enumerate(xs):
        if i % 2 == 1 and hooked:
            top = 1250 - 70 * tug
            di.arc([x0 - 42, top, x0 + 42, 1380 + (1380 - top) * 0.2], 260, 330, fill=P_["band_o_d"], width=14)
    sparkle(di, 880, 1080, 0.7 * e_back(seg(lt, 2.9, 3.15), 3) * (1 - seg(lt, 3.6, 3.9)))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    img.paste(inner, (0, 0), mask)
    d.ellipse([cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4], outline=INK, width=16)
    d.ellipse([cx - R - 22, cy - R - 22, cx + R + 22, cy + R + 22], outline=P_["metal"], width=14)
    return img


def microscope(d):
    d.ellipse([420, 1440, 660, 1492], fill=P_["metal"], outline=INK, width=6)
    thick(d, [(610, 1460), (610, 1320), (580, 1290)], 34, P_["metal"], 6)
    d.rectangle([450, 1396, 620, 1416], fill=P_["metal_l"], outline=INK, width=5)
    burr(d, 520, 1386, 13)
    thick(d, [(560, 1330), (EYE4[0] + 6, EYE4[1] + 2)], 40, P_["metal_l"], 6)
    d.rectangle([528, 1340, 560, 1384], fill=P_["metal"], outline=INK, width=5)
    circ(d, (EYE4[0], EYE4[1]), 22, P_["metal"], INK, 6)
    circ(d, (632, 1360), 20, P_["metal_l"], INK, 5)


def table(d, x0, x1, top):
    d.rectangle([x0 + 20, top + 20, x0 + 46, 1760], fill=P_["wood_d"], outline=INK, width=5)
    d.rectangle([x1 - 46, top + 20, x1 - 20, 1760], fill=P_["wood_d"], outline=INK, width=5)
    d.rectangle([x0, top, x1, top + 30], fill=P_["wood"], outline=INK, width=6)


def s_mikro(t):
    lt = t - 12
    if lt >= 2.3:
        return mag_view(lt), CAM0
    img = ROOM.copy()
    d = ImageDraw.Draw(img)
    table(d, 300, 1000, 1478)
    man(d, 230, 1700, 1.05, 1, ground=FLOOR_SH)
    microscope(d)
    zoom = 1 + 0.3 * e_io(seg(lt, 0.2, 1.7))
    shot = camera(img, (zoom, EYE4[0], EYE4[1], 0.0), t)
    if lt >= 1.8:
        p = e_in(seg(lt, 1.8, 2.3))
        c = lerp2(EYE4, (540, 1150), p)
        R = 1500 * p + 10
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=255)
        shot.paste(mag_view(lt), (0, 0), mask)
        ImageDraw.Draw(shot).ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], outline=INK, width=14)
    return shot, CAM0


TB = (250, 760, 1478)


def s_atolye(t):
    lt = t - 17
    img = ROOM.copy()
    d = ImageDraw.Draw(img)
    table(d, TB[0], TB[1], TB[2])
    # alttaki halkalı bant
    d.rectangle([330, 1452, 730, 1478], fill=P_["band_o"], outline=INK, width=5)
    for xx in range(345, 730, 22):
        d.arc([xx - 9, 1444, xx + 9, 1462], 180, 360, fill=P_["band_o_d"], width=4)
    yb = lerp(1300, 1432, e_out(seg(lt, 0.3, 1.0))) + 10 * wob(lt, 1.0, 1.0, 4, 8)
    # köpek
    dxp = lerp(1150, 990, e_out(seg(lt, 1.4, 2.2)))
    tugp = 0.0
    if lt > 2.4:
        tugp = abs(math.sin(math.pi * 1.4 * (lt - 2.4))) * (1 - seg(lt, 4.3, 4.6))
    dxp += 40 * tugp
    ds = 1.15
    mouth = (dxp - 222 * ds, 1690 - 206 * ds)
    attached = lt >= 2.15
    tail_end = mouth if attached else (790, yb + 8)
    # üstteki kancalı bant
    lift = 10 * tugp
    pts = [(330, yb + 8), (640, yb + 8), (730, yb + 8 - lift), tail_end]
    d.line(pts, fill=INK, width=30, joint="curve")
    d.line(pts, fill=P_["band_g"], width=18, joint="curve")
    d.line([(340, yb + 2), (640, yb + 2)], fill=P_["band_g_d"], width=4)
    if 1.0 < lt < 1.4:
        k = seg(lt, 1.0, 1.4)
        for sx_ in (-1, 1):
            x_ = 530 + sx_ * (220 + 60 * k)
            d.line([(x_, 1410 - 20 * k), (x_ + sx_ * 40, 1380 - 40 * k)], fill=INK, width=6)
    # adam
    if lt < 1.15:
        hand = lerp2((240, 1560), (330, yb + 8), e_out(seg(lt, 0.0, 0.3)))
        mh, mh2 = hand, None
    elif lt > 4.5:
        up = e_back(seg(lt, 4.5, 4.8))
        mh, mh2 = lerp2((236, 1550), (300, 1190), up), lerp2((166, 1552), (110, 1200), up)
    else:
        mh, mh2 = None, None
    upm, sqm = hop(lt, 4.6, 0.36, 50)
    man(d, 200, 1720 - upm, 1.0, 1, sq=sqm, hand=mh, hand2=mh2, happy=1.0 if lt > 4.5 else 0.0, gy=1720,
        ground=FLOOR_SH)
    walking = 1.4 < lt < 2.2
    dog(d, dxp, 1690, ds, -1, walk=lt * 12 if walking else None, sq=-0.06 * tugp,
        look=(1.0, 0.2), blink=4.9 < lt < 5.02, wag=lt * 10, mouth=False, ground=FLOOR_SH)
    if attached:
        circ(d, (mouth[0] + 6, mouth[1]), 10, P_["band_g"], INK, 4)
    hx = dxp - 150 * ds
    exclaim(d, hx, 1690 - 240 * ds - 110, 0.8 * e_back(seg(lt, 3.6, 3.85), 3) * (1 - seg(lt, 4.5, 4.7)))
    shake = 4 * tugp
    return img, (1.0, W / 2, H / 2, shake)


def strap_angle(lt):
    a = -55 * e_back(seg(lt, 0.5, 0.8))
    a = lerp(a, 0, e_out(seg(lt, 1.6, 1.85)))
    a += -55 * e_back(seg(lt, 2.5, 2.8))
    return a + 8 * wob(lt, 1.85, 1.0, 5, 9)


def s_ayakkabi(t):
    lt = t - 23
    img = ROOM.copy()
    d = ImageDraw.Draw(img)
    d.ellipse([150, 1610, 950, 1690], fill=FLOOR_SH)
    # ayakkabı
    d.rounded_rectangle([170, 1560, 920, 1650], radius=40, fill=P_["sole"], outline=INK, width=7)
    d.rounded_rectangle([220, 1250, 700, 1590], radius=120, fill=P_["shoe"], outline=INK, width=7)
    d.ellipse([480, 1370, 920, 1600], fill=P_["shoe"], outline=INK, width=7)
    d.rectangle([300, 1420, 640, 1585], fill=P_["shoe"])
    d.ellipse([260, 1232, 560, 1300], fill=P_["shoe_d"], outline=INK, width=6)
    d.line([(190, 1600), (900, 1600)], fill=P_["shoe_d"], width=6)
    # halkalı yama
    d.rounded_rectangle([660, 1345, 800, 1445], radius=14, fill=P_["band_o"], outline=INK, width=5)
    for yy in range(1360, 1440, 18):
        for xx in range(672, 792, 18):
            d.arc([xx - 7, yy - 6, xx + 7, yy + 8], 180, 360, fill=P_["band_o_d"], width=3)
    # kayış
    a = math.radians(strap_angle(lt))
    piv, L, hh = (420, 1395), 400, 46
    ca, sa = math.cos(a), math.sin(a)

    def R(px, py):
        return (piv[0] + px * ca - py * sa, piv[1] + px * sa + py * ca)
    if a < math.radians(-6):
        d.polygon([R(240, hh - 14), R(L, hh - 14), R(L, hh + 8), R(240, hh + 8)], fill=P_["band_g"], outline=INK, width=4)
    d.polygon([R(0, -hh), R(L, -hh), R(L, hh), R(0, hh)], fill=P_["collar_blue"], outline=INK, width=6)
    circ(d, R(L, 0), hh - 3, P_["collar_blue"], INK, 6)
    d.polygon([R(L - 6, -hh + 6), R(L + 4, -hh + 6), R(L + 4, hh - 6), R(L - 6, hh - 6)], fill=P_["collar_blue"])
    circ(d, piv, 16, P_["white"], INK, 5)
    # "cırrt" çizgileri
    for t0 in (0.5, 2.5):
        if t0 < lt < t0 + 0.45:
            k = seg(lt, t0, t0 + 0.45)
            tip = R(L + 40, 30)
            for j in range(3):
                yy = tip[1] - 50 + j * 50
                xx = tip[0] + 20 + 40 * k
                d.line([(xx, yy), (xx + 22, yy - 14), (xx + 44, yy + 6), (xx + 66, yy - 8)], fill=INK, width=7)
    if 1.6 < lt < 2.0:
        sparkle(d, 860, 1300, 0.6 * e_back(seg(lt, 1.75, 1.9)) * (1 - seg(lt, 1.9, 2.0)))
    zoom = 1 + 0.06 * e_io(seg(lt, 0, 3.5))
    return img, (zoom, 540, 1420, 0.0)


DOG6 = (620, 1720, 1.25)


def s_son(t):
    lt = t - 26.5
    camx = 2600
    img = compose(camx, t=t)
    d = ImageDraw.Draw(img)
    x, y, s = DOG6
    bush(d, 1010, 1600, 0.9, 0 if lt >= 0.4 else 1)
    upm, sqm = hop(lt, 2.1, 0.36, 50)
    man(d, 300, 1650 - upm, 1.0, 1, sq=sqm, happy=1.0, gy=1650, ground=P_["path_d"])
    upd, sqd = hop(lt, 2.0, 0.36, 60)
    landed = lt >= 0.85
    look = (1.0, 0.0) if lt < 1.0 else (0.2, 0.7)
    dog(d, x, y - upd, s, 1, sq=sqd + wob(lt, 0.85, 0.1, 4, 7), collar="blue", look=look,
        blink=1.3 < lt < 1.45, wag=lt * 10, gy=y, collar_burr=landed, ground=P_["path_d"])
    if 0.4 <= lt < 0.85:
        p = e_io(seg(lt, 0.4, 0.85))
        st = bush_burr_pt(1010, 1600, 0.9, 0)
        en = dog_pt(x, y, s, 1, COLLAR_PT)
        pos = lerp2(st, en, p)
        burr(d, pos[0], pos[1] + 60 * math.sin(math.pi * p), 21)
    if landed and lt < 1.3:
        en = dog_pt(x, y, s, 1, COLLAR_PT)
        k = seg(lt, 0.85, 1.3)
        for ang in (-0.6, 0.0, 0.6):
            r0, r1 = 34 + 30 * k, 50 + 40 * k
            d.line([(en[0] - r0 * math.cos(ang), en[1] + r0 * math.sin(ang)),
                    (en[0] - r1 * math.cos(ang), en[1] + r1 * math.sin(ang))], fill=INK, width=6)
    sparkle(d, 960, 1280 - upd, 0.85 * e_back(seg(lt, 2.3, 2.55), 3) * (1 - seg(lt, 3.1, 3.4)))
    fg(img, camx)
    zoom = 1 + 0.3 * e_io(seg(lt, 0.2, 1.4))
    return img, (zoom, 700, 1480, 0.0)


SCENES = [(0.0, 3.0, s_hook), (3.0, 8.0, s_yuruyus), (8.0, 12.0, s_ev), (12.0, 17.0, s_mikro),
          (17.0, 23.0, s_atolye), (23.0, 26.5, s_ayakkabi), (26.5, 30.0, s_son)]
TRANS = {3.0: ("wipe", None), 8.0: ("dip", P_["text_bg"]), 12.0: ("cut", None), 17.0: ("wipe", None),
         23.0: ("dip", P_["text_bg"]), 26.5: ("wipe", None)}
TW = 0.2

TEXTS = [
    (0.3, 2.85, "Neden çıkmıyorlar?", "big"),
    (3.3, 7.8, "1940’lar, İsviçre dağları.", "big"),
    (8.3, 11.85, "Pıtraklar inatla yapışıyordu.", "big"),
    (14.3, 16.85, "Mikroskopla baktı: minik kancalar!", "big"),
    (17.3, 22.8, "Kancalı ve halkalı iki bant yaptı.", "big"),
    (20.3, 22.8, "1955’te patent aldı.", "small"),
    (23.4, 31.0, "Bugün adı: cırt cırt!", "big"),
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
    pad = 40 if kind == "big" else 26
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
            y = int(300 - (1 - e_back(p, 2.2)) * 70)
        else:
            x = 60
            y = int(700 - (1 - e_back(p)) * 40)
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
def _frame_img(t):
    return frame(t)


def onizleme(times=None, name="onizleme.png", cols=6, tw=216, th=384):
    if times is None:
        times = []
        for a, b, _ in SCENES:
            times += [a + 0.25 if a > 0 else 0.5, (a + b) / 2]
        for bnd in TRANS:
            times += [bnd - 0.1, bnd + 0.1]
        times += [1.3, 2.6, 10.0, 11.5, 15.5, 20.5, 21.5, 24.0, 28.0, 29.3]
        times = sorted(set(round(x, 2) for x in times))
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
    sheet.save(DIR / name)
    print(name, "yazıldı")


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


def fx_tock(f=900):
    n = int(0.08 * SR)
    e = env(n, 0.001, 60)
    s = [(math.sin(2 * math.pi * f * i / SR) + 0.3 * math.sin(2 * math.pi * f * 2.7 * i / SR)) * e[i] for i in range(n)]
    return lp(s, 3500)


def fx_stretch(dur=0.8, f0=220, f1=520):
    n = int(dur * SR)
    fr = [lerp(f0, f1, (i / n) ** 1.3) * (1 + 0.03 * math.sin(2 * math.pi * 11 * i / SR)) for i in range(n)]
    e = [min(1.0, i / (0.08 * SR)) * min(1.0, (n - i) / (0.04 * SR)) for i in range(n)]
    return lp([v * g for v, g in zip(osc(fr, ((1, 1.0), (2, 0.4), (3, 0.2))), e)], 1600)


def fx_rip(dur=0.45, seed=4):
    """Cırrt: hızlı darbeli, filtreli gürültü."""
    rnd = random.Random(seed)
    n = int(dur * SR)
    raw = [rnd.uniform(-1, 1) for _ in range(n)]
    low = lp(list(raw), 500, 1)
    band = lp([a - b for a, b in zip(raw, low)], 3200)
    out = []
    for i in range(n):
        u = i / n
        am = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * 55 * i / SR)) ** 3
        e = min(1.0, u / 0.05) * (1 - u) ** 0.6
        out.append(band[i] * am * e * 2.6)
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
    rnd = random.Random(11)

    def add(t0, sig, vol):
        i0 = int(t0 * SR)
        for j, v in enumerate(sig):
            if 0 <= i0 + j < NS:
                buf[i0 + j] += v * vol

    beat = 60 / 116
    bar = 4 * beat
    prog = [(48, (0, 4, 7)), (57, (0, 3, 7)), (53, (0, 4, 7)), (55, (0, 4, 7))]
    melody_pat = [0, 1, 2, 1, None, 2, 0, None]
    t, b = 0.0, 0
    while t < DUR:
        root, tri = prog[b % 4]
        for k in range(4):
            bt = t + k * beat
            if bt >= DUR:
                break
            if k in (0, 2):
                n = int(beat * 1.5 * SR)
                f = midi(root - 12 + (7 if k == 2 else 0))
                sig = lp([v * g for v, g in zip(osc([f] * n, ((1, 1.0), (2, 0.25), (3, 0.11))),
                                                env(n, 0.01, 3.0, 0.05))], 700)
                add(bt, sig, 0.55)
            if k == 0:
                n = int(0.12 * SR)
                fr = [lerp(110, 48, (i / n) ** 0.5) for i in range(n)]
                add(bt, lp([v * g for v, g in zip(osc(fr, SOFT), env(n, 0.002, 25))], 400), 0.3)
            for h in range(2):
                ht = bt + h * beat / 2
                if h == 1:
                    m = int(0.03 * SR)
                    nz = [rnd.uniform(-1, 1) for _ in range(m)]
                    low = lp(list(nz), 2000)
                    e = env(m, 0.002, 60)
                    add(ht, [(a - c) * g for a, c, g in zip(nz, low, e)], 0.06)
                if ht < 29.0:
                    step = melody_pat[(k * 2 + h + b) % 8]
                    if step is not None and rnd.random() < 0.85:
                        f = midi(root + 12 + tri[step] + (12 if rnd.random() < 0.3 else 0))
                        n = int(0.28 * SR)
                        sig = lp([v * g for v, g in zip(osc([f] * n, ((1, 1.0), (2, 0.4), (3, 0.15))),
                                                        env(n, 0.005, 9))], 2600)
                        add(ht, sig, 0.22)
        t += bar
        b += 1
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

    for a, _, _, kind in TEXTS:
        if a < DUR:
            add(a, fx_pop(700 if kind == "big" else 900), 0.26)
    # 1 hook
    add(0.35, fx_swoosh(0.5, 1), 0.6)
    add(0.9, fx_tock(1200), 0.3)
    add(0.95, fx_stretch(0.8, 200, 480), 0.4)
    add(1.75, fx_boing(150, 0.8), 0.6)
    add(1.95, fx_pop(480), 0.5)
    add(2.35, fx_pop(1000), 0.2)
    # 2 yürüyüş
    for k in range(int(5.0 / 0.27)):
        add(3.0 + k * 0.27, fx_tock(500 + (k % 2) * 120), 0.1)
    for te, bi, who, idx, slot in EV2:
        t0 = 3.0 + te - 0.2
        add(t0, fx_hop(320 + 40 * slot, 760), 0.3)
        add(t0 + FLY, fx_pop(560 + 120 * slot), 0.45)
    # 3 ev
    for k in range(6):
        pk = 8.0 + 0.35 + 0.5 * k
        add(pk, fx_tock(1100), 0.22)
        if k < 5:
            add(pk + 0.15, fx_pop(650), 0.35)
            add(pk + 0.5, fx_chime([2093], 0.1, 0.3), 0.08)
    add(11.25, fx_boing(170, 0.7), 0.45)
    # 4 mikroskop
    for k in range(3):
        add(12.4 + 0.15 * k, fx_tock(1500), 0.16)
    add(13.75, fx_swoosh(0.6, 3), 0.55)
    add(14.3, fx_chime([1047, 1568], 0.1, 0.8), 0.14)
    add(14.85, fx_pop(800), 0.3)
    for k in range(2):
        add(15.0 + k / 1.1, fx_stretch(0.45, 260, 340), 0.25)
    # 5 atölye
    add(17.95, fx_pop(520), 0.55)
    add(18.4, fx_hop(260, 600), 0.3)
    for k in range(4):
        add(19.1 + k * 0.22, fx_tock(600), 0.12)
    add(19.15, fx_pop(900), 0.25)
    for k in range(3):
        add(19.4 + k / 1.4, fx_stretch(0.5, 200, 330), 0.3)
    add(20.6, fx_boing(120, 0.6), 0.35)
    add(21.5, fx_hop(300, 820), 0.4)
    add(21.65, fx_chime([1319, 1568, 2093], 0.08, 0.8), 0.16)
    # 6 ayakkabı
    add(23.5, fx_rip(0.4, 4), 0.45)
    add(24.6, fx_pop(420), 0.45)
    add(25.5, fx_rip(0.4, 5), 0.45)
    # 7 son
    add(26.9, fx_swoosh(0.5, 9), 0.4)
    add(27.35, fx_pop(600), 0.45)
    add(27.8, fx_pop(1000), 0.2)
    add(28.5, fx_hop(300, 760), 0.4)
    add(28.8, fx_chime([1047, 1319, 1568, 2093], 0.07, 0.8), 0.2)
    return buf


def ses():
    mu = music()
    fx = effects()
    mix = [m * 0.42 + f for m, f in zip(mu, fx)]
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
    if arg == "kareler":
        onizleme([float(x) for x in sys.argv[2:]], "kontrol.png", 3, 360, 640)
