#!/usr/bin/env python3
"""Today's Special: Sold Out -- a snowman's first beach job.

Mr. Frost, name tag DAY 1, stands melting in a kiddie pool of ice cubes
behind his beach ice-cream cart. One twig arm proudly points at the menu
board (VANILLA 2 / MANGO 3 / SNOWMAN -- SOLD OUT), the other offers the
viewer a perfect triple-scoop cone. Thermometer reads 41 degrees, the
cart clock says 12:07, his carrot nose droops, his sunglasses slide,
and a seagull is leaving with his spare glove.

Deterministic: fixed geometry, no randomness. Writes 1024x1024 PNG.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024

INK = (38, 48, 74)
SKY_TOP = (84, 178, 240)
SKY_LOW = (178, 231, 252)
SEA = (28, 160, 190)
SEA_DARK = (18, 128, 164)
FOAM = (240, 252, 255)
SAND = (250, 220, 150)
SAND_DARK = (238, 198, 116)
SUN = (255, 205, 45)
SUN_EDGE = (255, 166, 30)
SNOW = (255, 255, 255)
SNOW_SHADE = (205, 228, 246)
SNOW_LINE = (150, 190, 224)
CARROT = (244, 120, 32)
RED = (216, 54, 54)
RED_DARK = (168, 36, 44)
CREAM = (255, 248, 230)
WOOD = (146, 96, 56)
WOOD_DARK = (112, 70, 38)
TEAL = (20, 150, 150)
PINK = (250, 150, 170)
CHEEK = (255, 170, 165)
POOL = (52, 170, 230)
POOL_DARK = (30, 128, 190)
ICE = (214, 242, 255)


def font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/",
                 "/usr/share/fonts/truetype/liberation/",
                 "/usr/share/fonts/"):
        try:
            return ImageFont.truetype(base + name, size * S)
        except OSError:
            continue
    return ImageFont.load_default(size=size * S)


class C:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), SKY_LOW)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def b(self, box):
        return [v * S for v in box]

    def ellipse(self, box, fill, outline=None, width=1):
        self.d.ellipse(self.b(box), fill=fill,
                       outline=outline, width=width * S)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rect(self, box, fill, outline=None, width=1):
        self.d.rectangle(self.b(box), fill=fill,
                         outline=outline, width=width * S)

    def rrect(self, box, rad, fill, outline=None, width=1):
        self.d.rounded_rectangle(self.b(box), radius=rad * S, fill=fill,
                                 outline=outline, width=width * S)

    def poly(self, pts, fill, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=width * S,
                        joint="curve")

    def line(self, pts, fill, width=4):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=width * S, joint="curve")
        for x, y in (p[0], p[-1]):
            r = width * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, box, a0, a1, fill, width=5):
        self.d.arc(self.b(box), a0, a1, fill=fill, width=width * S)

    def text(self, xy, s, size, fill=INK, anchor="mm"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size),
                    fill=fill, anchor=anchor)

    def text_w(self, s, size):
        return self.d.textlength(s, font=font(size)) / S


def drop(c, x, y, r, fill=(110, 200, 250)):
    c.poly([(x, y - r * 1.7), (x - r, y + r * 0.4), (x + r, y + r * 0.4)],
           fill)
    c.circle(x, y + r * 0.35, r, fill)


def cone(c, x, y, scale=1.0):
    """Triple-scoop cone, tip down at (x, y+120*scale)."""
    w = 46 * scale
    c.poly([(x - w, y), (x + w, y), (x, y + 128 * scale)], (222, 160, 84),
           outline=WOOD_DARK, width=4)
    for i in range(-2, 3):
        c.line([(x + i * 18 * scale, y + 6),
                (x + i * 7 * scale, y + 92 * scale)], (186, 124, 58), 3)
    scoops = [((x, y - 18 * scale), 52 * scale, (255, 246, 220)),
              ((x - 34 * scale, y - 62 * scale), 44 * scale, PINK),
              ((x + 30 * scale, y - 96 * scale), 40 * scale, (140, 220, 190))]
    for (cx, cy), r, col in scoops:
        c.circle(cx, cy, r, col, outline=INK, width=4)
        for dx in (-0.45, 0.0, 0.45):
            c.circle(cx + dx * r, cy + r * 0.82, r * 0.24, col)
    c.circle(x + 30 * scale, y - 142 * scale, 13 * scale, RED,
             outline=RED_DARK, width=3)
    c.line([(x + 30 * scale, y - 152 * scale),
            (x + 44 * scale, y - 168 * scale)], WOOD_DARK, 4)


def main():
    c = C()

    # --- sky, sun, clouds ---
    for i in range(64):
        t = i / 63
        col = tuple(int(SKY_TOP[j] + (SKY_LOW[j] - SKY_TOP[j]) * t)
                    for j in range(3))
        c.rect([0, i * 8, W, i * 8 + 8], col)
    for k in range(12):
        a = k * math.pi / 6 + 0.2
        c.line([(858 + 118 * math.cos(a), 148 + 118 * math.sin(a)),
                (858 + 152 * math.cos(a), 148 + 152 * math.sin(a))],
               SUN_EDGE, 13)
    c.circle(858, 148, 108, SUN, outline=SUN_EDGE, width=6)
    c.circle(824, 132, 10, INK)
    c.circle(892, 132, 10, INK)
    c.arc([812, 128, 904, 196], 15, 165, INK, 7)
    c.circle(796, 168, 17, (255, 178, 120))
    c.circle(920, 168, 17, (255, 178, 120))
    for cx, cy, r in [(150, 110, 46), (205, 92, 58), (262, 112, 42),
                       (560, 78, 36), (608, 64, 44), (652, 80, 32)]:
        c.circle(cx, cy, r, (255, 255, 255, 235))

    # seagull leaving with the spare glove
    c.ellipse([96, 196, 196, 238], SNOW, outline=INK, width=4)
    c.circle(192, 208, 24, SNOW, outline=INK, width=4)
    c.poly([(212, 204), (246, 214), (212, 222)], SUN_EDGE, outline=INK,
           width=3)
    c.circle(198, 202, 5, INK)
    c.poly([(118, 204), (58, 150), (140, 182)], (226, 238, 248),
           outline=INK, width=4)
    c.poly([(150, 230), (196, 282), (172, 236)], (226, 238, 248),
           outline=INK, width=4)
    c.line([(150, 236), (158, 268)], SUN_EDGE, 5)
    c.ellipse([132, 266, 186, 316], RED, outline=RED_DARK, width=4)
    for fx in (146, 160, 174):
        c.rrect([fx, 240, fx + 12, 276], 6, RED, outline=RED_DARK, width=3)

    # --- sea and sand ---
    c.rect([0, 404, W, 548], SEA)
    for row, yy in enumerate((436, 476, 514)):
        for xx in range(-40 + row * 60, W, 170):
            c.arc([xx, yy, xx + 110, yy + 34], 180, 360, FOAM, 6)
    c.rect([0, 536, W, H], SAND)
    c.ellipse([-160, 500, 520, 592], SAND)
    c.ellipse([560, 506, 1180, 596], SAND)
    for x, y in [(90, 940), (250, 980), (760, 972), (930, 930), (620, 990),
                 (60, 700), (970, 700)]:
        c.ellipse([x, y, x + 44, y + 12], SAND_DARK)
    # beach ball + starfish, foreground corners
    c.circle(946, 958, 52, SNOW, outline=INK, width=5)
    c.pieslice = c.d.pieslice
    for a0, col in [(90, RED), (210, TEAL), (330, SUN)]:
        c.d.pieslice(c.b([894, 906, 998, 1010]), a0, a0 + 70, fill=col)
    c.circle(946, 958, 52, None, outline=INK, width=5)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 40 if k % 2 == 0 else 17
        pts.append((86 + r * math.cos(a), 952 + r * math.sin(a)))
    c.poly(pts, (250, 150, 80), outline=(206, 104, 44), width=4)
    c.circle(86, 952, 6, (206, 104, 44))

    # --- ice-cream cart (right, behind snowman) ---
    c.line([(806, 300), (806, 640)], WOOD_DARK, 10)  # umbrella pole
    for i in range(8):  # striped umbrella canopy
        a0 = math.pi + i * math.pi / 8
        a1 = math.pi + (i + 1) * math.pi / 8
        pts = [(806, 308)] + [(806 + 252 * math.cos(a0 + (a1 - a0) * t / 6),
                               308 + 150 * math.sin(a0 + (a1 - a0) * t / 6))
                              for t in range(7)]
        c.poly(pts, RED if i % 2 == 0 else CREAM, outline=RED_DARK, width=3)
    c.circle(806, 292, 14, RED_DARK)
    # thermometer on the pole: 41 degrees
    c.rrect([826, 356, 856, 512], 15, CREAM, outline=INK, width=4)
    c.rect([836, 386, 846, 486], RED)
    c.circle(841, 492, 17, RED, outline=INK, width=4)
    c.text((884, 392), "41°", 40, RED_DARK, anchor="lm")
    # cart body
    c.rrect([648, 618, 986, 842], 22, CREAM, outline=INK, width=6)
    c.rect([648, 618, 986, 690], RED)
    c.text((817, 654), "ICE CREAM", 44, (255, 255, 255))
    for i, col in enumerate([PINK, (255, 246, 220), (140, 220, 190),
                             (160, 120, 80)]):
        x = 700 + i * 78
        c.circle(x, 742, 30, col, outline=INK, width=4)
        c.poly([(x - 20, 762), (x + 20, 762), (x, 812)], (222, 160, 84),
               outline=WOOD_DARK, width=3)
    # cart clock 12:07
    c.circle(940, 790, 34, SNOW, outline=INK, width=5)
    c.line([(940, 790), (940, 766)], INK, 6)
    c.line([(940, 790), (954, 800)], INK, 6)
    c.circle(940, 790, 5, RED)
    c.circle(716, 878, 42, INK)
    c.circle(716, 878, 18, (200, 210, 220))
    c.circle(918, 878, 42, INK)
    c.circle(918, 878, 18, (200, 210, 220))
    c.line([(648, 806), (596, 862)], WOOD_DARK, 9)

    # --- menu board (left foreground): the twist ---
    c.line([(96, 838), (66, 952)], WOOD_DARK, 12)
    c.line([(268, 838), (300, 952)], WOOD_DARK, 12)
    c.rrect([24, 548, 302, 856], 16, (255, 252, 240), outline=WOOD_DARK,
            width=8)
    c.rect([24, 548, 302, 618], TEAL)
    c.text((163, 583), "MENU", 46, (255, 255, 255))
    c.text((48, 668), "VANILLA", 35, INK, anchor="lm")
    c.text((278, 668), "2", 35, INK, anchor="rm")
    c.text((48, 728), "MANGO", 35, INK, anchor="lm")
    c.text((278, 728), "3", 35, INK, anchor="rm")
    c.line([(46, 764), (280, 764)], SAND_DARK, 4)
    c.text((163, 798), "SNOWMAN", 36, RED_DARK)
    c.text((163, 832), "SOLD OUT", 32, RED)

    # --- snowman ---
    # kiddie pool of ice cubes he is melting into
    c.ellipse([238, 806, 700, 928], POOL_DARK, outline=INK, width=6)
    c.ellipse([262, 820, 676, 906], (150, 220, 252))
    for x, y, r in [(320, 856, 26), (420, 878, 30), (540, 862, 27),
                    (616, 884, 24), (372, 838, 20), (584, 838, 19)]:
        c.rrect([x - r, y - r * 0.7, x + r, y + r * 0.7], 9, ICE,
                outline=(140, 200, 235), width=3)
    # melted base blob + body + head
    c.ellipse([292, 712, 648, 862], SNOW, outline=SNOW_LINE, width=5)
    c.ellipse([348, 786, 592, 850], SNOW_SHADE)
    c.ellipse([306, 486, 634, 792], SNOW, outline=SNOW_LINE, width=5)
    c.ellipse([352, 520, 470, 740], (255, 255, 255))
    c.circle(470, 348, 138, SNOW, outline=SNOW_LINE, width=5)
    # melt drips off the head and belly
    for x, y, ln in [(356, 402, 54), (592, 388, 66)]:  # head drips only
        c.rrect([x - 11, y, x + 11, y + ln], 11, SNOW,
                outline=SNOW_LINE, width=3)
        c.circle(x, y + ln, 13, SNOW)
    drop(c, 330, 300, 13)
    drop(c, 618, 276, 15)
    drop(c, 646, 356, 11)
    # apron + name tag + coal buttons
    c.poly([(392, 540), (548, 540), (578, 742), (362, 742)], TEAL,
           outline=(12, 110, 110), width=5)
    c.line([(404, 542), (430, 492)], TEAL, 13)
    c.line([(536, 542), (512, 492)], TEAL, 13)
    c.rrect([416, 656, 524, 716], 10, (16, 128, 128),
            outline=(12, 110, 110), width=4)
    c.rrect([388, 556, 552, 622], 10, (255, 252, 240), outline=INK, width=4)
    c.text((470, 578), "MR. FROST", 27, INK)
    c.text((470, 606), "DAY 1", 28, RED_DARK)
    for yy in (500,):
        c.circle(470, yy, 13, INK)
    # face: proud, glancing at the menu; drooping carrot
    c.circle(414, 330, 17, INK)
    c.circle(528, 330, 17, INK)
    c.circle(406, 324, 6, SNOW)
    c.circle(520, 324, 6, SNOW)
    c.arc([378, 282, 452, 330], 200, 330, INK, 8)   # raised brows
    c.arc([492, 282, 566, 330], 210, 340, INK, 8)
    c.poly([(462, 352), (586, 402), (458, 392)], CARROT,
           outline=(196, 84, 20), width=4)  # carrot drooping down-right
    for t in (0.35, 0.6):
        x = 462 + 124 * t
        c.line([(x, 352 + 50 * t), (x - 8, 392 + 10 * t)],
               (196, 84, 20), 4)
    c.arc([398, 372, 520, 462], 18, 150, INK, 9)    # big proud grin
    c.circle(372, 398, 24, CHEEK)
    c.circle(566, 398, 24, CHEEK)
    # sunglasses sliding off, tilted on his forehead
    c.line([(352, 252), (596, 214)], INK, 9)
    c.rrect([366, 228, 452, 282], 18, (30, 36, 52), outline=INK, width=4)
    c.rrect([486, 210, 572, 264], 18, (30, 36, 52), outline=INK, width=4)
    c.line([(382, 272), (424, 238)], (150, 210, 240), 7)
    c.line([(502, 254), (544, 220)], (150, 210, 240), 7)
    # twig arms: left points at the menu, right offers the cone
    c.line([(330, 596), (262, 650), (232, 682)], WOOD_DARK, 15)
    for dx, dy in [(-38, 6), (-30, 34), (-6, 44)]:
        c.line([(232, 682), (232 + dx, 682 + dy)], WOOD_DARK, 9)
    c.line([(606, 576), (700, 500), (756, 452)], WOOD_DARK, 15)
    for dx, dy in [(34, -20), (40, 8), (22, 30)]:
        c.line([(756, 452), (756 + dx, 452 + dy)], WOOD_DARK, 9)
    cone(c, 772, 372, 1.0)
    # tip jar with three coins by the pool
    c.rrect([700, 884, 762, 962], 10, (220, 244, 252, 200), outline=INK,
            width=4)
    for x, y in [(722, 940), (744, 946), (732, 922)]:
        c.circle(x, y, 12, SUN, outline=SUN_EDGE, width=3)
    c.text((731, 902), "TIPS", 19, INK)

    img = c.img.resize((W, H), Image.LANCZOS)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "output")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "entry.png"
    img.save(path, "PNG", optimize=True)
    os.chmod(path, 0o644)
    print(f"wrote {path} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
