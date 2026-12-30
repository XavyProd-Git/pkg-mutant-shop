# -*- coding: utf-8 -*-
"""PKG MUTANT SHOP home-screen art: pic0.png (the background behind the focused tile) and pic1.png (the launch
background), 3840 x 2160, from the app's own icon. The PS5 draws the title and the Start button over the lower-left,
so that part stays dark and calm; the emblem lives on the right half.

    python -I make_art.py <icon0.png> <out folder>
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 3840, 2160
YEL = (232, 197, 71)          # the app's matte yellow (README badge e8c547)
FONT_DIRS = (r"C:\Windows\Fonts",)


def font(names, size):
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def base_gradient():
    """Near-black charcoal, a little lighter toward the emblem (right, slightly above the middle)."""
    g = Image.new("RGB", (W, H), (10, 10, 12))
    px = g.load()
    cx, cy = W * 0.66, H * 0.42
    rmax = math.hypot(W, H) * 0.62
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            d = math.hypot(x - cx, (y - cy) * 1.15) / rmax
            t = max(0.0, 1.0 - d)
            t = t * t
            r = int(10 + 22 * t + 6 * t * t)
            gg = int(10 + 20 * t + 4 * t * t)
            b = int(12 + 18 * t)
            for dy in (0, 1):
                for dx in (0, 1):
                    if x + dx < W and y + dy < H:
                        px[x + dx, y + dy] = (r, gg, b)
    return g


def light_lines(img):
    """Thin diagonal light lines across the right half, the way the console's own art sweeps."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(403)
    for i in range(14):
        x0 = rnd.randint(int(W * 0.40), int(W * 1.05))
        a = rnd.randint(10, 34)
        wdt = rnd.choice((2, 2, 3, 4, 6))
        d.line([(x0, -40), (x0 - int(H * 0.55), H + 40)], fill=YEL + (a,), width=wdt)
    lay = lay.filter(ImageFilter.GaussianBlur(1.6))
    img.alpha_composite(lay)


def pixel_trail(img, cx, cy, scale):
    """The icon's flying yellow pixels, carried out of the emblem toward the upper right."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(7)
    for i in range(260):
        t = rnd.random()
        x = cx + scale * (0.30 + 1.35 * t) + rnd.gauss(0, 60 + 160 * t)
        y = cy - scale * (0.10 + 0.55 * t) + rnd.gauss(0, 80 + 200 * t)
        s = max(6, int((1.0 - t) * rnd.uniform(18, 46)))
        a = int(max(18, (1.0 - t) * rnd.uniform(90, 210)))
        d.rectangle([x, y, x + s * rnd.uniform(1.0, 2.2), y + s], fill=YEL + (a,))
    glow = lay.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(glow)
    img.alpha_composite(lay)


def emblem_from_icon(icon_path, size):
    """The emblem of the icon on its own: the frame ring cut away by a rounded mask inside it, the icon's near-black field
    keyed out by brightness (it shades from 4 to 23), so the box and the controller sit straight on the background."""
    ic = Image.open(icon_path).convert("RGBA")
    w, h = ic.size
    inset, rad = int(w * 0.112), int(w * 0.13)
    ring = Image.new("L", (w, h), 0)
    ImageDraw.Draw(ring).rounded_rectangle([inset, inset, w - inset, h - inset], radius=rad, fill=255)
    ring = ring.filter(ImageFilter.GaussianBlur(3))
    lum = ic.convert("L")
    key = lum.point(lambda v: 0 if v <= 14 else (255 if v >= 34 else int((v - 14) * 255 / 20)))
    alpha = ImageChops.multiply(ImageChops.multiply(ring, key), ic.getchannel("A"))
    em = ic.copy()
    em.putalpha(alpha)
    em = em.resize((size, size), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3, percent=55, threshold=2))
    return em


def glow_of(emb, colour, blur, strength):
    a = emb.getchannel("A").point(lambda v: int(v * strength))
    g = Image.new("RGBA", emb.size, colour + (0,))
    g.putalpha(a)
    return g.filter(ImageFilter.GaussianBlur(blur))


def vignette(img, power=0.55):
    v = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(v)
    for i in range(40):
        k = i / 40.0
        d.ellipse([-W * 0.25 + k * W * 0.18, -H * 0.35 + k * H * 0.20, W * 1.25 - k * W * 0.18, H * 1.35 - k * H * 0.20],
                  fill=int(255 * (k ** 1.6)))
    v = v.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    dark.putalpha(v.point(lambda x: int((255 - x) * power)))
    img.alpha_composite(dark)


def calm_corner(img):
    """The lower-left, where the console writes PKG MUTANT SHOP and its Start button, gets darker still."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.rectangle([0, int(H * 0.55), int(W * 0.48), H], fill=150)
    m = m.filter(ImageFilter.GaussianBlur(260))
    dark = Image.new("RGBA", (W, H), (6, 6, 8, 255))
    dark.putalpha(m)
    img.alpha_composite(dark)


def tagline(img):
    d = ImageDraw.Draw(img)
    f1 = font(("bahnschrift.ttf", "segoeuisb.ttf", "seguisb.ttf", "arial.ttf"), 66)
    f2 = font(("segoeui.ttf", "arial.ttf"), 50)
    x, y = int(W * 0.565), int(H * 0.805)
    d.text((x, y), "GAMES  \u00b7  PAYLOADS  \u00b7  HOMEBREWS  \u00b7  CHEATS", font=f1, fill=(236, 236, 238, 235))
    d.rectangle([x, y + 104, x + 150, y + 110], fill=YEL + (255,))
    d.text((x + 180, y + 82), "PS5 \u00b7 PS4 \u00b7 PC  \u2014  open it on any device of your network", font=f2,
           fill=(170, 172, 178, 225))


def make(icon_path, out_dir, launch=False):
    img = base_gradient().convert("RGBA")
    light_lines(img)
    size = 1320 if not launch else 1180
    emb = emblem_from_icon(icon_path, size)
    cx, cy = (int(W * 0.70), int(H * 0.40)) if not launch else (W // 2, int(H * 0.46))
    pixel_trail(img, cx, cy, size * 0.42)
    x0, y0 = cx - size // 2, cy - size // 2
    gl = glow_of(emb, YEL, 70, 0.55)
    img.alpha_composite(gl, (x0, y0))
    img.alpha_composite(emb, (x0, y0))
    vignette(img, 0.60 if not launch else 0.7)
    if not launch:
        calm_corner(img)
        tagline(img)
    out = os.path.join(out_dir, "pic1.png" if launch else "pic0.png")
    img.convert("RGB").save(out, optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    icon, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    make(icon, out, launch=False)
    make(icon, out, launch=True)
