"""Shared helpers for Money Time asset generation (OBJ, textures, fonts, sounds)."""
import math
import os
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# OBJ building with automatic winding correction.
# UV convention: v=0 is the TOP row of the image (PIL layout), because
# libGDX Texture(FileHandle) does not flip rows and we load OBJs with flipV=false.
# ---------------------------------------------------------------------------
class Obj:
    def __init__(self):
        self.v = []
        self.vt = []
        self.vn = []
        self.f = []

    def _v(self, p):
        self.v.append((p[0], p[1], p[2]))
        return len(self.v)

    def _t(self, uv):
        self.vt.append((uv[0], uv[1]))
        return len(self.vt)

    def _n(self, n):
        ln = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) or 1.0
        self.vn.append((n[0] / ln, n[1] / ln, n[2] / ln))
        return len(self.vn)

    def tri(self, a, b, c, hint=None):
        if hint is not None:
            pa = self.v[a[0] - 1]
            pb = self.v[b[0] - 1]
            pc = self.v[c[0] - 1]
            e1 = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
            e2 = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
            n = (e1[1] * e2[2] - e1[2] * e2[1],
                 e1[2] * e2[0] - e1[0] * e2[2],
                 e1[0] * e2[1] - e1[1] * e2[0])
            if n[0] * hint[0] + n[1] * hint[1] + n[2] * hint[2] < 0:
                b, c = c, b
        self.f.append((a, b, c))

    def quad(self, a, b, c, d, hint=None):
        self.tri(a, b, c, hint)
        self.tri(a, c, d, hint)

    def sphere(self, center, r, u_seg=24, v_seg=16, squash=(1, 1, 1), invert=False, u_off=0.0):
        ring = []
        norm = []
        for i in range(u_seg + 1):
            u = i / u_seg
            col = []
            ncol = []
            for j in range(v_seg + 1):
                v = j / v_seg
                theta = v * math.pi
                phi = 2 * math.pi * (u + u_off)
                sx = math.sin(theta) * math.cos(phi)
                sy = math.cos(theta)
                sz = math.sin(theta) * math.sin(phi)
                px = center[0] + r * sx * squash[0]
                py = center[1] + r * sy * squash[1]
                pz = center[2] + r * sz * squash[2]
                if squash == (1, 1, 1):
                    n = (sx, sy, sz)
                else:
                    n = (sx / squash[0], sy / squash[1], sz / squash[2])
                vi = self._v((px, py, pz))
                ti = self._t((u, v))
                ni = self._n(n)
                col.append((vi, ti, ni))
                ncol.append(n)
            ring.append(col)
            norm.append(ncol)
        for i in range(u_seg):
            for j in range(v_seg):
                a, b, c, d = ring[i][j], ring[i + 1][j], ring[i + 1][j + 1], ring[i][j + 1]
                if invert:
                    self.tri(a, c, b)
                    self.tri(a, d, c)
                else:
                    self.quad(a, b, c, d, norm[i][j])

    def lathe(self, profile, u_seg=28, cap_top=True, cap_bottom=False):
        """profile: list of (r, y) from top to bottom. x = r*cos(t), z = r*sin(t).
        u=0.25 -> front (-Z), u=0.75 -> back (+Z)."""
        ring = []
        n = len(profile)
        norm = []
        for i in range(u_seg + 1):
            u = i / u_seg
            t = (u - 0.5) * 2 * math.pi
            col = []
            ncol = []
            for j, (r, y) in enumerate(profile):
                px, pz = r * math.cos(t), r * math.sin(t)
                pr = profile[min(j + 1, n - 1)]
                pl = profile[max(j - 1, 0)]
                dr, dy = pr[0] - pl[0], pr[1] - pl[1]
                ln = math.hypot(dr, dy) or 1.0
                n2r, n2y = -dy / ln, dr / ln
                nm = (n2r * math.cos(t), n2y, n2r * math.sin(t))
                vi = self._v((px, y, pz))
                ti = self._t((u, j / (n - 1)))
                ni = self._n(nm)
                col.append((vi, ti, ni))
                ncol.append(nm)
            ring.append(col)
            norm.append(ncol)
        for i in range(u_seg):
            for j in range(n - 1):
                a, b, c, d = ring[i][j], ring[i + 1][j], ring[i + 1][j + 1], ring[i][j + 1]
                self.quad(a, b, c, d, norm[i][j])
        if cap_top:
            self._cap(profile[0][1], ring[0], (0, 1, 0))
        if cap_bottom:
            self._cap(profile[-1][1], ring[-1], (0, -1, 0))

    def _cap(self, cy, row, hint):
        c = (self._v((0.0, cy, 0.0)), self._t((0.5, 0.5)), self._n(hint))
        for i in range(len(row) - 1):
            self.tri(c, row[i], row[i + 1], hint)

    def torus(self, R, r, center, u_seg=40, v_seg=14, axis="y"):
        ring = []
        norm = []
        for i in range(u_seg + 1):
            u = i / u_seg
            phi = 2 * math.pi * u
            col = []
            ncol = []
            for j in range(v_seg + 1):
                v = j / v_seg
                psi = 2 * math.pi * v
                if axis == "y":
                    cx, cz = math.cos(phi), math.sin(phi)
                    px = center[0] + (R + r * math.cos(psi)) * cx
                    py = center[1] + r * math.sin(psi)
                    pz = center[2] + (R + r * math.cos(psi)) * cz
                    n = (math.cos(psi) * cx, math.sin(psi), math.cos(psi) * cz)
                else:  # axis z (ring faces front/back)
                    cx, cy = math.cos(phi), math.sin(phi)
                    px = center[0] + (R + r * math.cos(psi)) * cx
                    py = center[1] + (R + r * math.cos(psi)) * cy
                    pz = center[2] + r * math.sin(psi)
                    n = (math.cos(psi) * cx, math.cos(psi) * cy, math.sin(psi))
                vi = self._v((px, py, pz))
                ti = self._t((u, v))
                ni = self._n(n)
                col.append((vi, ti, ni))
                ncol.append(n)
            ring.append(col)
            norm.append(ncol)
        for i in range(u_seg):
            for j in range(v_seg):
                a, b, c, d = ring[i][j], ring[i + 1][j], ring[i + 1][j + 1], ring[i][j + 1]
                self.quad(a, b, c, d, norm[i][j])

    def box(self, center, size):
        cx, cy, cz = center
        sx, sy, sz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
        faces = [
            ([(1, 1, -1), (1, 1, 1), (-1, 1, 1), (-1, 1, -1)], (0, 1, 0)),
            ([(1, -1, 1), (1, -1, -1), (-1, -1, -1), (-1, -1, 1)], (0, -1, 0)),
            ([(1, 1, 1), (1, 1, -1), (1, -1, -1), (1, -1, 1)], (1, 0, 0)),
            ([(-1, 1, -1), (-1, 1, 1), (-1, -1, 1), (-1, -1, -1)], (-1, 0, 0)),
            ([(1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1)], (0, 0, 1)),
            ([(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)], (0, 0, -1)),
        ]
        for corners, n in faces:
            ni = self._n(n)
            ids = []
            for k, (vx, vy, vz) in enumerate(corners):
                uu, vv = [(0, 0), (1, 0), (1, 1), (0, 1)][k]
                ids.append((self._v((cx + vx * sx, cy + vy * sy, cz + vz * sz)),
                            self._t((uu, vv)), ni))
            self.quad(ids[0], ids[1], ids[2], ids[3], (n[0] * 8, n[1] * 8, n[2] * 8))

    def plane(self, center, w, d, uv=(1, 1)):
        cx, cy, cz = center
        hw, hd = w / 2.0, d / 2.0
        ni = self._n((0, 1, 0))
        corners = [(-hw, 0, hd), (-hw, 0, -hd), (hw, 0, -hd), (hw, 0, hd)]
        uvs = [(0, 0), (0, uv[1]), (uv[0], uv[1]), (uv[0], 0)]
        ids = []
        for (dx, dy, dz), (uu, vv) in zip(corners, uvs):
            ids.append((self._v((cx + dx, cy + dy, cz + dz)), self._t((uu, vv)), ni))
        self.quad(ids[0], ids[1], ids[2], ids[3], (0, 1, 0))

    def vplane(self, center, w, h, facing="+z"):
        """Vertical quad facing +/-Z or +/-X. UV v=0 at top edge."""
        cx, cy, cz = center
        hw, hh = w / 2.0, h / 2.0
        axes = {
            "+z": (0, 0, 1),
            "-z": (0, 0, -1),
            "+x": (1, 0, 0),
            "-x": (-1, 0, 0),
        }
        n = axes[facing]
        ni = self._n(n)
        if facing in ("+z", "-z"):
            sx = (1, 0, 0) if facing == "+z" else (-1, 0, 0)
        else:
            sx = (0, 0, -1) if facing == "+x" else (0, 0, 1)
        corners = [
            (-hw, hh), (hw, hh), (hw, -hh), (-hw, -hh),
        ]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        ids = []
        for (dx, dy), (uu, vv) in zip(corners, uvs):
            px = cx + sx[0] * dx
            py = cy + dy
            pz = cz + sx[2] * dx
            ids.append((self._v((px, py, pz)), self._t((uu, vv)), ni))
        self.quad(ids[0], ids[1], ids[2], ids[3], (n[0] * 8, n[1] * 8, n[2] * 8))

    def cyl_between(self, p0, p1, r, sides=6):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        ax, ay, az = dx / ln, dy / ln, dz / ln
        ux, uy, uz = (1.0, 0.0, 0.0) if abs(ay) > 0.99 else (0.0, 1.0, 0.0)
        bx = ay * uz - az * uy
        by = az * ux - ax * uz
        bz = ax * uy - ay * ux
        bl = math.sqrt(bx * bx + by * by + bz * bz) or 1.0
        bx, by, bz = bx / bl, by / bl, bz / bl
        cx = ay * bz - az * by
        cy = az * bx - ax * bz
        cz = ax * by - ay * bx
        ring0 = []
        ring1 = []
        rads = []
        for i in range(sides):
            t = 2 * math.pi * i / sides
            ct, st = math.cos(t), math.sin(t)
            ox = bx * ct + cx * st
            oy = by * ct + cy * st
            oz = bz * ct + cz * st
            u = i / sides
            ring0.append((self._v((p0[0] + r * ox, p0[1] + r * oy, p0[2] + r * oz)),
                          self._t((u, 0)), self._n((ox, oy, oz))))
            ring1.append((self._v((p1[0] + r * ox, p1[1] + r * oy, p1[2] + r * oz)),
                          self._t((u, 1)), self._n((ox, oy, oz))))
            rads.append((ox, oy, oz))
        for i in range(sides):
            j = (i + 1) % sides
            self.quad(ring0[i], ring0[j], ring1[j], ring1[i], rads[i])

    def write(self, path, comment=""):
        lines = ["# " + (comment or "generated"), "o mesh"]
        for p in self.v:
            lines.append("v %.5f %.5f %.5f" % p)
        for t in self.vt:
            lines.append("vt %.5f %.5f" % t)
        for n in self.vn:
            lines.append("vn %.4f %.4f %.4f" % n)
        for (a, b, c) in self.f:
            lines.append("f %d/%d/%d %d/%d/%d %d/%d/%d" % (a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]))
        with open(path, "w") as fh:
            fh.write("\n".join(lines) + "\n")
        return os.path.getsize(path)


# ---------------------------------------------------------------------------
# Texture helpers
# ---------------------------------------------------------------------------
def new_img(w, h, base=(0, 0, 0, 0)):
    return Image.new("RGBA", (w, h), base)


def noise_texture(w, h, base, spread=10, seed=7):
    import random as _random
    rng = _random.Random(seed)
    img = new_img(w, h, base + (255,))
    px = img.load()
    for _ in range(w * h // 6):
        x, y = rng.randrange(w), rng.randrange(h)
        g = rng.randint(-spread, spread)
        c = px[x, y]
        px[x, y] = (max(0, min(255, c[0] + g)), max(0, min(255, c[1] + g)), max(0, min(255, c[2] + g)), 255)
    return img


def vgrad(w, h, top, bottom):
    img = new_img(w, h)
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,)
        for x in range(w):
            px[x, y] = c
    return img


def load_font(size):
    try:
        import matplotlib
        path = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf")
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    except ImportError:
        pass
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise RuntimeError("No DejaVuSans-Bold font found")


def write_bitmap_font(path_prefix, size, chars):
    """BMFont text format for libGDX BitmapFont default constructor (flip=false).
    Lines: 'y' = distance from page top to glyph top (top-down); glyphs drawn
    with baseline anchor; yoffset = distance from line top to glyph top."""
    font = load_font(size)
    ascent, descent = font.getmetrics()
    head = max(size // 6, 3)
    base_line = ascent + head
    line_h = base_line + descent + max(size // 3, 8)
    pad = max(size // 8, 2)
    img_w, img_h = 512, 512
    if size > 48:
        img_w, img_h = 1024, 1024
    page = new_img(img_w, img_h, (0, 0, 0, 0))
    d = ImageDraw.Draw(page)
    tmp = ImageDraw.Draw(new_img(8, 8))
    pen_x = pad
    pen_y = 0
    out = []
    for ch in chars:
        adv = font.getlength(ch)
        if ch == " ":
            out.append("char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance=%d page=0" % int(round(adv)))
            continue
        bb = tmp.textbbox((0, 0), ch, font=font, anchor="ls")
        gw, gh = bb[2] - bb[0], bb[3] - bb[1]
        if gw <= 0 or gh <= 0:
            out.append("char id=%d x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance=%d page=0" % (ord(ch), int(round(adv))))
            continue
        if pen_x + gw + pad > img_w:
            pen_x = pad
            pen_y += line_h
        if pen_y + line_h > img_h:
            raise RuntimeError("font page too small for size %d" % size)
        draw_y = pen_y + base_line
        d.text((pen_x, draw_y), ch, font=font, fill=(255, 255, 255, 255), anchor="ls")
        abs_bb = tmp.textbbox((pen_x, draw_y), ch, font=font, anchor="ls")
        gx, gy, gw2, gh2 = abs_bb[0], abs_bb[1], abs_bb[2] - abs_bb[0], abs_bb[3] - abs_bb[1]
        xoff = bb[0]
        yoff = base_line + bb[1]  # distance from line top to glyph top (top-down)
        out.append("char id=%d x=%d y=%d width=%d height=%d xoffset=%d yoffset=%d xadvance=%d page=0"
                   % (ord(ch), gx, gy, gw2, gh2, xoff, yoff, int(round(adv)) + 1))
        pen_x += gw + pad
    page.save(path_prefix + "_0.png")
    fnt = []
    fnt.append('info face="DejaVuSans-Bold" size=%d bold=1 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1 outline=0' % size)
    fnt.append("common lineHeight=%d base=%d scaleW=%d scaleH=%d pages=1 packed=0 alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0"
               % (line_h, base_line, img_w, img_h))
    fnt.append('page id=0 file="%s_0.png"' % os.path.basename(path_prefix))
    fnt.append("chars count=%d" % len(out))
    fnt.extend(out)
    fnt.append("kernings count=0")
    with open(path_prefix + ".fnt", "w") as fh:
        fh.write("\n".join(fnt) + "\n")
    return os.path.getsize(path_prefix + "_0.png")


# ---------------------------------------------------------------------------
# Sound synthesis
# ---------------------------------------------------------------------------
SR = 22050


def write_wav(path, data):
    data = np.clip(data, -1, 1)
    pcm = (data * 32000).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def envd(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1.0) * np.exp(-np.maximum(t - a, 0) / d)


def tone(freq, dur, kind="sine"):
    n = int(SR * dur)
    t = np.arange(n) / SR
    if kind == "sine":
        return np.sin(2 * np.pi * freq * t)
    if kind == "square":
        return np.sign(np.sin(2 * np.pi * freq * t)) * 0.7
    if kind == "saw":
        return 2 * ((freq * t) % 1.0) - 1.0
    return np.zeros(n)


def noise(dur, seed=3):
    rng = np.random.RandomState(seed)
    return rng.uniform(-1, 1, int(SR * dur))
