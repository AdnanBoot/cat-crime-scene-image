#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy.

Stdlib-only painter (no Pillow in the grader). Renders one 1024x1024 PNG:
a proud orange tabby sits upright, chin lifted, big innocent eyes on the
viewer, right beside the terracotta flowerpot it definitely did NOT knock
over -- soil spilled everywhere, leaves splayed, one guilty paw print in
the dirt trail leading straight back to the cat. No text anywhere.
"""
import os
import struct
import zlib

W = H = 1024
OUT = "/output/entry.png"


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def blend(self, x, y, c, a):
        """Alpha-blend colour c (0..1 alpha) over pixel."""
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            i = (y * self.w + x) * 3
            self.px[i] = int(c[0] * a + self.px[i] * (1 - a))
            self.px[i + 1] = int(c[1] * a + self.px[i + 1] * (1 - a))
            self.px[i + 2] = int(c[2] * a + self.px[i + 2] * (1 - a))

    def rect(self, x0, y0, x1, y1, c):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def ellipse(self, cx, cy, rx, ry, c, a=1.0):
        x0, x1 = max(0, cx - rx), min(self.w - 1, cx + rx)
        y0, y1 = max(0, cy - ry), min(self.h - 1, cy + ry)
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            dx = (1 - dy * dy) ** 0.5
            xa, xb = int(cx - dx * rx), int(cx + dx * rx)
            for x in range(max(x0, xa), min(x1, xb) + 1):
                if a >= 1.0:
                    self.set(x, y, c)
                else:
                    self.blend(x, y, c, a)

    def circle(self, cx, cy, r, c, a=1.0):
        self.ellipse(cx, cy, r, r, c, a)

    def poly(self, pts, c, a=1.0):
        """Scanline fill of a polygon [(x, y), ...]."""
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[k])), min(self.w - 1, int(xs[k + 1])) + 1):
                    if a >= 1.0:
                        self.set(x, y, c)
                    else:
                        self.blend(x, y, c, a)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        r = max(1, t // 2)
        for s in range(steps + 1):
            x = int(x0 + dx * s / steps)
            y = int(y0 + dy * s / steps)
            self.circle(x, y, r, c)

    def arc(self, cx, cy, rx, ry, a0, a1, c, t=3):
        import math
        steps = 64
        for s in range(steps + 1):
            ang = a0 + (a1 - a0) * s / steps
            x = int(cx + rx * math.cos(ang))
            y = int(cy + ry * math.sin(ang))
            self.circle(x, y, max(1, t // 2), c)


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- colours
CREAM = (246, 231, 200)
CREAM2 = (240, 220, 182)
WOOD = (196, 152, 102)
WOOD_D = (172, 128, 80)
WOOD_L = (214, 172, 122)
RUG = (214, 108, 74)
RUG_D = (190, 88, 58)
TERRA = (198, 96, 58)
TERRA_D = (168, 74, 42)
TERRA_L = (222, 122, 80)
SOIL = (74, 52, 32)
SOIL_D = (56, 38, 24)
SOIL_L = (102, 74, 48)
LEAF = (74, 140, 66)
LEAF_D = (52, 112, 48)
LEAF_L = (104, 168, 84)
CAT = (232, 148, 74)
CAT_D = (206, 122, 54)
CAT_L = (248, 176, 108)
CAT_CREAM = (250, 224, 180)
INK = (48, 32, 22)
WHITE = (255, 255, 255)
SKY = (168, 214, 238)
SUN = (255, 214, 110)
PINK = (232, 130, 130)
SHADOW = (0, 0, 0)


def paint():
    cv = Canvas(W, H, CREAM)
    # wall gradient bands
    for i, c in enumerate([CREAM, CREAM2, (234, 208, 166)]):
        cv.rect(0, i * 210, W, (i + 1) * 210, c)
    # floor
    cv.rect(0, 640, W, H, WOOD)
    for y in (700, 780, 860, 940):
        cv.rect(0, y, W, y + 5, WOOD_D)
    for x in range(0, W, 170):
        cv.line(x, 640, x - 40, H, WOOD_D, 3)
    # baseboard
    cv.rect(0, 624, W, 644, (232, 214, 178))
    cv.rect(0, 640, W, 646, (200, 176, 140))

    # window, upper right, with sun
    cv.rect(700, 60, 980, 420, WHITE)
    cv.rect(716, 76, 964, 404, SKY)
    cv.circle(900, 150, 46, SUN)
    cv.circle(900, 150, 34, (255, 228, 150))
    cv.ellipse(780, 300, 90, 26, WHITE, 0.9)
    cv.ellipse(880, 350, 70, 20, WHITE, 0.9)
    cv.rect(700, 60, 980, 76, WHITE)
    cv.rect(700, 404, 980, 420, WHITE)
    cv.rect(828, 60, 852, 420, WHITE)
    cv.rect(700, 228, 980, 244, WHITE)
    # curtain
    cv.poly([(668, 40), (716, 40), (716, 440), (668, 440)], (222, 120, 110))
    cv.poly([(964, 40), (1012, 40), (1012, 440), (964, 440)], (222, 120, 110))

    # picture frame on wall, left (a tiny portrait of a fish, the victim)
    cv.rect(70, 110, 260, 280, (120, 82, 52))
    cv.rect(84, 124, 246, 266, (250, 240, 214))
    cv.ellipse(165, 195, 62, 34, (96, 160, 210))
    cv.poly([(222, 195), (252, 172), (252, 218)], (96, 160, 210))
    cv.circle(128, 188, 6, INK)
    cv.arc(165, 200, 30, 16, 0.3, 2.6, INK, 3)

    # rug
    cv.ellipse(512, 880, 470, 120, RUG)
    cv.ellipse(512, 880, 400, 92, RUG_D)
    cv.ellipse(512, 880, 330, 66, RUG)

    # soft shadows
    cv.ellipse(300, 860, 190, 34, SHADOW, 0.18)
    cv.ellipse(680, 872, 220, 40, SHADOW, 0.20)

    # ---- soil spill trail (from pot toward the cat) ----
    cv.ellipse(430, 800, 150, 42, SOIL)
    cv.ellipse(470, 818, 110, 30, SOIL_D)
    cv.ellipse(560, 838, 90, 24, SOIL)
    for (x, y, r) in [(350, 780, 16), (400, 830, 12), (470, 790, 10),
                      (520, 852, 12), (600, 822, 9), (330, 820, 10),
                      (440, 852, 8), (580, 848, 7)]:
        cv.circle(x, y, r, SOIL_D)
    # paw prints in the soil, marching toward the cat
    for (x, y, s) in [(470, 812, 1.0), (530, 832, 0.9), (590, 846, 0.8)]:
        cv.ellipse(x, y, int(16 * s), int(12 * s), SOIL_D)
        cv.circle(x - 10, y - 12, 4, SOIL_D)
        cv.circle(x, y - 14, 4, SOIL_D)
        cv.circle(x + 10, y - 12, 4, SOIL_D)

    # ---- overturned flowerpot, lying on its side (left) ----
    # pot body: trapezoid on its side, rim at right
    cv.poly([(150, 700), (330, 660), (330, 800), (150, 790)], TERRA)
    cv.poly([(150, 700), (330, 660), (330, 690), (150, 730)], TERRA_L)
    cv.poly([(150, 760), (330, 770), (330, 800), (150, 790)], TERRA_D)
    # rim ring (ellipse seen from the side)
    cv.ellipse(338, 730, 26, 72, TERRA_D)
    cv.ellipse(338, 730, 18, 56, SOIL)
    cv.ellipse(338, 730, 12, 40, SOIL_D)
    # soil mound pouring out of the rim
    cv.ellipse(380, 760, 70, 40, SOIL)
    cv.ellipse(400, 740, 46, 26, SOIL_L)
    cv.circle(392, 726, 10, SOIL_D)
    cv.circle(360, 780, 8, SOIL_D)
    # broken shard near the pot
    cv.poly([(250, 830), (300, 818), (292, 852), (246, 858)], TERRA_D)
    cv.poly([(250, 830), (300, 818), (292, 836), (252, 842)], TERRA)
    # splayed plant leaves escaping the pot
    for (x0, y0, x1, y1, x2, y2) in [
            (330, 700, 250, 620, 300, 700),
            (335, 720, 260, 700, 320, 760),
            (330, 760, 240, 800, 310, 800),
            (340, 690, 300, 600, 360, 680)]:
        cv.poly([(x0, y0), (x1, y1), (x2, y2)], LEAF)
    cv.poly([(330, 700), (250, 620), (300, 700)], LEAF_L)
    cv.poly([(335, 720), (260, 700), (320, 760)], LEAF_D)
    # one leaf stuck on the rim, one flung far away
    cv.poly([(150, 690), (110, 640), (170, 660)], LEAF_L)
    cv.ellipse(520, 700, 26, 12, LEAF)
    cv.line(520, 700, 545, 690, LEAF_D, 3)

    # ---- the cat: sitting upright, proud, chin lifted ----
    # tail curling around the base
    cv.arc(690, 880, 150, 46, 3.4, 6.0, CAT_D, 26)
    cv.arc(690, 880, 150, 46, 3.4, 6.0, CAT, 18)
    cv.arc(690, 880, 150, 46, 5.2, 6.0, CAT_D, 20)
    # haunches / sitting body
    cv.ellipse(680, 780, 150, 150, CAT)
    cv.ellipse(680, 800, 118, 128, CAT_D)
    # chest + belly patch
    cv.ellipse(680, 760, 96, 130, CAT)
    cv.ellipse(680, 800, 62, 96, CAT_CREAM)
    # back leg haunch shading
    cv.ellipse(590, 830, 62, 60, CAT_D)
    cv.ellipse(770, 830, 62, 60, CAT_D)
    # tabby stripes on the back
    for (x, y) in [(560, 700), (575, 740), (800, 710), (790, 750)]:
        cv.line(x, y, x + 26, y + 6, CAT_D, 7)
    # front legs, straight and proper
    cv.ellipse(640, 860, 30, 62, CAT)
    cv.ellipse(720, 860, 30, 62, CAT)
    cv.ellipse(640, 900, 32, 22, CAT_CREAM)
    cv.ellipse(720, 900, 32, 22, CAT_CREAM)
    # paws together, toes
    cv.line(640, 906, 640, 922, CAT_D, 3)
    cv.line(720, 906, 720, 922, CAT_D, 3)
    # guilty soil smudge on one front paw
    cv.ellipse(724, 892, 12, 8, SOIL, 0.85)

    # head, tilted up proudly
    cv.ellipse(680, 520, 128, 118, CAT)
    # ears
    cv.poly([(580, 440), (560, 330), (650, 400)], CAT)
    cv.poly([(780, 440), (800, 330), (710, 400)], CAT)
    cv.poly([(592, 428), (582, 360), (628, 402)], PINK)
    cv.poly([(768, 428), (778, 360), (732, 402)], PINK)
    # forehead stripes
    for (x, y) in [(640, 420), (680, 412), (720, 420)]:
        cv.line(x, y, x, y + 26, CAT_D, 6)
    # cheek fluff
    cv.ellipse(580, 560, 40, 30, CAT_L)
    cv.ellipse(780, 560, 40, 30, CAT_L)
    # big innocent eyes, wide open, staring at the viewer
    cv.ellipse(626, 520, 34, 38, WHITE)
    cv.ellipse(734, 520, 34, 38, WHITE)
    cv.circle(628, 524, 17, (38, 90, 60))
    cv.circle(732, 524, 17, (38, 90, 60))
    cv.circle(628, 524, 8, INK)
    cv.circle(732, 524, 8, INK)
    cv.circle(622, 514, 6, WHITE)
    cv.circle(726, 514, 6, WHITE)
    # raised eyebrows = pure innocence
    cv.arc(626, 462, 30, 16, 3.5, 5.9, INK, 5)
    cv.arc(734, 462, 30, 16, 3.5, 5.9, INK, 5)
    # pink nose + tiny mouth, chin lifted
    cv.poly([(668, 566), (692, 566), (680, 582)], PINK)
    cv.arc(680, 584, 14, 10, 0.2, 2.9, INK, 4)
    # soil smudge on the cheek: the smoking gun
    cv.ellipse(742, 586, 14, 9, SOIL, 0.8)
    cv.ellipse(746, 590, 6, 4, SOIL_D, 0.8)
    # whiskers
    for (x0, y0, x1, y1) in [(600, 570, 500, 550), (600, 584, 502, 584),
                             (600, 598, 504, 618), (760, 570, 860, 550),
                             (760, 584, 858, 584), (760, 598, 856, 618)]:
        cv.line(x0, y0, x1, y1, (255, 250, 240), 3)

    # a leaf the cat is wearing on its head, utterly unbothered
    cv.poly([(660, 408), (700, 380), (716, 412)], LEAF_L)
    cv.line(688, 400, 700, 414, LEAF_D, 3)

    # tipped coffee cup: second piece of evidence, bottom-left of the rug
    cv.ellipse(255, 955, 90, 20, (92, 58, 32))
    cv.ellipse(255, 952, 70, 14, (110, 72, 40))
    cv.poly([(180, 930), (300, 918), (310, 950), (190, 962)], (250, 246, 236))
    cv.poly([(180, 930), (300, 918), (304, 930), (184, 942)], (214, 196, 178))
    cv.ellipse(306, 934, 10, 16, (250, 246, 236))
    cv.arc(306, 934, 14, 12, -1.2, 1.2, (214, 196, 178), 5)
    cv.ellipse(150, 968, 34, 10, (92, 58, 32))

    # gentle corner vignette to focus the scene (one soft wash per corner)
    for (cx, cy) in [(0, 0), (1024, 0), (0, 1024), (1024, 1024)]:
        cv.ellipse(cx, cy, 320, 320, SHADOW, 0.05)
    return cv


def main():
    cv = paint()
    n = write_png(OUT, cv)
    print("wrote", OUT, n, "bytes")


if __name__ == "__main__":
    main()
