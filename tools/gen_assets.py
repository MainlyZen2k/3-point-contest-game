"""Money Time: 3-Point Contest - generates ALL game assets from code.
Writes: assets/ (models, textures, fonts, sounds, data) and android/res icons.
Run:  python tools/gen_assets.py
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from genlib import (Obj, SR, envd, load_font, new_img, noise, noise_texture,
                    tone, vgrad, write_bitmap_font, write_wav)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
RES = os.path.join(ROOT, "android", "res")

def W(p, *dirs):
    d = os.path.join(ASSETS, *dirs)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, p)

# ---------------------------------------------------------------------------
# Catalogs (single source of truth -> items.json for the Java side)
# ---------------------------------------------------------------------------
JERSEYS = [
    ("jt_white",  "Home White",   0,   1, (238, 240, 244), (26, 34, 52),   "1"),
    ("jt_black",  "Blackout",     150, 1, (24, 26, 32),    (240, 200, 80), "7"),
    ("jt_red",    "Cardinal",     200, 1, (178, 34, 44),   (250, 250, 250), "23"),
    ("jt_blue",   "Royal Blue",   200, 1, (28, 62, 140),   (250, 210, 70), "3"),
    ("jt_green",  "Emerald",      250, 2, (16, 110, 74),   (245, 245, 245), "34"),
    ("jt_purple", "Voltage",      300, 2, (94, 44, 150),   (70, 230, 220), "8"),
    ("jt_ice",    "Ice Cold",     400, 3, (208, 226, 242), (40, 90, 130),  "11"),
    ("jt_gold",   "Money Gold",   500, 4, (222, 168, 48),  (34, 30, 24),   "50"),
]
SHOES = [
    ("st_white",  "Court Classic", 0,   1, (236, 236, 238), (212, 96, 40)),
    ("st_red",    "Fire Reds",     180, 1, (196, 44, 38),   (250, 250, 250)),
    ("st_blue",   "Ice Blues",     180, 1, (58, 110, 190),  (235, 245, 255)),
    ("st_black",  "Stealth",       220, 1, (34, 36, 40),    (230, 230, 235)),
    ("st_green",  "Lucky Greens",  250, 2, (30, 120, 70),   (245, 220, 90)),
    ("st_pink",   "Bubblegum",     300, 2, (232, 110, 170), (250, 250, 250)),
    ("st_orange", "Sunset Kicks",  280, 3, (235, 120, 40),  (60, 50, 70)),
    ("st_gold",   "Golden Grails", 500, 5, (218, 170, 60),  (50, 40, 30)),
]
ACCESSORIES = [
    ("hb_none",  "headband",  "No Headband", 0,   1, None),
    ("hb_red",   "headband",  "Red Band",    80,  1, (200, 50, 50)),
    ("hb_blue",  "headband",  "Blue Band",   80,  1, (50, 90, 200)),
    ("hb_gold",  "headband",  "Gold Band",   200, 2, (222, 176, 60)),
    ("hb_neon",  "headband",  "Neon Band",   300, 3, (60, 230, 190)),
    ("gl_none",  "glasses",   "No Glasses",  0,   1, None),
    ("gl_sport", "glasses",   "Court Specs", 150, 1, (40, 44, 52)),
    ("gl_shades","glasses",   "Rally Shades",250, 2, (18, 18, 24)),
    ("wb_none",  "wristband", "No Wristbands", 0, 1, None),
    ("wb_red",   "wristband", "Red Wristbands",60,1, (200, 50, 50)),
    ("wb_gold",  "wristband", "Gold Wristbands",150,2,(222, 176, 60)),
    ("sl_none",  "sleeve",    "No Sleeve",   0,   1, None),
    ("sl_black", "sleeve",    "Shooting Sleeve",120,1,(30, 32, 38)),
    ("sl_gold",  "sleeve",    "Gold Sleeve", 300, 4, (222, 176, 60)),
    ("bt_classic","ball",     "Classic Ball",0,   1, None),
    ("bt_money", "ball",      "Money Ball",  300, 3, None),
    ("bt_neon",  "ball",      "Neon Ball",   400, 4, None),
]
OPPONENTS = [
    {"id": "op_rex",  "name": "Rookie Rex",  "skill": 0.42, "lvl": 1, "reward": 40,
     "jersey": (150, 150, 158), "shoes": (60, 60, 66), "skin": "#8d5a3a", "band": None},
    {"id": "op_sana", "name": "Sniper Sana", "skill": 0.56, "lvl": 2, "reward": 80,
     "jersey": (30, 120, 170), "shoes": (240, 240, 244), "skin": "#c68e5e", "band": (230, 60, 60)},
    {"id": "op_paul", "name": "Pro Paul",    "skill": 0.66, "lvl": 3, "reward": 120,
     "jersey": (26, 34, 44),  "shoes": (200, 60, 40), "skin": "#6b4227", "band": None},
    {"id": "op_sam",  "name": "Splash Sam",  "skill": 0.76, "lvl": 4, "reward": 180,
     "jersey": (46, 90, 180), "shoes": (240, 220, 80), "skin": "#e0ac7e", "band": (46, 90, 180)},
    {"id": "op_max",  "name": "The Machine", "skill": 0.88, "lvl": 5, "reward": 250,
     "jersey": (60, 60, 66),  "shoes": (230, 230, 90), "skin": "#8d5a3a", "band": (20, 220, 170)},
]
LEVELS = [0, 100, 250, 450, 700, 1000, 1400, 1900, 2500, 3200, 4000, 5000, 6200, 7500, 9000]
THEMES = [
    {"id": "dusk",  "name": "Sunset",      "lvl": 1},
    {"id": "day",   "name": "Daylight",    "lvl": 2},
    {"id": "night", "name": "Night Lights", "lvl": 4},
]
SKINS = ["#8d5a3a", "#6b4227", "#c68e5e", "#e0ac7e"]


def write_items_json():
    items = []
    for (iid, name, price, lvl, base, trim, num) in JERSEYS:
        items.append({"id": iid, "type": "jersey", "name": name, "price": price, "lvl": lvl})
    for (iid, name, price, lvl, base, accent) in SHOES:
        items.append({"id": iid, "type": "shoes", "name": name, "price": price, "lvl": lvl})
    for (iid, typ, name, price, lvl, col) in ACCESSORIES:
        items.append({"id": iid, "type": typ, "name": name, "price": price, "lvl": lvl})
    data = {"items": items, "opponents": OPPONENTS, "levels": LEVELS, "themes": THEMES, "skins": SKINS}
    with open(W("items.json", "data"), "w") as fh:
        json.dump(data, fh, indent=1)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
def gen_models():
    # floor: 20.48m x 20.48m court quad, uv 0..1 (matches court.png mapping)
    o = Obj()
    o.plane((0, 0, 8.192), 20.48, 20.48, (1, 1))
    o.write(W("floor_court.obj", "models"), "court floor")
    o = Obj()
    o.plane((0, -0.02, 8), 120, 120, (30, 30))
    o.write(W("ground.obj", "models"), "outer concrete ground")

    o = Obj()
    o.sphere((0, 0, 0), 300, 36, 20, invert=True)
    o.write(W("skydome.obj", "models"), "sky dome, inverted winding")

    o = Obj()
    o.torus(0.2286, 0.020, (0, 0, 0), 48, 14)
    o.write(W("rim.obj", "models"), "basketball rim")

    # net: diamond lattice of thin strands, pivot at rim center
    o = Obj()
    rows = [(0.0, 0.2286), (-0.105, 0.205), (-0.21, 0.178), (-0.315, 0.148), (-0.42, 0.115)]
    N = 12
    for k in range(len(rows) - 1):
        y0, r0 = rows[k]
        y1, r1 = rows[k + 1]
        shift = k % 2
        for i in range(N):
            a0 = 2 * math.pi * i / N
            a1 = 2 * math.pi * ((i + shift) % N) / N
            p0 = (r0 * math.cos(a0), y0, r0 * math.sin(a0))
            p1 = (r1 * math.cos(a1), y1, r1 * math.sin(a1))
            o.cyl_between(p0, p1, 0.005, 5)
    o.write(W("net.obj", "models"), "net lattice")

    # trophy
    o = Obj()
    o.box((0, 0.03, 0), (0.17, 0.06, 0.17))
    o.lathe([(0.032, 0.06), (0.022, 0.16), (0.04, 0.20)], cap_top=False, cap_bottom=False)
    o.lathe([(0.10, 0.20), (0.115, 0.28), (0.10, 0.345), (0.055, 0.375)], cap_top=False, cap_bottom=True)
    o.write(W("trophy.obj", "models"), "trophy")

    # player parts (pivots at joints, geometry hangs in -Y)
    o = Obj()
    o.lathe([(0.075, 0.03), (0.16, 0.0), (0.19, -0.05), (0.205, -0.14), (0.19, -0.30),
             (0.165, -0.45), (0.178, -0.55)], cap_top=True, cap_bottom=True)
    o.write(W("torso.obj", "models"), "torso jersey")
    o = Obj()
    o.sphere((0, 0.155, 0), 0.135, 26, 18, squash=(0.92, 1.06, 0.95))
    o.write(W("head.obj", "models"), "head")
    o = Obj()
    o.sphere((0, 0.20, 0.035), 0.125, 22, 14, squash=(0.96, 0.72, 1.0))
    o.write(W("hair.obj", "models"), "hair cap")
    o = Obj()
    o.lathe([(0.062, 0), (0.058, -0.15), (0.052, -0.30)], cap_top=True, cap_bottom=True)
    o.write(W("upper_arm.obj", "models"), "upper arm")
    o = Obj()
    o.lathe([(0.054, 0), (0.047, -0.14), (0.042, -0.27)], cap_top=True, cap_bottom=True)
    o.write(W("forearm.obj", "models"), "forearm")
    o = Obj()
    o.sphere((0, -0.07, 0), 0.068, 16, 12, squash=(0.85, 1.0, 1.1))
    o.write(W("hand.obj", "models"), "hand")
    o = Obj()
    o.lathe([(0.095, 0), (0.088, -0.22), (0.078, -0.45)], cap_top=True, cap_bottom=True)
    o.write(W("thigh.obj", "models"), "thigh")
    o = Obj()
    o.lathe([(0.076, 0), (0.06, -0.2), (0.05, -0.43)], cap_top=True, cap_bottom=True)
    o.write(W("calf.obj", "models"), "calf")
    o = Obj()
    o.box((0, -0.105, -0.03), (0.125, 0.085, 0.30))
    o.sphere((0, -0.115, -0.165), 0.06, 14, 10, squash=(0.95, 0.72, 1.1))
    o.box((0, -0.12, 0.06), (0.105, 0.10, 0.08))
    o.write(W("shoe.obj", "models"), "shoe")
    o = Obj()
    o.lathe([(0.20, 0), (0.19, -0.18), (0.175, -0.30), (0.19, -0.36)], cap_top=True, cap_bottom=True)
    o.write(W("shorts.obj", "models"), "shorts")
    # accessories
    o = Obj()
    o.torus(0.128, 0.02, (0, 0.185, 0.01), 26, 10)
    o.write(W("headband.obj", "models"), "headband")
    o = Obj()
    o.torus(0.044, 0.008, (-0.056, 0.145, -0.118), 18, 8, axis="z")
    o.torus(0.044, 0.008, (0.056, 0.145, -0.118), 18, 8, axis="z")
    o.cyl_between((-0.03, 0.148, -0.122), (0.03, 0.148, -0.122), 0.007, 6)
    o.cyl_between((-0.10, 0.15, -0.11), (-0.128, 0.13, 0.0), 0.006, 5)
    o.cyl_between((0.10, 0.15, -0.11), (0.128, 0.13, 0.0), 0.006, 5)
    o.write(W("glasses.obj", "models"), "glasses")
    o = Obj()
    o.torus(0.05, 0.016, (0, -0.012, 0), 18, 8)
    o.write(W("wristband.obj", "models"), "wristband")
    o = Obj()
    o.lathe([(0.068, 0), (0.063, -0.08), (0.058, -0.15)], cap_top=True, cap_bottom=True)
    o.write(W("sleeve.obj", "models"), "sleeve")
    o = Obj()
    o.sphere((0, 0, 0), 0.1219, 28, 20)
    o.write(W("ball.obj", "models"), "basketball (radius .1219)")

    # billboard planes (facing +Z; instances rotate as needed)
    o = Obj()
    o.vplane((0, 0, 0), 1.83, 1.05)
    o.write(W("board_plane.obj", "models"), "backboard front quad")
    o = Obj()
    o.vplane((0, 0, 0), 4.2, 1.15)
    o.write(W("crowd_plane.obj", "models"), "crowd billboard")
    o = Obj()
    o.vplane((0, 0, 0), 6.0, 3.0)
    o.write(W("fence_plane.obj", "models"), "fence billboard")
    o = Obj()
    o.vplane((0, 0, 0), 30, 9)
    o.write(W("skyline_plane.obj", "models"), "skyline billboard")
    o = Obj()
    o.plane((0, 0, 0), 1, 1)
    o.write(W("shadow_plane.obj", "models"), "blob shadow quad")


# ---------------------------------------------------------------------------
# Textures
# ---------------------------------------------------------------------------
def px_on_court(x, z):
    return int(round((x + 10.24) * 100)), int(round((18.432 - z) * 100))


def gen_court():
    img = new_img(2048, 2048, (126, 128, 132, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(11)
    px = img.load()
    for _ in range(90000):
        x = rng.randrange(2048)
        y = rng.randrange(2048)
        g = rng.randint(-12, 12)
        c = px[x, y]
        px[x, y] = (max(0, c[0] + g), max(0, c[1] + g), max(0, c[2] + g), 255)
    # painted court area (x -7.9..7.9, z -2.0..15.2)
    x0, y0 = px_on_court(-7.9, 15.2)
    x1, y1 = px_on_court(7.9, -2.0)
    d.rectangle([x0, y0, x1, y1], fill=(38, 106, 126, 255))
    # key paint
    x0, y0 = px_on_court(-2.45, 3.0)
    x1, y1 = px_on_court(2.45, -1.575)
    d.rectangle([x0, y0, x1, y1], fill=(126, 62, 48, 255))

    def line(x0, z0, x1, z1, w=5, col=(238, 240, 242, 255)):
        a = px_on_court(x0, z0)
        b = px_on_court(x1, z1)
        d.line([a, b], fill=col, width=w)

    def circle3(cx, cz, r, w=5, col=(238, 240, 242, 255)):
        a = px_on_court(cx - r, cz + r)
        b = px_on_court(cx + r, cz - r)
        d.ellipse([a, b], outline=col, width=w)

    # boundary + key + FT circle + restricted arc
    line(-7.62, -1.575, 7.62, -1.575)
    line(-7.62, -1.575, -7.62, 14.3)
    line(7.62, -1.575, 7.62, 14.3)
    line(-7.62, 14.3, 7.62, 14.3)
    circle3(0, 14.3, 1.8)
    line(-2.45, -1.575, -2.45, 2.997)
    line(2.45, -1.575, 2.45, 2.997)
    line(-2.45, 2.997, 2.45, 2.997)
    circle3(0, 2.997, 1.8)
    circle3(0, 0, 1.22)
    # three point line: corners + arc
    line(-6.7, -1.575, -6.7, 2.746)
    line(6.7, -1.575, 6.7, 2.746)
    steps = 90
    for i in range(steps):
        p0 = math.radians(-67.7 + 135.4 * i / steps)
        p1 = math.radians(-67.7 + 135.4 * (i + 1) / steps)
        line(7.24 * math.sin(p0), 7.24 * math.cos(p0), 7.24 * math.sin(p1), 7.24 * math.cos(p1), 6)
    # lane hashes
    for z in (0.1, 0.9, 1.7, 2.5):
        line(-2.75, z, -2.45, z, 4)
        line(2.45, z, 2.75, z, 4)
    # painted text (rotated 180 so it reads upright from behind the arc)
    for text, z, size in (("MONEY TIME", 11.6, 130), ("SPLASH ZONE", 9.4, 60)):
        fnt = load_font(size)
        bb = fnt.getbbox(text)
        timg = new_img(bb[2] - bb[0] + 8, bb[3] - bb[1] + 8, (0, 0, 0, 0))
        ImageDraw.Draw(timg).text((4, 4), text, font=fnt, fill=(240, 242, 246, 210))
        timg = timg.rotate(180)
        cx, cz = 0, z
        ix, iy = px_on_court(cx, cz)
        img.paste(timg, (ix - timg.width // 2, iy - timg.height // 2), timg)
    img.save(W("court.png", "textures"))


def gen_ground():
    img = noise_texture(512, 512, (108, 110, 114), 8, seed=5)
    d = ImageDraw.Draw(img)
    d.line([0, 0, 512, 0], fill=(96, 98, 102, 255), width=3)
    d.line([0, 0, 0, 512], fill=(96, 98, 102, 255), width=3)
    img.save(W("concrete.png", "textures"))


def gen_sky():
    themes = {
        "dusk": ((250, 150, 90), (90, 60, 110), (255, 210, 140), True, False),
        "day": ((92, 150, 224), (188, 214, 240), (255, 250, 230), False, False),
        "night": ((16, 22, 44), (44, 56, 92), (220, 226, 255), False, True),
    }
    for tid, (top, bot, sun, clouds, stars) in themes.items():
        img = vgrad(1024, 512, top, bot)
        d = ImageDraw.Draw(img)
        if stars:
            rng = random.Random(9)
            for _ in range(400):
                x, y = rng.randrange(1024), rng.randrange(340)
                b = rng.randint(120, 255)
                d.point((x, y), fill=(b, b, min(255, b + 20), 255))
            # moon
            d.ellipse([760, 60, 850, 150], fill=(235, 235, 225, 255))
            d.ellipse([775, 70, 865, 160], fill=(top[0], top[1], top[2], 255))
        else:
            # sun glow
            sy = 330 if clouds else 120
            for r, a in ((150, 40), (110, 70), (70, 130), (36, 255)):
                d.ellipse([820 - r, sy - r, 820 + r, sy + r], fill=(sun[0], sun[1], sun[2], a))
            if clouds:
                rng = random.Random(4)
                for _ in range(26):
                    x, y = rng.randrange(1024), rng.randrange(240, 420)
                    w2, h2 = rng.randint(80, 260), rng.randint(10, 26)
                    c = (255, 235, 220, rng.randint(50, 110))
                    d.ellipse([x, y, x + w2, y + h2], fill=c)
        img.save(W("sky_%s.png" % tid, "textures"))


def gen_skyline():
    variants = {"day": (70, 92, 118), "dusk": (44, 34, 66), "night": (16, 18, 30)}
    for tid, col in variants.items():
        img = new_img(1024, 256, (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rng = random.Random(21)
        x = 0
        while x < 1024:
            w2 = rng.randint(40, 110)
            h2 = rng.randint(60, 210)
            d.rectangle([x, 256 - h2, x + w2, 256], fill=col + (255,))
            for wy in range(256 - h2 + 8, 248, 14):
                for wx in range(x + 6, x + w2 - 6, 12):
                    if rng.random() < (0.75 if tid == "night" else 0.12):
                        wc = (255, 214, 120, 255) if tid != "day" else (180, 205, 230, 255)
                        d.rectangle([wx, wy, wx + 6, wy + 8], fill=wc)
            x += w2 + rng.randint(2, 14)
        img.save(W("skyline_%s.png" % tid, "textures"))


def gen_crowd():
    for v in range(4):
        rng = random.Random(30 + v)
        img = new_img(512, 256, (34, 36, 42, 255))
        d = ImageDraw.Draw(img)
        for row in range(5):
            y = 246 - row * 46
            d.rectangle([0, y, 512, y + 10], fill=(70, 72, 80, 255))
            x = rng.randint(-10, 4)
            while x < 512:
                cw = rng.randint(14, 20)
                col = rng.choice([(196, 70, 60), (60, 110, 190), (240, 200, 90), (90, 170, 110),
                                  (220, 130, 170), (240, 240, 244), (150, 90, 190), (250, 150, 70)])
                d.ellipse([x, y - 26, x + cw, y - 26 + cw], fill=col + (255,))
                d.rectangle([x, y - 12, x + cw, y], fill=(col[0] // 2, col[1] // 2, col[2] // 2, 255))
                if rng.random() < 0.3:
                    ax = x + rng.randint(0, cw)
                    d.line([ax, y - 12, ax + 4, y - 34], fill=col + (255,), width=4)
                x += cw + rng.randint(2, 8)
        img.save(W("crowd_%d.png" % v, "textures"))


def gen_fence():
    img = new_img(512, 512, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = (70, 84, 80, 255)
    for i in range(-512, 1024, 40):
        d.line([i, 0, i + 512, 512], fill=col, width=3)
        d.line([i, 512, i + 512, 0], fill=col, width=3)
    img.save(W("fence.png", "textures"))


def gen_board():
    img = new_img(512, 256, (235, 238, 242, 235))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 511, 255], outline=(250, 252, 255, 255), width=10)
    d.rectangle([130, 140, 380, 240], outline=(226, 92, 60, 255), width=7)
    f = load_font(30)
    d.text((256, 40), "MONEY TIME", font=f, fill=(60, 66, 78, 255), anchor="mm")
    img.save(W("board.png", "textures"))


def gen_ball(texid, base, seam, dollar=False):
    img = new_img(512, 256, base + (255,))
    d = ImageDraw.Draw(img)
    rng = random.Random(17)
    px = img.load()
    for _ in range(24000):
        x, y = rng.randrange(512), rng.randrange(256)
        c = px[x, y]
        g = rng.randint(-10, 10)
        px[x, y] = (max(0, min(255, c[0] + g)), max(0, min(255, c[1] + g)), max(0, min(255, c[2] + g)), 255)
    sw = 7
    for u in (0, 128, 256, 384):
        d.line([u, 0, u, 256], fill=seam + (255,), width=sw)
    d.line([0, 128, 512, 128], fill=seam + (255,), width=sw)
    d.line([0, 56, 512, 56], fill=seam + (255,), width=sw // 2)
    d.line([0, 200, 512, 200], fill=seam + (255,), width=sw // 2)
    if dollar:
        f = load_font(90)
        d.text((256, 128), "$", font=f, fill=(250, 244, 224, 255), anchor="mm")
    img.save(W("ball_%s.png" % texid, "textures"))


def gen_jerseys():
    f_num = load_font(200)
    for (iid, name, price, lvl, base, trim, num) in JERSEYS:
        img = new_img(512, 512, base + (255,))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 511, 60], fill=(trim + (255,)))          # shoulder yoke
        d.rectangle([0, 440, 511, 512], fill=(trim + (255,)))       # hem
        for u in (0, 256):                                          # side panels
            d.rectangle([u - 24, 60, u + 24, 440], fill=(trim + (255,)))
        d.rectangle([0, 0, 511, 14], fill=(20, 20, 24, 255))        # collar
        fncol = (250, 250, 252, 255) if sum(base) < 400 else (28, 30, 36, 255)
        d.text((384, 240), num, font=f_num, fill=fncol, anchor="mm")   # back number (u=.75)
        d.text((128, 240), num, font=load_font(90), fill=fncol, anchor="mm")  # front (u=.25)
        img.save(W("jersey_%s.png" % iid, "textures"))


def gen_shoes():
    for (iid, name, price, lvl, base, accent) in SHOES:
        img = new_img(256, 128, base + (255,))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 88, 255, 127], fill=(238, 238, 242, 255))    # midsole
        d.polygon([(0, 30), (128, 60), (128, 84), (0, 60)], fill=accent + (255,))
        d.ellipse([150, 30, 220, 74], outline=accent + (255,), width=8)
        d.rectangle([0, 84, 255, 90], fill=(60, 60, 64, 255))
        img.save(W("shoes_%s.png" % iid, "textures"))


def hex_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def star_poly(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def gen_ui():
    # sequence icons
    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(40, 210), (216, 210), (196, 150), (60, 150)], fill=(90, 96, 108, 255))
    for i, cx in enumerate((80, 128, 176)):
        d.ellipse([cx - 26, 96, cx + 26, 148], fill=(232, 120, 46, 255))
        d.arc([cx - 26, 96, cx + 26, 148], 90, 270, fill=(40, 30, 26, 255), width=4)
    d.ellipse([104, 30, 152, 78], fill=(250, 210, 90, 255))
    d.arc([104, 30, 152, 78], 90, 270, fill=(120, 90, 30, 255), width=4)
    img.save(W("icon_rack.png", "ui"))

    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([70, 90, 186, 206], fill=(232, 120, 46, 255))
    d.arc([70, 90, 186, 206], 90, 270, fill=(40, 30, 26, 255), width=5)
    d.line([128, 82, 128, 20], fill=(250, 210, 90, 255), width=12)
    d.polygon([(128, 6), (108, 34), (148, 34)], fill=(250, 210, 90, 255))
    f = load_font(64)
    d.text((196, 236), "3", font=f, fill=(250, 210, 90, 255), anchor="mm")
    img.save(W("icon_deep.png", "ui"))

    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([28, 28, 228, 228], fill=(244, 196, 74, 255), outline=(180, 130, 40, 255), width=10)
    f = load_font(140)
    d.text((128, 132), "$", font=f, fill=(110, 74, 20, 255), anchor="mm")
    img.save(W("icon_coin.png", "ui"))

    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([64, 110, 192, 210], 16, fill=(140, 146, 158, 255))
    d.arc([84, 60, 172, 140], 180, 360, fill=(140, 146, 158, 255), width=18)
    d.ellipse([118, 148, 138, 168], fill=(70, 74, 84, 255))
    img.save(W("icon_lock.png", "ui"))

    for name, col in (("icon_star", (248, 202, 70)), ("icon_star_dim", (120, 126, 138))):
        img = new_img(256, 256, (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.polygon(star_poly(128, 132, 110, 46), fill=col + (255,))
        img.save(W(name + ".png", "ui"))

    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(128, 16), (190, 110), (160, 236), (96, 236), (66, 110)], fill=(240, 110, 40, 255))
    d.polygon([(128, 70), (160, 130), (140, 220), (116, 220), (96, 130)], fill=(250, 200, 90, 255))
    img.save(W("icon_fire.png", "ui"))

    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([84, 190, 172, 226], fill=(190, 150, 60, 255))
    d.polygon([(70, 60), (186, 60), (176, 150), (128, 178), (80, 150)], fill=(240, 196, 80, 255))
    d.rectangle([112, 178, 144, 196], fill=(210, 168, 66, 255))
    img.save(W("icon_trophy.png", "ui"))

    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([58, 58, 198, 198], fill=(232, 120, 46, 255))
    d.arc([58, 58, 198, 198], 90, 270, fill=(50, 38, 32, 255), width=8)
    d.line([128, 58, 128, 198], fill=(50, 38, 32, 255), width=8)
    img.save(W("icon_ball.png", "ui"))

    # title
    img = new_img(1024, 512, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f1 = load_font(150)
    f2 = load_font(52)
    d.arc([212, 300, 812, 620], 180, 360, fill=(250, 210, 90, 180), width=10)
    d.ellipse([462, 250, 562, 350], fill=(232, 120, 46, 255))
    d.arc([462, 250, 562, 350], 90, 270, fill=(50, 38, 32, 255), width=8)
    d.text((512, 190), "MONEY TIME", font=f1, fill=(248, 202, 70, 255), anchor="mm",
           stroke_width=8, stroke_fill=(30, 26, 22, 255))
    d.text((512, 320), "3 - P O I N T   C O N T E S T", font=f2, fill=(240, 242, 246, 255), anchor="mm")
    d.text((512, 400), "70 SECONDS  -  27 SHOTS  -  40 POINTS", font=load_font(30),
           fill=(190, 198, 208, 255), anchor="mm")
    img.save(W("title.png", "ui"))


def gen_launcher_icons():
    big = new_img(512, 512, (20, 24, 30, 255))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([0, 0, 511, 511], 96, fill=(22, 26, 33, 255))
    d.ellipse([96, 96, 356, 356], fill=(232, 120, 46, 255))
    d.arc([96, 96, 356, 356], 90, 270, fill=(52, 40, 34, 255), width=14)
    d.line([226, 96, 226, 356], fill=(52, 40, 34, 255), width=14)
    d.ellipse([330, 300, 452, 422], fill=(244, 196, 74, 255), outline=(180, 130, 40, 255), width=8)
    d.text((391, 363), "$", font=load_font(64), fill=(110, 74, 20, 255), anchor="mm")
    for dname, size in (("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
                        ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)):
        os.makedirs(os.path.join(RES, dname), exist_ok=True)
        big.resize((size, size), Image.LANCZOS).save(os.path.join(RES, dname, "ic_launcher.png"))


# ---------------------------------------------------------------------------
# Sounds
# ---------------------------------------------------------------------------
def lowpass(x, k=8):
    return np.convolve(x, np.ones(k) / k, mode="same")


def gen_sounds():
    # bounce
    n = int(SR * 0.16)
    x = tone(95, 0.16) * envd(n, 0.002, 0.045) + lowpass(noise(0.16), 10) * envd(n, 0.001, 0.02) * 0.8
    write_wav(W("bounce.wav", "sounds"), x * 0.9)
    n = int(SR * 0.12)
    write_wav(W("bounce2.wav", "sounds"), (tone(120, 0.12) * envd(n, 0.002, 0.03) + lowpass(noise(0.12), 12) * envd(n, 0.001, 0.015)) * 0.5)
    # rim clank
    n = int(SR * 0.3)
    x = (tone(620, 0.3) + tone(933, 0.3) * 0.7 + tone(1240, 0.3) * 0.3) * envd(n, 0.001, 0.09)
    x += noise(0.3) * envd(n, 0.0005, 0.008) * 0.6
    write_wav(W("rim.wav", "sounds"), x * 0.5)
    # swish / net
    n = int(SR * 0.3)
    hiss = noise(0.3) - lowpass(noise(0.3), 6)
    write_wav(W("swish.wav", "sounds"), hiss * envd(n, 0.02, 0.1) * 0.9)
    n = int(SR * 0.4)
    write_wav(W("net.wav", "sounds"), lowpass(noise(0.4), 4) * envd(n, 0.03, 0.14) * 0.9)
    # whistle (two pulses)
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    vib = 1 + 0.04 * np.sin(2 * np.pi * 40 * t)
    w = np.sign(np.sin(2 * np.pi * 2750 * t * vib)) * 0.5
    gate = ((t > 0.02) & (t < 0.20)) | ((t > 0.26) & (t < 0.46))
    write_wav(W("whistle.wav", "sounds"), w * gate)
    # buzzer
    n = int(SR * 1.0)
    x = (tone(168, 1.0, "square") + tone(176, 1.0, "square") * 0.6) * envd(n, 0.01, 1.4)
    write_wav(W("buzzer.wav", "sounds"), x * 0.55)
    # coin
    a = tone(1046, 0.09) * envd(int(SR * 0.09), 0.002, 0.05)
    b = tone(1568, 0.14) * envd(int(SR * 0.14), 0.002, 0.09)
    write_wav(W("coin.wav", "sounds"), np.concatenate([a * 0.7, b * 0.8]))
    # cheer
    n = int(SR * 1.9)
    r = noise(1.9, seed=31)
    x = lowpass(r, 24) * envd(n, 0.35, 0.9) * 1.4
    for i in range(24):
        s0 = np.random.RandomState(100 + i)
        f0 = s0.randint(300, 900)
        st = s0.uniform(0.1, 1.4)
        ln = s0.uniform(0.15, 0.4)
        nn = int(SR * ln)
        x[int(SR * st):int(SR * st) + nn] += tone(f0, ln) * envd(nn, 0.03, 0.15) * 0.25
    write_wav(W("cheer.wav", "sounds"), x * 0.8)
    # aww
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    x = lowpass(noise(0.9), 30) * envd(n, 0.12, 0.4) + tone(360 - 200 * t / 0.9, 0.9) * envd(n, 0.1, 0.3) * 0.4
    write_wav(W("aww.wav", "sounds"), x * 0.7)
    # click / ding
    n = int(SR * 0.04)
    write_wav(W("click.wav", "sounds"), tone(1900, 0.04) * envd(n, 0.001, 0.008) * 0.6)
    n = int(SR * 0.7)
    write_wav(W("ding.wav", "sounds"), (tone(1318, 0.7) + tone(1760, 0.7) * 0.6) * envd(n, 0.004, 0.22) * 0.5)
    # music loop (14s, 96bpm, 4 bars of 4 beats, seamless)
    bpm = 96
    beat = 60.0 / bpm
    total = int(SR * 14.0)
    x = np.zeros(total)
    kick = tone(58, beat * 0.5) * envd(int(SR * beat * 0.5), 0.002, 0.11)
    hat = (noise(0.05) - lowpass(noise(0.05), 8)) * envd(int(SR * 0.05), 0.001, 0.012) * 0.5
    snare = lowpass(noise(0.12), 10) * envd(int(SR * 0.12), 0.001, 0.06) + tone(190, 0.12) * envd(int(SR * 0.12), 0.001, 0.05) * 0.5
    bass_notes = [110.0, 110.0, 130.8, 98.0]
    mel_scale = [440.0, 523.25, 587.33, 659.25, 783.99, 880.0]
    rngm = np.random.RandomState(5)
    for bar in range(4):
        base = int(SR * bar * 4 * beat)
        for b in range(4):
            t0 = base + int(SR * b * beat)
            if t0 + len(kick) < total:
                x[t0:t0 + len(kick)] += kick * 0.85
            if b in (1, 3) and t0 + len(snare) < total:
                x[t0:t0 + len(snare)] += snare * 0.4
            for e in range(2):
                te = t0 + int(SR * e * beat * 0.5)
                if te + len(hat) < total:
                    x[te:te + len(hat)] += hat * 0.30
            bl = bass_notes[bar % 4]
            nl = int(SR * beat * 0.9)
            sg = np.sign(np.sin(2 * np.pi * bl * np.arange(nl) / SR)) * 0.5
            sg += np.sin(2 * np.pi * bl * np.arange(nl) / SR) * 0.5
            if t0 + nl < total:
                x[t0:t0 + nl] += sg * envd(nl, 0.01, 0.2) * 0.22
        for m in range(3):
            t0 = base + int(SR * (m * 1.33) * beat)
            f0 = mel_scale[int(rngm.randint(0, 6))]
            nl = int(SR * beat * 0.6)
            if t0 + nl < total:
                x[t0:t0 + nl] += tone(f0, nl) * envd(nl, 0.01, 0.12) * 0.10
    write_wav(W("music.wav", "sounds"), x * 0.6)


def gen_glow():
    img = new_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for r, a in ((128, 28), (96, 60), (64, 110), (36, 190), (16, 255)):
        d.ellipse([128 - r, 128 - r, 128 + r, 128 + r], fill=(255, 246, 220, a))
    img.save(W("glow.png", "textures"))
    img = new_img(128, 128, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for r, a in ((64, 26), (48, 60), (32, 110), (18, 170)):
        d.ellipse([64 - r, 64 - r, 64 + r, 64 + r], fill=(10, 10, 12, a))
    img.save(W("blob.png", "textures"))


def gen_fonts():
    chars = "".join(chr(c) for c in range(32, 127))
    write_bitmap_font(W("font_small", "fonts"), 22, chars)
    write_bitmap_font(W("font_med", "fonts"), 34, chars)
    write_bitmap_font(W("font_big", "fonts"), 58, chars)


def main():
    print("generating items.json ...")
    write_items_json()
    print("generating models ...")
    gen_models()
    print("generating textures ...")
    gen_court()
    gen_ground()
    gen_sky()
    gen_skyline()
    gen_crowd()
    gen_fence()
    gen_board()
    gen_ball("classic", (226, 116, 44), (58, 40, 34))
    gen_ball("money", (222, 168, 52), (110, 80, 40), dollar=True)
    gen_ball("neon", (200, 60, 190), (30, 240, 220))
    gen_jerseys()
    gen_shoes()
    gen_glow()
    gen_ui()
    gen_launcher_icons()
    print("generating fonts ...")
    gen_fonts()
    print("generating sounds ...")
    gen_sounds()
    print("done.")


if __name__ == "__main__":
    main()
