#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Pure-stdlib rasteriser: draws a caption-free cartoon at 2x, downscales
for anti-aliasing, and writes a 1024x1024 PNG to /output/entry.png.
A tiny frantic alarm clock screams through a megaphone and bangs a pan
while an enormous orange cat, wearing earmuffs, sleeps blissfully on
its back and casually smothers the clock's bell with one paw.
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = 1024 * S
H = 1024 * S
INK = (38, 34, 64)    # outline navy


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def _row(self, y, x0, x1, col):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(col) * n

    def fill_poly(self, pts, col):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)) + 1)
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, yy1 = pts[i]
                x2, yy2 = pts[(i + 1) % n]
                if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                    xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._row(y, int(xs[i]), int(xs[i + 1]), col)

    def disc(self, cx, cy, r, col):
        cx, cy, r = cx * S, cy * S, r * S
        for y in range(int(cy - r), int(cy + r) + 1):
            d = r * r - (y - cy) ** 2
            if d < 0:
                continue
            dx = math.sqrt(d)
            self._row(y, int(cx - dx), int(cx + dx), col)

    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        self.fill_poly(ellipse_pts(cx, cy, rx, ry, rot), col)

    def stroke(self, pts, width, col, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        r = width / 2.0
        for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
            steps = max(1, int(math.hypot(x2 - x1, y2 - y1) * S / 3))
            for i in range(steps + 1):
                t = i / steps
                self.disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col):
        pts = []
        steps = max(8, int(abs(a1 - a0) * 40))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.stroke(pts, width, col)

    def shape(self, pts, col, width=7):
        self.fill_poly(pts, col)
        self.stroke(pts, width, INK, closed=True)

    def blob(self, cx, cy, rx, ry, col, rot=0.0, width=7):
        self.shape(ellipse_pts(cx, cy, rx, ry, rot), col, width)


def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=56):
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def rrect_pts(cx, cy, w, h, r, rot=0.0):
    pts = []
    for ccx, ccy, a0 in [(cx + w/2 - r, cy - h/2 + r, -90),
                         (cx + w/2 - r, cy + h/2 - r, 0),
                         (cx - w/2 + r, cy + h/2 - r, 90),
                         (cx - w/2 + r, cy - h/2 + r, 180)]:
        for i in range(7):
            a = math.radians(a0 + 90 * i / 6)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    if rot:
        c, s = math.cos(rot), math.sin(rot)
        pts = [(cx + (x - cx) * c - (y - cy) * s,
                cy + (x - cx) * s + (y - cy) * c) for x, y in pts]
    return pts


def draw():
    cv = Canvas()
    wall_top, wall_bot = (255, 214, 165), (255, 183, 140)
    for y in range(1024):                      # warm morning wall
        t = y / 1024
        col = tuple(int(wall_top[i] + (wall_bot[i] - wall_top[i]) * t)
                    for i in range(3))
        cv.fill_poly([(0, y), (1024, y), (1024, y + 1), (0, y + 1)], col)
    # sunburst rays behind the cat (morning, and still asleep)
    for i in range(12):
        a = i * math.pi / 6 + 0.2
        if i % 2 == 0:
            cv.fill_poly([(700, 470),
                          (700 + 900 * math.cos(a), 470 + 900 * math.sin(a)),
                          (700 + 900 * math.cos(a + 0.26),
                           470 + 900 * math.sin(a + 0.26))],
                         (255, 226, 178))
    # floor + rug
    cv.fill_poly([(0, 830), (1024, 830), (1024, 1024), (0, 1024)],
                 (176, 116, 88))
    cv.stroke([(0, 830), (1024, 830)], 8, INK)
    cv.blob(620, 935, 430, 78, (94, 160, 175), width=7)
    cv.blob(620, 935, 340, 52, (120, 185, 198), width=0)
    cv.blob(620, 935, 340, 52, (120, 185, 198), width=5)

    # ---- giant pillow / bed the cat owns (flat, not a bowl) ----
    cv.shape(rrect_pts(665, 775, 720, 150, 70, rot=-0.02),
             (250, 246, 238), 8)
    cv.shape(rrect_pts(665, 745, 680, 95, 48, rot=-0.02),
             (255, 252, 245), 0)
    cv.stroke([(330, 800), (1000, 785)], 10, (244, 160, 180))  # blanket stripe
    for x in (318, 1012):                      # pillow corner tassels
        cv.disc(x, 815, 20, (244, 114, 140))

    # ---- THE CAT: huge, on its back, utterly unbothered ----
    orange, orange_d, cream = (245, 145, 45), (214, 106, 28), (255, 232, 196)
    # tail curled around the front of the pillow, tip twitching
    cv.stroke([(900, 720), (975, 800), (930, 875), (845, 885)], 48, INK)
    cv.stroke([(900, 720), (975, 800), (930, 875), (845, 885)], 36, orange)
    cv.stroke([(955, 838), (918, 862)], 12, orange_d)
    cv.stroke([(905, 872), (868, 884)], 12, orange_d)
    # body sprawled belly-up
    cv.blob(660, 640, 300, 185, orange, rot=-0.10, width=9)
    cv.blob(655, 675, 205, 128, cream, rot=-0.10, width=0)   # belly
    for i, x in enumerate((545, 620, 695, 770)):              # belly stripes
        cv.arc(x, 640, 26, 60, math.radians(200), math.radians(340),
               10, orange_d)
    # hind legs splayed, toe beans up
    for cx, cy, rot in [(430, 760, 0.7), (880, 765, -0.7)]:
        cv.blob(cx, cy, 105, 52, orange, rot=rot, width=8)
        px, py = cx + (70 if cx < 600 else -70), cy + 38
        cv.blob(px, py, 44, 34, cream, rot=rot, width=6)
        for dx, dy in [(-22, -16), (0, -24), (22, -16)]:
            cv.disc(px + dx, py + dy, 9, (244, 130, 155))
        cv.disc(px, py + 10, 13, (244, 130, 155))
    # head, tilted back in bliss
    cv.blob(815, 430, 168, 148, orange, rot=0.18, width=9)
    for cx, cy, rot in [(700, 315, -0.35), (925, 330, 0.45)]:  # ears
        cv.shape([(cx - 52, cy + 55), (cx, cy - 62), (cx + 58, cy + 48)],
                 orange, 8)
        cv.shape([(cx - 26, cy + 38), (cx, cy - 28), (cx + 30, cy + 34)],
                 (250, 170, 170), 0)
    for x in (770, 820, 868):                                  # forehead stripes
        cv.stroke([(x, 300), (x + 8, 345)], 11, orange_d)
    cv.blob(820, 505, 105, 72, cream, rot=0.1, width=0)        # muzzle patch
    # closed happy eyes (upward arcs), tiny nose, drooling smile
    cv.arc(745, 445, 34, 26, math.radians(195), math.radians(345), 9, INK)
    cv.arc(895, 455, 34, 26, math.radians(195), math.radians(345), 9, INK)
    cv.shape([(805, 478), (838, 478), (822, 498)], (226, 92, 110), 5)
    cv.arc(822, 492, 42, 34, math.radians(25), math.radians(155), 8, INK)
    cv.blob(848, 548, 10, 20, (150, 210, 240), rot=0.25, width=4)  # drool
    cv.stroke([(838, 522), (846, 534)], 5, (150, 210, 240))
    cv.disc(700, 500, 26, (250, 165, 130))                     # cheek blush
    cv.disc(945, 505, 26, (250, 165, 130))
    for sx, sy, ex, ey in [(700, 485, 615, 465), (705, 510, 625, 520),
                            (940, 490, 1015, 470), (938, 515, 1010, 530)]:
        cv.stroke([(sx, sy), (ex, ey)], 5, INK)                # whiskers
    # pink earmuffs: the reason nothing works
    cv.arc(818, 425, 172, 155, math.radians(180), math.radians(360),
           20, (214, 72, 110))
    for cx, cy in [(652, 440), (982, 452)]:
        cv.blob(cx, cy, 46, 62, (244, 114, 155), width=8)
        cv.blob(cx, cy, 26, 40, (250, 160, 190), width=0)
    # front paws curled on the belly (classic dead-to-the-world pose)
    for cx, cy, rot in [(560, 585, 0.9), (745, 565, -0.9)]:
        cv.blob(cx, cy, 88, 40, orange, rot=rot, width=8)
        cv.blob(cx + (58 if cx < 650 else -58), cy + 30, 36, 30,
                cream, rot=rot, width=6)
    # dream bubbles with a fish: asleep and dreaming of lunch
    for cx, cy, r in [(905, 215, 17), (945, 165, 26)]:
        cv.blob(cx, cy, r, r, (255, 255, 255), width=5)
    cv.blob(880, 105, 105, 72, (255, 255, 255), width=6)
    cv.shape([(845, 105), (800, 72), (800, 138)], (94, 160, 205), 6)
    cv.blob(885, 105, 58, 34, (120, 190, 230), width=6)
    cv.disc(918, 95, 7, INK)
    cv.arc(905, 105, 22, 26, math.radians(110), math.radians(250), 5, INK)

    # ---- THE CLOCK: small, tilted, losing its mind ----
    red, red_d, face = (222, 62, 62), (176, 38, 48), (255, 250, 235)
    # shaking motion arcs around the whole clock
    for r in (185, 225):
        cv.arc(235, 545, r, r * 0.95, math.radians(105),
               math.radians(255), 10, (90, 70, 140))
    # legs sprinting in place, leaning toward the cat
    cv.stroke([(185, 700), (140, 790), (95, 800)], 26, INK)
    cv.stroke([(285, 705), (330, 780), (385, 770)], 26, INK)
    cv.blob(88, 805, 42, 20, red_d, rot=0.15, width=6)         # shoes
    cv.blob(392, 772, 42, 20, red_d, rot=-0.15, width=6)
    # bells (one smothered by the cat's paw, drawn later over it)
    cv.blob(120, 378, 62, 42, (250, 190, 60), rot=-0.6, width=8)
    cv.blob(352, 372, 62, 42, (250, 190, 60), rot=0.6, width=8)
    cv.stroke([(150, 405), (185, 445)], 14, INK)
    cv.stroke([(325, 400), (292, 442)], 14, INK)
    cv.disc(238, 352, 20, red_d)                               # hammer knob
    cv.stroke([(238, 352), (238, 415)], 12, INK)
    for a in (-0.9, -0.45, 0.0):                              # bell clang lines
        cv.stroke([(120 + 78 * math.cos(a + 3.6), 378 + 78 * math.sin(a + 3.6)),
                   (120 + 108 * math.cos(a + 3.6),
                    378 + 108 * math.sin(a + 3.6))], 9, INK)
    # body, tilted with effort
    cv.blob(238, 560, 158, 158, red, rot=0.12, width=10)
    cv.blob(238, 560, 128, 128, face, rot=0.12, width=6)
    for i in range(12):                                        # tick marks
        a = i * math.pi / 6
        r1 = 104 if i % 3 == 0 else 112
        cv.stroke([(238 + r1 * math.cos(a), 560 + r1 * math.sin(a)),
                   (238 + 120 * math.cos(a), 560 + 120 * math.sin(a))],
                  8 if i % 3 == 0 else 5, INK)
    # hands flailing past the hour (no numerals: no text of any kind)
    cv.stroke([(238, 560), (238, 462)], 13, INK)
    cv.stroke([(238, 560), (322, 600)], 10, red_d)
    cv.disc(238, 560, 13, INK)
    # bulging panicked eyes above the hands, screaming mouth below
    for cx in (185, 292):
        cv.blob(cx, 505, 34, 40, (255, 255, 255), width=6)
        cv.disc(cx + 15, 500, 9, INK)          # pupils glancing at the cat
        cv.disc(cx + 18, 496, 3, (255, 255, 255))
    cv.arc(185, 468, 36, 22, math.radians(200), math.radians(340), 9, INK)
    cv.arc(292, 468, 36, 22, math.radians(200), math.radians(340), 9, INK)
    cv.blob(238, 645, 44, 36, (120, 30, 40), width=7)          # open scream
    cv.blob(238, 662, 30, 16, (226, 92, 110), width=0)         # tongue
    # sweat flying off
    for cx, cy, rot in [(70, 470, 0.7), (95, 565, 1.1), (405, 480, -0.7)]:
        cv.blob(cx, cy, 14, 24, (120, 200, 245), rot=rot, width=4)
    # arm 1: megaphone aimed at the cat's earmuff
    cv.stroke([(370, 590), (455, 545)], 24, INK)
    cv.disc(458, 543, 20, (255, 250, 235))
    cv.shape([(455, 520), (560, 462), (560, 600), (455, 568)],
             (250, 190, 60), 8)
    cv.blob(560, 531, 20, 69, (222, 140, 40), width=7)
    for r in (34, 60):                                         # sound waves
        cv.arc(578, 531, r, r, math.radians(-40), math.radians(40),
               10, (90, 70, 140))
    # arm 2: banging a frying pan with a spoon, overhead
    cv.stroke([(115, 610), (55, 520)], 24, INK)
    cv.disc(52, 515, 20, (255, 250, 235))
    cv.stroke([(52, 515), (30, 430)], 13, (120, 120, 135))     # spoon handle
    cv.blob(28, 412, 20, 28, (170, 175, 190), rot=0.2, width=5)
    cv.stroke([(150, 300), (205, 255)], 16, INK)               # pan handle
    cv.blob(118, 318, 78, 26, (70, 72, 92), rot=-0.55, width=7)
    cv.blob(118, 312, 62, 17, (105, 108, 130), rot=-0.55, width=0)
    for a in (-2.4, -1.9, -1.4):                               # pan clang lines
        cv.stroke([(118 + 95 * math.cos(a), 318 + 95 * math.sin(a)),
                   (118 + 125 * math.cos(a), 318 + 125 * math.sin(a))],
                  9, INK)
    # THE PUNCHLINE: the cat's spare paw smothers the near bell,
    # eyes never opening. Drawn last so it sits on top of the bell.
    cv.stroke([(470, 560), (425, 452), (382, 382)], 52, INK)
    cv.stroke([(470, 560), (425, 452), (382, 382)], 40, orange)
    # paw presses down on the bell; the squashed yellow bell peeks out
    cv.blob(352, 398, 58, 30, (250, 190, 60), rot=0.45, width=7)
    cv.blob(375, 368, 54, 42, orange, rot=0.5, width=8)
    for dx, dy in [(-32, -20), (-8, -32), (18, -28)]:
        cv.disc(375 + dx, 368 + dy, 10, (244, 130, 155))
    return cv


def write_png(cv, path):
    raw = bytearray()
    px = cv.px
    for y in range(1024):
        raw.append(0)
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i = row0 + 6 * x
            j = row1 + 6 * x
            for c in range(3):
                raw.append((px[i + c] + px[i + 3 + c] +
                            px[j + c] + px[j + 3 + c]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = write_png(draw(), out)
    print(f"wrote {out}: 1024x1024, {size} bytes")
