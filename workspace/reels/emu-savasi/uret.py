"""Emu Savaşı: 30 sn dilsiz Short üretici.
Kullanım: python uret.py onizleme | ses | video
"""
import math
import random
import struct
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 30.0
DIR = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_BIG = ImageFont.truetype(FONT, 84)
F_SMALL = ImageFont.truetype(FONT, 44)
F_MARK = ImageFont.truetype(FONT, 140)
F_DIGIT = ImageFont.truetype(FONT, 150)

SKY = (135, 200, 235)
SKY2 = (250, 200, 140)
FIELD = (232, 190, 80)
FIELD_D = (200, 150, 50)
EMU = (95, 78, 62)
EMU_D = (60, 48, 38)
EMU_NECK = (70, 90, 120)
KHAKI = (150, 130, 80)
KHAKI_D = (110, 95, 55)
SKIN = (235, 190, 150)
HELMET = (85, 95, 60)
TRUCK = (80, 105, 60)
TRUCK_D = (55, 75, 40)
GUN = (40, 40, 45)
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
HORIZON = 1150

SCENES = [  # (başlangıç, bitiş, fonksiyon adı)
    (0.0, 3.0, "s_hook"),
    (3.0, 7.0, "s_tarla"),
    (7.0, 11.0, "s_kamyon"),
    (11.0, 15.0, "s_ates"),
    (15.0, 19.0, "s_kovala"),
    (19.0, 23.0, "s_sayac"),
    (23.0, 26.5, "s_geri"),
    (26.5, 30.0, "s_son"),
]

TEXTS = [  # (başlangıç, bitiş, metin)
    (0.3, 7.0, "1932. Avustralya, emulara savaş açtı."),
    (7.4, 14.5, "Makineli tüfeklerle."),
    (19.3, 23.0, "Binlerce mermi."),
    (23.3, 26.5, "Asker geri çekildi."),
    (27.0, 30.0, "Emular kazandı."),
]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


# ---------- Fon ----------
def make_bg(sky=SKY, horizon=HORIZON, seed=1):
    img = Image.new("RGB", (W, H), sky)
    d = ImageDraw.Draw(img)
    d.rectangle([0, horizon, W, H], fill=FIELD)
    rnd = random.Random(seed)
    for _ in range(260):
        x = rnd.randint(0, W)
        y = rnd.randint(horizon + 10, H)
        h = 18 + (y - horizon) * 0.06
        d.line([x, y, x + rnd.randint(-4, 4), y - h], fill=FIELD_D, width=4)
    d.ellipse([820, 220, 980, 380], fill=(255, 235, 120))
    return img


BG = make_bg()
BG_SUNSET = make_bg(sky=SKY2, seed=2)


# ---------- Karakterler ----------
def emu(d, x, y, s=1.0, face=1, phase=0.0, peck=0.0, helmet=False, run=False, look=0.0):
    """x,y = ayakların zemine değdiği orta nokta. face=1 sağa bakar. look>0 başı kameraya çevirir."""
    leg = 150 * s
    bw, bh = 170 * s, 120 * s
    by = y - leg - bh * 0.4
    # bacaklar
    sw = math.sin(phase) * (40 * s if run else 6 * s)
    for k, off in ((1, -25), (-1, 15)):
        hx = x + off * s * face
        fx = hx + sw * k
        d.line([hx, by + bh * 0.3, fx, y], fill=EMU_D, width=max(3, int(12 * s)))
        d.line([fx, y, fx + 28 * s * face, y], fill=EMU_D, width=max(3, int(9 * s)))
    # gövde (tüylü oval)
    d.ellipse([x - bw / 2, by - bh / 2, x + bw / 2, by + bh / 2], fill=EMU)
    tail = x - (bw / 2) * face  # kuyruk tüyü, arka tarafta
    d.ellipse([tail - 40 * s, by - bh / 2 + 10 * s, tail + 40 * s, by + bh / 2 - 15 * s], fill=EMU_D)
    # boyun: gövde önünden yukarı veya (peck) aşağı
    nx0 = x + bw * 0.35 * face
    ny0 = by - bh * 0.2
    up = (nx0 + 30 * s * face, by - 210 * s)
    down = (nx0 + 120 * s * face, y - 15 * s)
    hx = lerp(up[0], down[0], peck)
    hy = lerp(up[1], down[1], peck)
    mx = lerp(nx0 + 10 * s * face, nx0 + 80 * s * face, peck)
    my = lerp(ny0 - 100 * s, ny0, peck)
    d.line([nx0, ny0, mx, my, hx, hy], fill=EMU_NECK, width=max(4, int(26 * s)), joint="curve")
    head(d, hx, hy, s, face, helmet, look)


def head(d, hx, hy, s, face, helmet=False, look=0.0):
    r = 36 * s
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=EMU_NECK)
    if look > 0.5:  # kameraya bakış: iki göz, ortada gaga
        for ex in (-14, 14):
            d.ellipse([hx + ex * s - 9 * s, hy - 14 * s, hx + ex * s + 9 * s, hy + 4 * s], fill=WHITE)
            d.ellipse([hx + ex * s - 4 * s, hy - 8 * s, hx + ex * s + 4 * s, hy], fill=BLACK)
        d.polygon([(hx - 12 * s, hy + 8 * s), (hx + 12 * s, hy + 8 * s), (hx, hy + 30 * s)], fill=(60, 55, 50))
    else:
        d.polygon([(hx + r * 0.6 * face, hy - 6 * s), (hx + (r + 38 * s) * face, hy + 6 * s), (hx + r * 0.6 * face, hy + 16 * s)], fill=(60, 55, 50))
        ex = hx + 10 * s * face
        d.ellipse([ex - 11 * s, hy - 18 * s, ex + 11 * s, hy + 4 * s], fill=WHITE)
        d.ellipse([ex - 3 * s + 3 * s * face, hy - 12 * s, ex + 5 * s + 3 * s * face, hy - 2 * s], fill=BLACK)
    if helmet:
        helmet_shape(d, hx, hy - r * 0.55, s * 1.05)


def helmet_shape(d, cx, cy, s, tilt=0):
    # Düz geniş kenarlı askerî kask: yarım daire + yassı kenar
    d.chord([cx - 46 * s, cy - 40 * s, cx + 46 * s, cy + 36 * s], 180, 360, fill=HELMET)
    d.ellipse([cx - 66 * s, cy - 6 * s + tilt, cx + 66 * s, cy + 10 * s - tilt], fill=HELMET)
    d.line([cx - 66 * s, cy + 2 * s, cx + 66 * s, cy + 2 * s], fill=(60, 68, 40), width=max(2, int(4 * s)))


def soldier(d, x, y, s=1.0, face=1, phase=0.0, walk=False, slump=0.0, binoc=False, aim=False, no_helmet=False):
    leg = 120 * s
    tw, th = 90 * s, 150 * s
    hip = y - leg
    sh = hip - th
    sw = math.sin(phase) * (22 * s if walk else 0)
    for k in (1, -1):
        d.line([x + k * 18 * s, hip, x + k * 18 * s + sw * k, y], fill=KHAKI_D, width=int(26 * s))
        fx = x + k * 18 * s + sw * k
        d.ellipse([fx - 18 * s if face > 0 else fx - 40 * s, y - 10 * s, fx + 40 * s if face > 0 else fx + 18 * s, y + 8 * s], fill=BLACK)
    lean = slump * 30 * s * face
    d.rounded_rectangle([x - tw / 2 + lean, sh + slump * 20 * s, x + tw / 2 + lean, hip + 10 * s], radius=int(20 * s), fill=KHAKI)
    d.line([x - tw / 2 + lean, hip - 20 * s, x + tw / 2 + lean, hip - 20 * s], fill=KHAKI_D, width=int(10 * s))
    hr = 40 * s
    hx = x + lean + (10 * s * face if not slump else 25 * s * face)
    hy = sh - hr * 0.8 + slump * 45 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=SKIN)
    # göz
    ex = hx + 18 * s * face
    if slump > 0.5:
        d.line([ex - 8 * s, hy, ex + 8 * s, hy + 3 * s], fill=BLACK, width=int(5 * s))
    elif not binoc:
        d.ellipse([ex - 6 * s, hy - 8 * s, ex + 6 * s, hy + 4 * s], fill=BLACK)
    if binoc:
        bx = hx + 42 * s * face
        d.rectangle([bx - 14 * s, hy - 22 * s, bx + 14 * s, hy + 8 * s], fill=BLACK)
        d.line([x + lean + 30 * s * face, sh + 30 * s, bx, hy + 10 * s], fill=KHAKI, width=int(22 * s))
    elif aim:
        d.line([x + lean, sh + 40 * s, x + lean + 60 * s * face, sh + 80 * s], fill=KHAKI, width=int(22 * s))
    else:
        arm_end = (x + lean + 20 * s * face + slump * 20 * s * face, hip + 10 * s + slump * 25 * s)
        d.line([x + lean, sh + 30 * s, arm_end[0], arm_end[1]], fill=KHAKI, width=int(22 * s))
    if not no_helmet:
        helmet_shape(d, hx, hy - hr * 0.5, s * 0.95)


def machine_gun(d, x, y, s=1.0, face=1, wobble=0.0, flash=False):
    # sehpa
    d.line([x, y - 70 * s, x - 50 * s, y], fill=GUN, width=int(8 * s))
    d.line([x, y - 70 * s, x + 50 * s, y], fill=GUN, width=int(8 * s))
    ang = wobble
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(px, py):
        return (x + (px * ca - py * sa) * face, y - 75 * s + (px * sa + py * ca))
    body = [rot(-60 * s, -22 * s), rot(60 * s, -22 * s), rot(60 * s, 22 * s), rot(-60 * s, 22 * s)]
    d.polygon(body, fill=GUN)
    d.line([rot(60 * s, -4 * s), rot(170 * s, -4 * s)], fill=GUN, width=int(14 * s))
    d.ellipse([rot(-30 * s, 22 * s)[0] - 18 * s, rot(-30 * s, 22 * s)[1], rot(-30 * s, 22 * s)[0] + 18 * s, rot(-30 * s, 22 * s)[1] + 36 * s], fill=(70, 70, 70))
    if flash:
        tx, ty = rot(185 * s, -4 * s)
        pts = []
        for i in range(10):
            a = i * math.pi / 5
            rr = (55 if i % 2 == 0 else 22) * s
            pts.append((tx + math.cos(a) * rr + 20 * s * face, ty + math.sin(a) * rr))
        d.polygon(pts, fill=(255, 220, 60))


def truck(d, x, y, s=1.0, face=1, bounce=0.0, wheel_phase=0.0):
    """x = kamyon ortası, y = tekerlek altı."""
    by = y - 60 * s - bounce
    L = 520 * s
    # kasa
    if face > 0:
        d.rectangle([x - L / 2, by - 140 * s, x + 80 * s, by], fill=TRUCK)
        d.rectangle([x + 90 * s, by - 230 * s, x + L / 2, by], fill=TRUCK_D)
        d.rectangle([x + 130 * s, by - 205 * s, x + L / 2 - 20 * s, by - 130 * s], fill=(180, 220, 240))
    else:
        d.rectangle([x - 80 * s, by - 140 * s, x + L / 2, by], fill=TRUCK)
        d.rectangle([x - L / 2, by - 230 * s, x - 90 * s, by], fill=TRUCK_D)
        d.rectangle([x - L / 2 + 20 * s, by - 205 * s, x - 130 * s, by - 130 * s], fill=(180, 220, 240))
    for wx in (x - L / 2 + 100 * s, x + L / 2 - 100 * s):
        r = 60 * s
        wy = y - r - bounce * 0.3
        d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=BLACK)
        d.ellipse([wx - r * 0.45, wy - r * 0.45, wx + r * 0.45, wy + r * 0.45], fill=(130, 130, 130))
        a = wheel_phase
        d.line([wx, wy, wx + math.cos(a) * r * 0.45, wy + math.sin(a) * r * 0.45], fill=BLACK, width=int(6 * s))
    return by


# ---------- Yazı ----------
def wrap(text, font, maxw, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def draw_text(img, t):
    d = ImageDraw.Draw(img)
    for a, b, txt in TEXTS:
        if a <= t < b:
            k = ease((t - a) / 0.25)
            lines = wrap(txt, F_BIG, 940, d)
            y = 260 - (1 - k) * 40
            for ln in lines:
                tw = d.textlength(ln, font=F_BIG)
                d.text(((W - tw) / 2, y), ln, font=F_BIG, fill=WHITE, stroke_width=8, stroke_fill=BLACK)
                y += 105


def small_label(d, txt, x, y):
    tw = d.textlength(txt, font=F_SMALL)
    d.rounded_rectangle([x - tw / 2 - 24, y - 12, x + tw / 2 + 24, y + 62], radius=20, fill=(0, 0, 0))
    d.text((x - tw / 2, y), txt, font=F_SMALL, fill=WHITE)


# ---------- Sahneler (t = sahne içi süre) ----------
def s_hook(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    soldier(d, 260, 1500, 1.6, 1, binoc=True)
    soldier(d, 520, 1560, 1.6, 1, binoc=True)
    k = ease((t - 0.8) / 0.8)
    hx = lerp(W + 200, 860, k)
    hy = 1020 + math.sin(t * 3) * 10
    if k > 0:
        d.line([hx + 40, hy + 40, W + 100, hy + 400], fill=EMU_NECK, width=70)
        head(d, hx, hy, 3.2, -1)
    if t > 2.2:
        pop = min(1.0, (t - 2.2) / 0.15)
        for sx in (290, 550):
            d.text((sx, 930 - pop * 30), "!", font=F_MARK, fill=(230, 40, 40), stroke_width=6, stroke_fill=WHITE)
    return img


EMU_FIELD = [(160, 1330, 0.8), (420, 1300, 0.7), (720, 1340, 0.85), (950, 1310, 0.7),
             (280, 1560, 1.0), (620, 1600, 1.05), (900, 1580, 0.95)]


def s_tarla(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    # yenmiş alanlar (boşalan tarla lekeleri)
    for i, (x, y, s) in enumerate(EMU_FIELD):
        r = 60 + t * 25
        d.ellipse([x + 60 * s - r, y - 20, x + 60 * s + r, y + 30], fill=(190, 160, 90))
    for i, (x, y, s) in enumerate(EMU_FIELD):
        pk = (math.sin(t * 5 + i * 1.7) + 1) / 2
        emu(d, x, y, s, 1 if i % 2 == 0 else -1, peck=ease(pk))
    if t > 0.3:
        small_label(d, "Batı Avustralya", W / 2, 520)
    return img


def s_kamyon(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    k = ease(t / 1.5)
    tx = lerp(-400, 300, k)
    truck(d, tx, 1500, 1.0, 1, bounce=0 if k >= 1 else abs(math.sin(t * 12)) * 8, wheel_phase=t * 10 * (1 - k))
    # askerler sırayla atlar
    for i, ox in enumerate((560, 740, 900)):
        st = 1.6 + i * 0.45
        if t > st:
            j = ease((t - st) / 0.35)
            sx = lerp(tx + 60, ox, j)
            sy = lerp(1380, 1620, j) - math.sin(j * math.pi) * 120
            soldier(d, sx, sy, 1.0, 1)
    for i, (gx, st) in enumerate(((640, 3.0), (980, 3.3))):
        if t > st:
            j = ease((t - st) / 0.3)
            machine_gun(d, gx, lerp(1450, 1630, j), 0.9, 1)
    # uzaktaki emular
    for i, (x, s) in enumerate(((820, 0.45), (960, 0.4), (700, 0.38))):
        emu(d, x, 1240, s, -1, peck=ease((math.sin(t * 4 + i) + 1) / 2))
    return img


def s_ates(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    fire = 1.5 <= t <= 3.2
    flash = fire and int(t * 15) % 2 == 0
    for i, (sx, gx, y) in enumerate(((120, 260, 1660), (120, 260, 1420))):
        soldier(d, sx, y, 0.9, 1, aim=True)
        machine_gun(d, gx, y, 0.9, 1, wobble=(math.sin(t * 60) * 0.04 if fire else 0), flash=flash)
    # emular: önce gagalıyor, sonra her yöne dağılıyor
    centers = [(700, 1350), (820, 1450), (900, 1300), (760, 1560), (950, 1520), (640, 1480)]
    dirs = [(-0.4, -1), (1, -0.3), (0.6, -1), (-0.2, 1), (1, 0.6), (1, -1)]
    for i, ((x, y), (dx, dy)) in enumerate(zip(centers, dirs)):
        if t < 1.5:
            emu(d, x, y, 0.65, -1, peck=ease((math.sin(t * 5 + i) + 1) / 2))
        else:
            u = (t - 1.5)
            px, py = x + dx * u * 420, y + dy * u * 160
            face = 1 if dx > 0 else -1
            for m in range(3):
                d.line([px - face * (90 + m * 30), py - 120 - m * 30, px - face * (160 + m * 30), py - 120 - m * 30], fill=WHITE, width=6)
            emu(d, px, py, 0.65, face, phase=t * 25, run=True)
    if 1.3 < t < 2.0:
        d.text((560, 1050), "!", font=F_MARK, fill=(230, 40, 40), stroke_width=6, stroke_fill=WHITE)
    return img


def s_kovala(t):
    img = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(img)
    d.ellipse([820, 220, 980, 380], fill=(255, 235, 120))
    scroll = t * 900
    # engebeli zemin
    def gy(x):
        return 1500 + 40 * math.sin((x + scroll) / 120) + 25 * math.sin((x + scroll) / 47)
    pts = [(x, gy(x)) for x in range(0, W + 20, 20)] + [(W, H), (0, H)]
    d.polygon(pts, fill=FIELD)
    rnd = random.Random(3)
    for _ in range(120):
        bx = (rnd.randint(0, 3000) - scroll) % (W + 100) - 50
        by = gy(bx) + rnd.randint(20, 400)
        d.line([bx, by, bx, by - 25], fill=FIELD_D, width=4)
    # emular önde kaçıyor
    for i, ex in enumerate((720, 880, 1000)):
        ex2 = ex + math.sin(t * 2 + i) * 30
        emu(d, ex2, gy(ex2) + 20 + i * 40, 0.6, 1, phase=t * 28 + i, run=True)
    # kamyon zıplıyor
    tx = 330
    bounce = abs(math.sin(t * 9)) * 45
    tilt = math.sin(t * 9) * 0.08
    by = truck(d, tx, gy(tx) + 60, 1.0, 1, bounce=bounce, wheel_phase=t * 20)
    soldier(d, tx - 150, by + 10, 0.9, 1, aim=True)
    firing = int(t * 10) % 3 != 0
    machine_gun(d, tx - 30, by + 5, 0.9, 1, wobble=math.sin(t * 23) * 0.14 + tilt, flash=firing and int(t * 20) % 2 == 0)
    # toz bulutları
    for k in range(4):
        r = 30 + k * 18
        cx = tx - 260 - k * 70
        d.ellipse([cx - r, gy(cx) + 20 - r, cx + r, gy(cx) + 20 + r], fill=(225, 205, 160))
    return img


def s_sayac(t):
    img = Image.new("RGB", (W, H), (60, 70, 55))
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    # yağan ve yığılan kovanlar
    pile = 1920 - min(1.0, t / 4) * 420
    d.rectangle([0, pile, W, H], fill=(200, 160, 60))
    for i in range(240):
        sx = rnd.randint(0, W)
        start = rnd.uniform(-1.5, 4.0)
        u = t - start
        if u < 0:
            continue
        y = -60 + u * 1500
        rest = rnd.uniform(pile, H)
        if y > rest:
            y = rest
        a = rnd.uniform(0, math.pi)
        dx, dy = math.cos(a + u * 6) * 26, math.sin(a + u * 6) * 26
        d.line([sx - dx, y - dy, sx + dx, y + dy], fill=(230, 185, 70), width=14)
        d.line([sx + dx * 0.7, y + dy * 0.7, sx + dx, y + dy], fill=(150, 110, 40), width=14)
    # sayaç kutusu: haneler hep döner, sayı okunmaz
    bx0, by0, bw, bh = 140, 820, 800, 280
    d.rounded_rectangle([bx0 - 20, by0 - 20, bx0 + bw + 20, by0 + bh + 20], radius=30, fill=(30, 30, 30))
    n = 5
    cw = bw / n
    for i in range(n):
        speed = 6 + i * 9
        x0 = bx0 + i * cw + 10
        cell = Image.new("RGB", (int(cw - 20), bh), (240, 240, 230))
        cd = ImageDraw.Draw(cell)
        roll = (t * speed) % 1.0
        dg = int(t * speed + i * 3) % 10
        for k, off in ((0, -roll), (1, 1 - roll)):
            ty = bh / 2 + off * bh - 90
            cd.text(((cw - 20) / 2 - 45, ty), str((dg + k) % 10), font=F_DIGIT, fill=BLACK)
        # bulanıklık şeritleri
        for sline in range(6):
            yy = 20 + ((sline * 47 + t * speed * 200) % (bh - 40))
            cd.line([10, yy, cw - 30, yy], fill=(160, 160, 160), width=4)
        img.paste(cell, (int(x0), by0))
    return img


def s_geri(t):
    img = BG_SUNSET.copy()
    d = ImageDraw.Draw(img)
    truck(d, 420 - t * 40, 1420, 0.8, -1)
    for i, x0 in enumerate((620, 800, 960)):
        x = x0 - t * 110
        soldier(d, x, 1640 + i * 20, 1.0, -1, phase=t * 6 + i, walk=True, slump=1.0,
                no_helmet=(i == 2 and t > 1.5))
    if t > 1.5:
        # düşen kask
        u = min(1.0, (t - 1.5) / 0.4)
        x = 960 - 1.5 * 110
        helmet_shape(d, x + 40 + u * 60, lerp(1400, 1650, u * u), 0.95, tilt=u * 4)
    # uzakta duran emular
    for i, x in enumerate((880, 990)):
        emu(d, x, 1260, 0.45, -1)
    return img


def s_son(t):
    img = BG_SUNSET.copy()
    d = ImageDraw.Draw(img)
    # arka plandaki emular keyifle tarlada
    for i, (x, y, s) in enumerate(((150, 1260, 0.45), (330, 1240, 0.4), (760, 1250, 0.42), (950, 1270, 0.45))):
        emu(d, x, y, s, 1 if i % 2 else -1, peck=ease((math.sin(t * 4 + i) + 1) / 2))
    # tepe
    d.ellipse([140, 1520, 940, 2100], fill=(215, 170, 70))
    look = 1.0 if t > 2.6 else 0.0
    emu(d, 540, 1600, 1.7, 1, helmet=True, look=look)
    return img


# ---------- Çıktı ----------
def frame(t):
    for a, b, name in SCENES:
        if a <= t < b or (name == "s_son" and t >= a):
            img = globals()[name](t - a)
            break
    draw_text(img, t)
    return img


def onizleme():
    times = [2.6, 5.0, 9.0, 12.8, 17.0, 20.5, 25.0, 29.5]
    thumbs = [frame(t).resize((270, 480)) for t in times]
    sheet = Image.new("RGB", (270 * 4 + 50, 480 * 2 + 30), WHITE)
    for i, th in enumerate(thumbs):
        sheet.paste(th, (10 + (i % 4) * 280, 10 + (i // 4) * 490))
    sheet.save(DIR / "onizleme.png")
    print("onizleme.png yazıldı")


# ---------- Ses ----------
SR = 44100


def ses():
    n = int(SR * DUR)
    buf = [0.0] * n
    rnd = random.Random(11)

    def add(start, length, fn, vol=1.0):
        i0 = int(start * SR)
        for i in range(int(length * SR)):
            j = i0 + i
            if 0 <= j < n:
                buf[j] += fn(i / SR) * vol

    def tone(freq, dur, vol, kind="sq"):
        def f(x):
            env = math.exp(-x * 6) * min(1, x * 200)
            ph = (freq * x) % 1.0
            if kind == "sq":
                v = 1.0 if ph < 0.5 else -1.0
            elif kind == "tri":
                v = 4 * abs(ph - 0.5) - 1
            else:
                v = math.sin(2 * math.pi * freq * x)
            return v * env
        return f, dur, vol

    def noise(dur, decay):
        return lambda x: rnd.uniform(-1, 1) * math.exp(-x * decay)

    # Marş: 120 bpm; 0-23 sn ve 27-30 sn
    beat = 0.5
    bass_notes = [98, 98, 147, 147, 110, 110, 147, 131]
    mel = [392, 0, 392, 440, 494, 0, 440, 392, 330, 0, 392, 0, 294, 330, 392, 0]
    for b in range(int(23 / beat)):
        st = b * beat
        f, dur, v = tone(bass_notes[b % 8], 0.4, 0.22, "tri")
        add(st, dur, f, v)
        if b % 2 == 1:
            add(st, 0.12, noise(0.12, 30), 0.12)
        m = mel[b % 16]
        if m and st >= 3.0:
            f, dur, v = tone(m, 0.3, 0.07, "sq")
            add(st, dur, f, v)
    # Emu boing (0,8 sn): yükselen sinüs
    add(0.8, 0.5, lambda x: math.sin(2 * math.pi * (200 * x + 900 * x * x)) * math.exp(-x * 4), 0.35)
    # "!" tınısı
    for st in (2.2, 12.3):
        f, dur, v = tone(880, 0.25, 0.15, "sq")
        add(st, dur, f, v)
    # Kamyon motoru
    def engine(x):
        return (math.sin(2 * math.pi * 55 * x) + 0.5 * (1 if (38 * x) % 1 < 0.5 else -1)) * 0.5
    add(7.0, 1.6, engine, 0.18)
    add(15.0, 4.0, engine, 0.16)
    add(23.0, 3.0, lambda x: engine(x) * max(0, 1 - x / 3), 0.12)
    # Tüfek tıkırtısı
    for st, en in ((12.5, 14.2), (15.0, 19.0)):
        k = 0.0
        while st + k < en:
            if (st >= 15 and int((k) * 10) % 3 == 0):
                k += 0.075
                continue
            add(st + k, 0.05, noise(0.05, 70), 0.3)
            k += 0.075
    # Sayaç tikleri
    k = 19.0
    while k < 23.0:
        add(k, 0.02, lambda x: math.sin(2 * math.pi * 2500 * x) * math.exp(-x * 200), 0.2)
        k += 0.05
    # Hüzünlü inen notalar (geri çekilme)
    for i, fr in enumerate((392, 370, 349, 330)):
        dur = 0.6 if i < 3 else 1.2
        add(23.2 + i * 0.65, dur, lambda x, fr=fr, dur=dur: math.sin(2 * math.pi * fr * x * (1 - 0.01 * x)) * (0.6 + 0.4 * math.sin(2 * math.pi * 6 * x)) * min(1, x * 40) * max(0, 1 - x / dur), 0.18)
    # Kask düşüşü (24,5 sn): metalik tınlama
    add(24.9, 0.6, lambda x: (math.sin(2 * math.pi * 620 * x) + 0.6 * math.sin(2 * math.pi * 1550 * x)) * math.exp(-x * 7), 0.2)
    # Zafer akoru (27 sn) + son marş
    for fr in (262, 330, 392, 523):
        add(27.0, 2.8, lambda x, fr=fr: (1 if (fr * x) % 1 < 0.5 else -1) * math.exp(-x * 1.0) * min(1, x * 50), 0.06)
    add(29.1, 0.5, lambda x: math.sin(2 * math.pi * (300 * x + 600 * x * x)) * math.exp(-x * 5), 0.25)
    # Sonda yumuşak kapanış
    fade = int(0.4 * SR)
    for i in range(fade):
        buf[n - 1 - i] *= i / fade
    peak = max(abs(v) for v in buf) or 1.0
    g = 0.9 / peak
    with wave.open(str(DIR / "ses.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(v * g * 32767)) for v in buf))
    print("ses.wav yazıldı")


def video():
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(DIR / "ses.wav"),
           "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
           str(DIR / "video.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print("video.mp4 yazıldı, çıkış kodu", p.returncode)


if __name__ == "__main__":
    {"onizleme": onizleme, "ses": ses, "video": video}[sys.argv[1]]()
