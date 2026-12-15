#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded cushion, zero remorse.

Pure-stdlib raster cartoon. Writes a deterministic 1024x1024 PNG to
/output/entry.png (falling back to ./output/entry.png locally).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
INK = (43, 32, 28)
CREAM = (255, 243, 214)
WALL = (247, 222, 172)
FLOOR = (176, 101, 69)
TEAL = (31, 122, 120)
TEAL_L = (42, 157, 143)
TEAL_D = (23, 79, 80)
GOLD = (233, 168, 58)
GOLD_D = (201, 122, 36)
GOLD_L = (250, 205, 112)
WHITE = (255, 252, 245)
FLUFF_SH = (214, 222, 226)
PINK = (242, 150, 140)
RED = (205, 62, 58)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            row = bytes(c) * (min(W, x1) - max(0, x0))
            s = base + max(0, x0) * 3
            self.px[s:s + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c, outline=0):
        if outline:
            self.ellipse(cx, cy, rx + outline, ry + outline, INK)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, c)

    def rrect(self, x0, y0, x1, y1, r, c, outline=0):
        if outline:
            self.rrect(x0 - outline, y0 - outline, x1 + outline,
                       y1 + outline, r + outline, INK)
        for y in range(y0, y1):
            for x in range(x0, x1):
                qx = min(max(x, x0 + r), x1 - r)
                qy = min(max(y, y0 + r), y1 - r)
                if (x - qx) ** 2 + (y - qy) ** 2 <= r * r:
                    self.set(x, y, c)

    def poly(self, pts, c, outline=0):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)
        if outline:
            for i in range(len(pts)):
                self.line(pts[i], pts[(i + 1) % len(pts)], outline, INK)

    def line(self, a, b, width, c):
        steps = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1])) * 2)
        for i in range(steps + 1):
            t = i / steps
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            self.ellipse(x, y, width / 2, width / 2, c)

    def arc(self, cx, cy, rx, ry, a0, a1, width, c):
        pts = []
        for i in range(41):
            a = math.radians(a0 + (a1 - a0) * i / 40)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        for i in range(len(pts) - 1):
            self.line(pts[i], pts[i + 1], width, c)

    def cloud(self, cx, cy, s, c=WHITE):
        blobs = [(-1.1, .25, .62), (-.55, -.25, .8), (0, .1, .95),
                 (.6, -.3, .78), (1.15, .25, .6), (.25, .45, .7)]
        for dx, dy, r in blobs:
            self.ellipse(cx + dx * s, cy + dy * s + 5, r * s, r * s * .82,
                         FLUFF_SH)
        for dx, dy, r in blobs:
            self.ellipse(cx + dx * s, cy + dy * s, r * s, r * s * .82, c)


FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ' ': ["00000"] * 7,
}


def text(cv, s, cx, y, scale=4):
    width = len(s) * 6 * scale - scale
    x = cx - width // 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    cv.rect(x + gx * scale, y + gy * scale,
                            x + gx * scale + scale + 1,
                            y + gy * scale + scale + 1, INK)
        x += 6 * scale


def draw():
    cv = Canvas()
    cv.rect(0, 0, W, H, WALL)
    # subtle wall stripes + crooked picture (the blast reached it)
    for x in range(40, W, 120):
        cv.rect(x, 0, x + 26, 830, (242, 208, 145))
    cv.poly([(70, 92), (268, 66), (292, 238), (94, 266)], INK)
    cv.poly([(88, 104), (254, 82), (274, 224), (108, 248)], (168, 216, 220))
    cv.ellipse(180, 150, 42, 34, GOLD_L)
    cv.poly([(104, 240), (180, 168), (268, 218)], TEAL)
    cv.rect(0, 830, W, H, FLOOR)
    for y in (872, 928, 984):
        cv.line((0, y), (W, y), 5, (150, 82, 55))
    cv.ellipse(512, 946, 430, 62, (150, 62, 62), outline=6)
    cv.ellipse(512, 946, 360, 44, (196, 96, 78))

    # ---- sofa (wide, so the wreck reads as a sofa, not an armchair) ----
    cv.rrect(44, 318, 980, 724, 70, TEAL, outline=8)
    cv.rrect(84, 352, 392, 668, 48, TEAL_L, outline=6)
    cv.rrect(632, 352, 940, 668, 48, TEAL_L, outline=6)
    for x in (140, 884):
        for y in (430, 540):
            cv.ellipse(x, y, 10, 10, TEAL_D)
    cv.rrect(28, 540, 196, 838, 62, TEAL, outline=8)      # arms
    cv.rrect(828, 540, 996, 838, 62, TEAL, outline=8)
    cv.ellipse(112, 566, 80, 42, TEAL_L)
    cv.ellipse(912, 566, 80, 42, TEAL_L)
    cv.rrect(110, 690, 914, 850, 44, TEAL_D, outline=8)   # seat base
    cv.rrect(150, 676, 392, 790, 36, TEAL_L, outline=6)   # intact cushions
    cv.rrect(632, 676, 874, 790, 36, TEAL_L, outline=6)
    # torn cushion flaps spilling onto the intact seat cushions
    cv.poly([(196, 786), (318, 652), (366, 690), (300, 792)], TEAL_D,
            outline=6)
    cv.poly([(828, 786), (706, 652), (658, 690), (724, 792)], TEAL_D,
            outline=6)
    for x, y in [(272, 700), (292, 736), (752, 700), (732, 736)]:
        cv.line((x - 13, y), (x + 13, y + 13), 6, CREAM)  # ripped stitches
        cv.line((x + 13, y), (x - 13, y + 13), 6, CREAM)
    # exploded middle cushion: dark crater + jagged fabric flaps
    cv.poly([(392, 800), (420, 700), (470, 758), (512, 688), (560, 756),
             (606, 700), (634, 800)], (20, 52, 54), outline=6)
    for flap in ([(398, 792), (452, 716), (470, 806)],
                 [(556, 806), (580, 714), (632, 790)],
                 [(462, 812), (512, 740), (562, 812)]):
        cv.poly(flap, TEAL, outline=5)
    # burst lines
    for a, b in [((330, 640), (262, 584)), ((694, 640), (762, 584)),
                 ((372, 560), (322, 486)), ((656, 560), (706, 486))]:
        cv.line(a, b, 9, INK)

    # ---- tail (proud curl, fluff on the tip) ----
    cv.arc(700, 780, 120, 78, -30, 190, 52, INK)
    cv.arc(700, 780, 120, 78, -30, 190, 38, GOLD_D)
    cv.cloud(806, 724, 30)

    # ---- dog body ----
    cv.ellipse(512, 652, 196, 214, GOLD, outline=8)
    cv.ellipse(512, 676, 116, 176, CREAM)
    cv.ellipse(332, 806, 112, 66, GOLD, outline=7)        # hind legs
    cv.ellipse(692, 806, 112, 66, GOLD, outline=7)
    cv.ellipse(300, 846, 74, 34, GOLD_L, outline=6)       # hind paws
    cv.ellipse(724, 846, 74, 34, GOLD_L, outline=6)
    for x in (272, 304, 696, 728):
        cv.line((x, 828), (x, 856), 6, INK)
    # planted foreleg: shouldered, shaded, paw pressed into the fluff
    cv.ellipse(448, 690, 58, 74, GOLD)
    cv.poly([(404, 668), (490, 668), (498, 836), (396, 836)], GOLD,
            outline=7)
    cv.poly([(466, 676), (490, 676), (498, 836), (472, 836)], GOLD_D)
    cv.arc(448, 760, 30, 44, 40, 140, 6, GOLD_D)          # fur crease
    # raised foreleg: the oath / "stop, officer" paw, clear of the ear
    cv.line((612, 618), (738, 692), 78, INK)
    cv.line((738, 692), (776, 566), 78, INK)
    cv.line((612, 618), (738, 692), 62, GOLD)
    cv.line((738, 692), (776, 566), 62, GOLD)

    # collar + tag
    cv.arc(512, 512, 128, 62, 18, 162, 34, RED)
    cv.ellipse(512, 584, 24, 24, (245, 197, 66), outline=5)

    # ---- head ----
    cv.ellipse(336, 392, 66, 146, GOLD_D, outline=7)      # ears
    cv.ellipse(688, 392, 66, 146, GOLD_D, outline=7)
    cv.ellipse(344, 412, 34, 104, GOLD)
    cv.ellipse(680, 412, 34, 104, GOLD)
    cv.ellipse(512, 362, 192, 168, GOLD, outline=8)
    cv.ellipse(512, 300, 150, 92, GOLD_L)                 # forehead light
    cv.ellipse(512, 446, 112, 80, CREAM)                  # muzzle
    cv.ellipse(404, 452, 44, 26, PINK)                    # blush
    cv.ellipse(620, 452, 44, 26, PINK)
    # eyes: half-lidded, glancing away from the evidence
    for cx in (438, 586):
        cv.ellipse(cx, 346, 34, 30, WHITE, outline=5)
        cv.ellipse(cx - 13, 350, 15, 19, INK)
        cv.ellipse(cx - 18, 342, 5, 6, WHITE)
        cv.poly([(cx - 38, 330), (cx + 38, 330), (cx + 34, 344),
                 (cx - 34, 344)], GOLD)                   # heavy lid
        cv.line((cx - 38, 340), (cx + 38, 340), 8, INK)
    cv.arc(438, 298, 42, 20, 205, 335, 9, INK)            # innocent brows,
    cv.arc(586, 298, 42, 20, 205, 335, 9, INK)            # raised, not angry
    # oath paw in front of the ear, pads to the viewer
    cv.ellipse(782, 528, 58, 66, GOLD_L, outline=7)
    cv.ellipse(782, 552, 30, 24, PINK)
    for dx, dy in [(-38, -34), (-13, -48), (14, -48), (38, -32)]:
        cv.ellipse(782 + dx, 528 + dy, 13, 16, PINK, outline=3)
    cv.ellipse(512, 414, 46, 31, INK)                     # nose
    cv.ellipse(496, 402, 15, 9, (120, 104, 98))
    cv.line((512, 444), (512, 466), 7, INK)
    cv.arc(488, 452, 42, 30, 15, 130, 8, INK)             # smirk
    cv.arc(548, 448, 34, 26, 30, 150, 8, INK)

    # ---- fluff: wig, nose tuft, crater ring, airborne drifts ----
    cv.cloud(430, 206, 52)
    cv.cloud(548, 188, 40)
    cv.cloud(560, 398, 20)
    cv.cloud(352, 512, 26)
    rng = random.Random(11)
    for _ in range(15):                                   # airborne drifts,
        x = rng.choice([rng.randint(80, 300), rng.randint(740, 950)])  # kept
        y = rng.randint(330, 660)                         # off the dog
        if 720 < x < 880 and 410 < y < 650:
            continue                                      # never on the paw
        cv.cloud(x, y, rng.randint(15, 30))
    for cx, cy, s in [(250, 878, 56), (392, 904, 66), (540, 914, 72),
                      (690, 902, 64), (818, 876, 52), (140, 926, 44),
                      (900, 928, 46)]:
        cv.cloud(cx, cy, s)
    # paw prints pressed into the drift: he walked through the evidence
    for cx, cy in [(330, 918), (668, 930)]:
        cv.ellipse(cx, cy, 20, 15, FLUFF_SH)
        for dx in (-22, 0, 22):
            cv.ellipse(cx + dx, cy - 22, 8, 10, FLUFF_SH)
    # paws resting on top of the drift, toes and all
    for cx, cy, rx in [(300, 862, 72), (724, 862, 72), (448, 852, 58)]:
        cv.ellipse(cx, cy, rx, 32, GOLD_L, outline=6)
        for dx in (-26, 0, 26):
            cv.line((cx + dx, cy - 16), (cx + dx, cy + 14), 6, INK)
    # a scrap of cushion fabric still hanging off one ear
    cv.poly([(300, 470), (356, 452), (338, 528), (306, 512)], TEAL,
            outline=5)

    # exposed spring, still bouncing out of the crater
    pts = [(356 + 26 * math.sin(i * 1.9), 742 - i * 13) for i in range(9)]
    for i in range(len(pts) - 1):
        cv.line(pts[i], pts[i + 1], 9, (90, 96, 104))
    cv.cloud(356, 622, 24)

    # ---- speech bubble ----
    cv.poly([(648, 208), (588, 268), (712, 210)], WHITE, outline=6)
    cv.rrect(548, 40, 986, 214, 42, WHITE, outline=7)
    text(cv, "IT EXPLODED.", 767, 66)
    text(cv, "I SAT DOWN TO", 767, 112)
    text(cv, "COMFORT IT.", 767, 158)
    return cv


def png_bytes(cv):
    raw = b"".join(b"\x00" + bytes(cv.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    data = png_bytes(draw())
    for folder in ("/output", "output"):
        try:
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, "entry.png")
            with open(path, "wb") as f:
                f.write(data)
            print(f"wrote {path} {len(data)} bytes {W}x{H}")
            return
        except OSError:
            continue
    raise SystemExit("no writable output folder")


if __name__ == "__main__":
    main()
