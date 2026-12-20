#!/usr/bin/env python3
"""Génère les assets du cadran « Violet Noir » pour Huawei Watch GT (454x454).

Usage : python3 generate.py   (écrit assets/ et preview.png à côté du script)
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RES = 454
C = RES / 2           # centre 227
SS = 4                # suréchantillonnage pour l'anti-aliasing
OUT = Path(__file__).parent
LOGO_SRC = OUT.parent.parent / "public" / "pp-logo.png"   # logo PP du site
LOGO_SIZE = 58
LOGO_CENTER = (227, 122)                                   # sous l'index de 12 h

WHITE = (240, 238, 245, 255)
GREY = (95, 92, 105, 255)
VIOLET = (157, 107, 255, 255)
VIOLET_DEEP = (74, 40, 140, 255)
FONT_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

# Positions (pixels écran) reprises dans THEME_STUDIO.md
DATE_BOX = (330, 210, 384, 244)          # guichet date à 3 h
DATE_CELL = (17, 30)                     # largeur/hauteur d'un chiffre de date
DATE_POS = (340, 212)                    # coin haut-gauche du 1er chiffre (2 chiffres)
HR_CENTER = (227, 332)                   # sous-cadran BPM à 6 h
HR_RADIUS = 40
SMALL_CELL = (14, 26)                    # chiffres BPM
HR_DIGITS_Y = 332                        # haut des chiffres BPM, centrés sur x=227


def canvas(mode="RGBA", color=(0, 0, 0, 0)):
    return Image.new(mode, (RES * SS, RES * SS), color)


def down(img):
    return img.resize((RES, RES), Image.Resampling.LANCZOS)


def polar(r, deg, cx=C, cy=C):
    a = math.radians(deg - 90)
    return ((cx + r * math.cos(a)) * SS, (cy + r * math.sin(a)) * SS)


def s(v):
    return v * SS


def rot_rect(draw, r0, r1, deg, width, fill):
    """Trait épais radial de r0 à r1 à l'angle deg (0 = 12 h)."""
    a = math.radians(deg - 90)
    nx, ny = -math.sin(a), math.cos(a)
    hw = width / 2
    pts = []
    for r, sgn in ((r0, 1), (r1, 1), (r1, -1), (r0, -1)):
        x = C + r * math.cos(a) + sgn * hw * nx
        y = C + r * math.sin(a) + sgn * hw * ny
        pts.append((s(x), s(y)))
    draw.polygon(pts, fill=fill)


def heart(draw, cx, cy, size, fill):
    """Cœur vectoriel centré en (cx, cy), taille ~ size px."""
    k = size / 2
    r = k * 0.52
    draw.ellipse((s(cx - k * 0.98), s(cy - k * 0.75), s(cx - k * 0.98 + 2 * r), s(cy - k * 0.75 + 2 * r)), fill=fill)
    draw.ellipse((s(cx + k * 0.98 - 2 * r), s(cy - k * 0.75), s(cx + k * 0.98), s(cy - k * 0.75 + 2 * r)), fill=fill)
    draw.polygon([(s(cx - k * 0.97), s(cy - k * 0.15)), (s(cx + k * 0.97), s(cy - k * 0.15)), (s(cx), s(cy + k * 0.85))], fill=fill)


# ---------- fond ----------
def background():
    img = canvas("RGBA", (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    # anneau violet extérieur
    r = 216
    d.ellipse((s(C - r), s(C - r), s(C + r), s(C + r)), outline=VIOLET_DEEP, width=s(2))
    # piste des minutes
    for m in range(60):
        if m % 5:
            rot_rect(d, 203, 210, m * 6, 1.6, GREY)
    # index des heures
    for h in range(12):
        deg = h * 30
        if h == 0:
            for off in (-2.6, 2.6):
                rot_rect(d, 168, 208, deg + off, 5, VIOLET)
        elif h == 3:
            continue  # guichet date
        else:
            rot_rect(d, 175, 208, deg, 6, WHITE)
    # guichet date
    x0, y0, x1, y1 = DATE_BOX
    d.rounded_rectangle((s(x0), s(y0), s(x1), s(y1)), radius=s(5), fill=(14, 10, 22, 255), outline=VIOLET, width=s(2))
    # sous-cadran rythme cardiaque
    cx, cy = HR_CENTER
    d.ellipse((s(cx - HR_RADIUS), s(cy - HR_RADIUS), s(cx + HR_RADIUS), s(cy + HR_RADIUS)), fill=(10, 7, 16, 255), outline=VIOLET_DEEP, width=s(2))
    for i in range(24):
        a = i * 15
        a_r = math.radians(a - 90)
        r0, r1 = HR_RADIUS - (6 if i % 6 == 0 else 3), HR_RADIUS - 1
        d.line([(s(cx + r0 * math.cos(a_r)), s(cy + r0 * math.sin(a_r))),
                (s(cx + r1 * math.cos(a_r)), s(cy + r1 * math.sin(a_r)))],
               fill=VIOLET if i % 6 == 0 else GREY, width=round(s(1.2)))
    heart(d, cx, cy - 14, 14, VIOLET)
    bg = down(img)
    # logo Pixels Perspective sous le 12 (intégré au fond, statique)
    if LOGO_SRC.exists():
        with Image.open(LOGO_SRC) as logo:
            logo = logo.convert("RGBA").resize((LOGO_SIZE, LOGO_SIZE), Image.Resampling.LANCZOS)
        lx, ly = LOGO_CENTER
        bg.alpha_composite(logo, (lx - LOGO_SIZE // 2, ly - LOGO_SIZE // 2))
    return bg.convert("RGB")


# ---------- aiguilles (pleine résolution, pivot au centre, pointant vers 12 h) ----------
def hand_dauphine(length, width, tail, ridge=True):
    img = canvas()
    d = ImageDraw.Draw(img)
    hw = width / 2
    tip = (s(C), s(C - length))
    left, right = (s(C - hw), s(C - length * 0.18)), (s(C + hw), s(C - length * 0.18))
    tail_pt = (s(C), s(C + tail))
    d.polygon([tip, right, tail_pt, left], fill=WHITE)
    # facette ombrée côté droit pour l'effet « dauphine »
    d.polygon([tip, right, tail_pt, (s(C), s(C))], fill=(200, 196, 212, 255))
    if ridge:
        d.line([(s(C), s(C - length * 0.95)), (s(C), s(C - length * 0.22))], fill=VIOLET, width=s(2))
    return down(img)


def hand_second():
    img = canvas()
    d = ImageDraw.Draw(img)
    d.line([(s(C), s(C - 195)), (s(C), s(C + 42))], fill=VIOLET, width=round(s(2.2)))
    d.ellipse((s(C - 6), s(C + 30), s(C + 6), s(C + 42)), outline=VIOLET, width=round(s(2.2)))
    d.ellipse((s(C - 7), s(C - 7), s(C + 7), s(C + 7)), fill=VIOLET)
    return down(img)


def cap():
    size = 16
    img = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, size * SS - 1, size * SS - 1), fill=VIOLET)
    m = size * SS / 2
    d.ellipse((m - 3 * SS, m - 3 * SS, m + 3 * SS, m + 3 * SS), fill=(0, 0, 0, 255))
    return img.resize((size, size), Image.Resampling.LANCZOS)


# ---------- sprites de chiffres ----------
def digit_sprites(cell, font_px, color):
    w, h = cell
    font = ImageFont.truetype(FONT_MED, font_px * SS)
    sprites = {}
    for ch in "0123456789":
        im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((w * SS / 2, h * SS / 2), ch, font=font, fill=color, anchor="mm")
        sprites[ch] = im.resize((w, h), Image.Resampling.LANCZOS)
    return sprites


def heart_icon():
    size = 16
    tmp = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    heart(ImageDraw.Draw(tmp), 8, 8, 14, VIOLET)
    return tmp.resize((size, size), Image.Resampling.LANCZOS)


def main():
    a = OUT / "assets"
    for sub in ("bg", "hands", "digits", "icons", "preview"):
        (a / sub).mkdir(parents=True, exist_ok=True)

    bg = background()
    bg.save(a / "bg/background.png")
    hour = hand_dauphine(118, 15, 22)
    minute = hand_dauphine(180, 11, 26)
    sec = hand_second()
    cp = cap()
    hour.save(a / "hands/hour.png")
    minute.save(a / "hands/minute.png")
    sec.save(a / "hands/second.png")
    cp.save(a / "hands/cap.png")
    date = digit_sprites(DATE_CELL, 24, WHITE)
    small = digit_sprites(SMALL_CELL, 20, WHITE)
    for k, v in date.items():
        v.save(a / f"digits/date_{k}.png")
    for k, v in small.items():
        v.save(a / f"digits/small_{k}.png")
    heart_icon().save(a / "icons/heart.png")

    # ---------- aperçu à 10:08:36, le 20, 72 BPM ----------
    pv = bg.convert("RGBA")
    for i, ch in enumerate("20"):
        pv.alpha_composite(date[ch], (DATE_POS[0] + i * DATE_CELL[0], DATE_POS[1]))
    bpm = "72"
    x = int(HR_CENTER[0] - len(bpm) * SMALL_CELL[0] / 2)
    for i, ch in enumerate(bpm):
        pv.alpha_composite(small[ch], (x + i * SMALL_CELL[0], HR_DIGITS_Y - 2))
    h, m, sec_v = 10, 8, 36
    for img, deg in ((hour, (h % 12 + m / 60) * 30), (minute, (m + sec_v / 60) * 6), (sec, sec_v * 6)):
        pv.alpha_composite(img.rotate(-deg, resample=Image.Resampling.BICUBIC, center=(C, C)))
    pv.alpha_composite(cp, (int(C - 8), int(C - 8)))
    # masque rond
    mask = Image.new("L", (RES * SS, RES * SS), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, RES * SS - 1, RES * SS - 1), fill=255)
    mask = mask.resize((RES, RES), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (RES, RES), (0, 0, 0, 0))
    out.paste(pv, (0, 0), mask)
    out.save(a / "preview/cover.png")
    out.save(OUT / "preview.png")
    # aperçu agrandi pour validation sur téléphone
    out.resize((RES * 2, RES * 2), Image.Resampling.LANCZOS).save(OUT / "preview@2x.png")
    print("ok")


if __name__ == "__main__":
    main()
